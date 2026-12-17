"""Reporte: Certificados emitidos a Integradores (filtro por rango de fechas, export PDF/Excel)."""
import re
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Header, HTTPException

from config import db, get_current_user
from routes.productos_integracion import _report_response
from services.integrator_companies import COLL as COMPANIES

router = APIRouter(tags=["integradores-reportes"])
VE_TZ = timezone(timedelta(hours=-4))
STATUS_LABEL = {"vigente": "Vigente", "reemplazado": "Versión anterior", "anulado": "Anulado"}


def _bound(d: Optional[str], end: bool) -> Optional[str]:
    if not d:
        return None
    try:
        day = datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=VE_TZ)
    except ValueError:
        raise HTTPException(status_code=400, detail="Fecha inválida (use AAAA-MM-DD)")
    return (day + timedelta(days=1 if end else 0)).astimezone(timezone.utc).isoformat()


async def _issued(date_from: Optional[str], date_to: Optional[str]) -> list:
    q, lo, hi = {}, _bound(date_from, False), _bound(date_to, True)
    if lo or hi:
        q["created_at"] = {k: v for k, v in (("$gte", lo), ("$lt", hi)) if v}
    certs = await db.integrator_certificates.find(q, {"_id": 0, "content_b64": 0}).sort("created_at", -1).to_list(10000)
    ids = list({c["integrator_id"] for c in certs})
    apps = {a["integrator_id"]: a for a in await db.integrators.find(
        {"integrator_id": {"$in": ids}},
        {"_id": 0, "integrator_id": 1, "name": 1, "app_name": 1, "integration_type": 1, "integration_modality": 1,
         "implementador": 1, "empresa_integradora_id": 1, "cert_component": 1, "cert_version": 1, "componente_version": 1, "cert_products": 1}).to_list(None)}
    comp_ids = list({a.get("empresa_integradora_id") for a in apps.values() if a.get("empresa_integradora_id")})
    comps = {c["empresa_id"]: c for c in await db[COMPANIES].find({"empresa_id": {"$in": comp_ids}}, {"_id": 0, "empresa_id": 1, "razon_social": 1, "rif": 1}).to_list(None)}
    out = []
    for c in certs:
        a = apps.get(c["integrator_id"], {})
        comp = comps.get(a.get("empresa_integradora_id"), {})
        out.append({
            "certificate_id": c["certificate_id"], "integrator_id": c["integrator_id"],
            "issued_at": c.get("created_at"), "status": STATUS_LABEL.get(c.get("status"), c.get("status") or ""),
            "origin": c.get("origin_label") or "", "issued_by": c.get("created_by_name") or c.get("created_by") or "",
            "products": c.get("products_included") or _names(a.get("cert_products")), "note": c.get("status_note") or "",
            "integrator": comp.get("razon_social") or a.get("name") or "(eliminado)", "rif": comp.get("rif") or "",
            "app_name": a.get("app_name") or "", "integration_type": a.get("integration_type") or "",
            "modality": a.get("integration_modality") or "", "implementador": a.get("implementador") or "",
            "component": " ".join(x for x in (a.get("cert_component"), a.get("cert_version")) if x) or a.get("componente_version") or "",
        })
    return out


def _fmt(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso).astimezone(VE_TZ).strftime("%d/%m/%Y %H:%M")
    except (TypeError, ValueError):
        return iso or ""


@router.get("/integrators-reports/certificates-issued")
async def certificates_issued(date_from: Optional[str] = None, date_to: Optional[str] = None, authorization: Optional[str] = Header(None)):
    await get_current_user(authorization)
    return await _issued(date_from, date_to)


@router.get("/integrators-reports/certificates-issued/{kind}")
async def certificates_issued_export(kind: str, date_from: Optional[str] = None, date_to: Optional[str] = None, authorization: Optional[str] = Header(None)):
    await get_current_user(authorization)
    if kind not in ("pdf", "xlsx"):
        raise HTTPException(status_code=404, detail="Formato no soportado")
    items = await _issued(date_from, date_to)
    rows = [[i + 1, _fmt(r["issued_at"]), r["integrator"], r["rif"], r["app_name"], r["integration_type"], r["modality"],
             r["component"], ", ".join(r["products"]) or "—", r["implementador"], r["origin"], r["status"]] for i, r in enumerate(items)]
    rng = (f" — {_d(date_from) or 'inicio'} al {_d(date_to) or 'hoy'}") if (date_from or date_to) else ""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    return _report_response((
        f"Certificados Emitidos{rng} ({len(items)})",
        ["#", "Emitido", "Integrador", "RIF", "Aplicativo", "Tipo", "Modalidad", "Componente / Versión", "Medios de Pago", "Implementador", "Origen", "Estado"],
        rows, [0.03, 0.08, 0.13, 0.08, 0.1, 0.04, 0.07, 0.09, 0.15, 0.08, 0.09, 0.06], f"Certificados_Emitidos_{stamp}", True), kind)


def _d(s: Optional[str]) -> str:
    return "/".join(reversed(s.split("-"))) if s else ""


def _names(v) -> list:
    if isinstance(v, str):
        return [x.strip() for x in re.split(r",| / ", v) if x.strip()]
    return [str(x.get("name") if isinstance(x, dict) else x) for x in (v or [])]
