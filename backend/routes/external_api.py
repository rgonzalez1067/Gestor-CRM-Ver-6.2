"""API Pública para recepción de Contactos Iniciales desde fuentes externas (v1.1).

Endpoints sin sesión de usuario, protegidos por API Key (header X-API-Key).
Homologada con la función interna de Contacto Inicial: referente tipificado,
asignación a un usuario interno, sede, fecha límite y notificaciones.
"""
from fastapi import APIRouter, HTTPException, Header, Request
from typing import Optional
from datetime import datetime, timezone, timedelta
from pydantic import BaseModel, Field
import uuid
import logging
import os
import re
import secrets as _secrets

from config import db
from routes.referentes import create_or_get_referente, ReferenteIn, TipoReferente

router = APIRouter()
API_VERSION = "1.1"


def _get_external_api_key() -> Optional[str]:
    key = os.environ.get("EXTERNAL_API_KEY")
    return key.strip() if key and key.strip() else None


def _require_external_api_key(x_api_key: Optional[str]):
    configured = _get_external_api_key()
    if not configured:
        raise HTTPException(status_code=503, detail="API externa deshabilitada: no hay EXTERNAL_API_KEY configurada en el servidor.")
    if not x_api_key or not _secrets.compare_digest(x_api_key.strip(), configured):
        raise HTTPException(status_code=401, detail="API Key inválida o no proporcionada")


_rate_limits = {}
RATE_LIMIT_MAX = 30
RATE_LIMIT_WINDOW = 3600
DEDUPE_HOURS = 24
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ExternalContactPayload(BaseModel):
    contact_name: str = Field(..., min_length=2, max_length=150)
    phone: str = Field(..., min_length=7, max_length=20)
    email: str = Field(..., max_length=150)
    legal_name: str = Field(..., min_length=2, max_length=200)
    interest_notes: Optional[str] = Field("", max_length=300)
    referred_by: Optional[str] = Field("", max_length=150)
    referente_tipo: Optional[TipoReferente] = TipoReferente.EMPRESA
    referente_empresa: Optional[str] = Field("", max_length=150)
    referente_persona: Optional[str] = Field("", max_length=150)
    assigned_to_email: Optional[str] = Field(None, max_length=150)
    sede: Optional[str] = Field(None, pattern="^(PYME|CORP)$")
    due_date: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$")


def _check_rate_limit(client_ip: str) -> bool:
    now = datetime.now(timezone.utc).timestamp()
    count, start = _rate_limits.get(client_ip, (0, now))
    if now - start > RATE_LIMIT_WINDOW:
        count, start = 0, now
    if count >= RATE_LIMIT_MAX:
        return False
    _rate_limits[client_ip] = (count + 1, start)
    return True


def _display(u: dict) -> str:
    return f"{u.get('first_name', '')} {u.get('last_name', '')}".strip() or u.get("email", "")


async def _resolve_assignee(email: Optional[str]):
    proj = {"_id": 0, "user_id": 1, "first_name": 1, "last_name": 1, "email": 1, "sede": 1}
    if email:
        u = await db.users.find_one({"email": email.strip().lower(), "is_active": {"$ne": False}}, proj)
        if not u:
            raise HTTPException(status_code=422, detail="assigned_to_email no corresponde a un usuario activo")
        return u
    return await db.users.find_one({"role": "admin", "is_active": {"$ne": False}}, proj)


async def _notify_assignee(contact: dict, user: dict, referred: str):
    now = contact["created_at"]
    await db.notifications.insert_one({
        "notification_id": f"notif_{uuid.uuid4().hex[:10]}", "user_id": user["user_id"],
        "type": "initial_contact_assigned", "title": "Nuevo Contacto Asignado",
        "message": f"{contact['legal_name']} - Recibido vía API Externa ({referred})",
        "reference_id": contact["contact_id"], "is_read": False, "created_at": now,
    })
    try:
        from services.assignment_notifications import notify_initial_contact_assigned
        await notify_initial_contact_assigned(contact=contact, target_user=user, assigner_name=f"API Externa ({referred})")
    except Exception as e:
        logging.warning(f"[external-api] email de asignación falló: {e}")
    try:
        from services.notification_service import notify as _push_notify
        await _push_notify(
            event_type="initial_contact_created", title="Nuevo Contacto Inicial registrado",
            message=f"{contact['legal_name']} · API Externa",
            context={"creator_user_id": user["user_id"], "sede": contact["sede"]}, link="/initial-contacts",
        )
    except Exception:
        pass


@router.post("/external/contacts")
async def create_external_contact(data: ExternalContactPayload, request: Request, x_api_key: Optional[str] = Header(None)):
    """Registra un Contacto Inicial desde una fuente externa. Auth: X-API-Key. Rate limit 30/h por IP."""
    _require_external_api_key(x_api_key)
    client_ip = request.client.host if request.client else "unknown"
    if not _check_rate_limit(client_ip):
        raise HTTPException(status_code=429, detail="Límite de peticiones excedido. Intente en 1 hora.")

    email = data.email.strip().lower()
    phone = data.phone.strip()
    if not EMAIL_RE.match(email):
        raise HTTPException(status_code=422, detail="Email inválido")

    since = (datetime.now(timezone.utc) - timedelta(hours=DEDUPE_HOURS)).isoformat()
    existing = await db.initial_contacts.find_one(
        {"source": "external_api", "created_at": {"$gte": since}, "$or": [{"email": email}, {"phone": phone}]},
        {"_id": 0, "contact_id": 1},
    )
    if existing:
        return {"status": "duplicate", "message": f"Este contacto ya fue registrado en las últimas {DEDUPE_HOURS} horas.",
                "contact_id": existing["contact_id"]}

    assignee = await _resolve_assignee(data.assigned_to_email)
    referred = (data.referred_by or "").strip() or "API Externa"
    ref = await create_or_get_referente(ReferenteIn(
        nombre_referente=referred[:150], tipo_referente=data.referente_tipo or TipoReferente.EMPRESA,
        empresa=data.referente_empresa or "", persona=data.referente_persona or "",
    ), None)
    referred = ref["nombre_referente"]
    user_sede = (assignee or {}).get("sede")
    sede = data.sede or (user_sede if user_sede in ("PYME", "CORP") else "PYME")
    assigned_name = _display(assignee) if assignee else "Sin asignar"
    now = datetime.now(timezone.utc).isoformat()
    contact_id = f"ic_{uuid.uuid4().hex[:12]}"

    contact = {
        "contact_id": contact_id,
        "contact_name": data.contact_name.strip(),
        "phone": phone,
        "email": email,
        "legal_name": data.legal_name.strip(),
        "interest_notes": (data.interest_notes or "").strip()[:300],
        "referred_by": referred,
        "referente_id": ref["referente_id"],
        "assigned_to_user_id": assignee["user_id"] if assignee else None,
        "assigned_to_name": assigned_name,
        "due_date": data.due_date,
        "created_by_user_id": None,
        "created_by_name": f"API Externa ({referred})",
        "sede": sede,
        "status": "active",
        "is_converted": False,
        "converted_client_id": None,
        "source": "external_api",
        "source_ip": client_ip,
        "created_at": now,
        "updated_at": now,
        "bitacora": [{
            "entry_id": f"be_{uuid.uuid4().hex[:8]}", "action": "created",
            "description": f"Contacto recibido vía API Externa. Referido por: {referred}. Asignado a {assigned_name}"
                           + (f". Fecha limite: {data.due_date}" if data.due_date else ""),
            "user_name": "Sistema (API)", "timestamp": now,
        }],
    }
    await db.initial_contacts.insert_one(contact)
    contact.pop("_id", None)
    if assignee:
        await _notify_assignee(contact, assignee, referred)

    logging.info(f"Contacto externo creado: {contact_id} | Referido: {referred} | IP: {client_ip}")
    return {
        "status": "created",
        "message": "Contacto registrado exitosamente en Gestor - CRM.",
        "contact_id": contact_id,
        "assigned_to": assigned_name,
        "sede": sede,
        "referente": {"referente_id": ref["referente_id"], "nombre": referred, "tipo": ref.get("tipo_referente")},
    }


@router.get("/external/health")
async def external_health():
    """Health check de la API externa."""
    return {"status": "ok", "service": "Gestor - CRM External API", "version": API_VERSION}
