"""Reporte: Certificados emitidos a Integradores (filtro por rango de fechas, export PDF/Excel)."""
import re
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

from config import db, get_current_user
from routes.productos_integracion import _report_response
from services.integrator_companies import COLL as COMPANIES, EMAIL_RE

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


HEADERS = ["#", "Emitido", "Integrador", "RIF", "Aplicativo", "Tipo", "Modalidad", "Componente / Versión", "Medios de Pago", "Implementador", "Origen", "Estado"]
RATIOS = [0.03, 0.08, 0.13, 0.08, 0.1, 0.04, 0.07, 0.09, 0.15, 0.08, 0.09, 0.06]


def _rep(items, date_from, date_to):
    rows = [[i + 1, _fmt(r["issued_at"]), r["integrator"], r["rif"], r["app_name"], r["integration_type"], r["modality"],
             r["component"], ", ".join(r["products"]) or "—", r["implementador"], r["origin"], r["status"]] for i, r in enumerate(items)]
    rng = (f" — {_d(date_from) or 'inicio'} al {_d(date_to) or 'hoy'}") if (date_from or date_to) else ""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    return (f"Certificados Emitidos{rng} ({len(items)})", HEADERS, rows, RATIOS, f"Certificados_Emitidos_{stamp}", True)


@router.get("/integrators-reports/certificates-chart")
async def certificates_chart(year: Optional[int] = None, authorization: Optional[str] = Header(None)):
    """Emisiones por mes e implementador del año (por defecto el año en curso, hora VE)."""
    await get_current_user(authorization)
    y = year or datetime.now(VE_TZ).year
    items = await _issued(f"{y}-01-01", f"{y}-12-31")
    per: dict = {}
    for r in items:
        m = datetime.fromisoformat(r["issued_at"]).astimezone(VE_TZ).month
        per.setdefault(r["implementador"] or "Sin implementador", [0] * 12)[m - 1] += 1
    impl = sorted(per.items(), key=lambda kv: -sum(kv[1]))
    return {"year": y, "total": len(items), "implementers": [{"name": k, "counts": v, "total": sum(v)} for k, v in impl]}


async def _require_admin(authorization):
    user = await get_current_user(authorization)
    if (user.get("role") or "").lower() != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    return user


SETTINGS_KEY = {"key": "certificates_monthly_report"}


class MonthlySettings(BaseModel):
    enabled: bool = True
    recipients: List[str] = []


@router.get("/integrators-reports/certificates-monthly/settings")
async def monthly_settings(authorization: Optional[str] = Header(None)):
    await get_current_user(authorization)
    doc = await db.report_settings.find_one(SETTINGS_KEY, {"_id": 0}) or {}
    return {"enabled": doc.get("enabled", False), "recipients": doc.get("recipients", []),
            "last_sent_month": doc.get("last_sent_month"), "last_sent_at": doc.get("last_sent_at"), "last_result": doc.get("last_result")}


@router.put("/integrators-reports/certificates-monthly/settings")
async def save_monthly_settings(data: MonthlySettings, authorization: Optional[str] = Header(None)):
    user = await _require_admin(authorization)
    emails = sorted({e.strip().lower() for e in data.recipients if e.strip()})
    bad = [e for e in emails if not EMAIL_RE.match(e)]
    if bad:
        raise HTTPException(status_code=400, detail=f"Correo(s) inválido(s): {', '.join(bad)}")
    if data.enabled and not emails:
        raise HTTPException(status_code=400, detail="Agregue al menos un destinatario para activar el envío")
    await db.report_settings.update_one(SETTINGS_KEY, {"$set": {
        "enabled": data.enabled, "recipients": emails, "updated_by": user.get("email"),
        "updated_at": datetime.now(timezone.utc).isoformat()}}, upsert=True)
    return await monthly_settings(authorization)


def _prev_month(today):
    first = today.replace(day=1)
    last_prev = first - timedelta(days=1)
    return last_prev.replace(day=1), last_prev


MONTHS = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


async def send_monthly_report(recipients: List[str]) -> dict:
    """Envía el reporte del mes anterior (hora VE): resumen por implementador + PDF y Excel adjuntos."""
    from html import escape
    from services.email_service import send_email
    from services.pdf_report import build_corporate_pdf, build_corporate_xlsx
    start, end = _prev_month(datetime.now(VE_TZ).date())
    df, dt = start.isoformat(), end.isoformat()
    items = await _issued(df, dt)
    title, headers, rows, ratios, _, landscape = _rep(items, df, dt)
    label = f"{MONTHS[start.month - 1]} {start.year}"
    fname = f"Certificados_Emitidos_{start.strftime('%Y_%m')}"
    pdf = build_corporate_pdf(title, headers, rows, col_ratios=ratios, force_landscape=landscape).getvalue()
    xlsx = build_corporate_xlsx(title, headers, rows, col_ratios=ratios, sheet_name="Certificados").getvalue()
    per: dict = {}
    for r in items:
        per[r["implementador"] or "Sin implementador"] = per.get(r["implementador"] or "Sin implementador", 0) + 1
    trs = "".join(f"<tr><td style='padding:4px 10px;border-bottom:1px solid #e2e8f0'>{escape(k)}</td>"
                  f"<td style='padding:4px 10px;border-bottom:1px solid #e2e8f0;text-align:right'><b>{v}</b></td></tr>"
                  for k, v in sorted(per.items(), key=lambda kv: -kv[1]))
    table = (f"<table style='border-collapse:collapse;font-size:13px;margin:8px 0'><tr style='background:#1e3a8a;color:#fff'>"
             f"<th style='padding:6px 10px;text-align:left'>Implementador</th><th style='padding:6px 10px'>Certificados</th></tr>{trs}</table>") if items else ""
    html = (f"<p>Buen día,</p><p>Se adjunta el reporte de <b>Certificados Emitidos</b> a Integradores correspondiente a <b>{label}</b> "
            f"({_d(df)} al {_d(dt)}).</p><p>Total emitidos en el mes: <b>{len(items)}</b></p>{table}"
            f"<p>El detalle completo (integrador, aplicativo, medios de pago y estado) está en los archivos PDF y Excel adjuntos.</p>"
            f"<p style='color:#64748b;font-size:12px'>Envío automático mensual · Gestor</p>")
    res = await send_email(recipients, f"Certificados Emitidos — {label}", html, action="certificates_monthly_report",
                           attachments=[{"filename": f"{fname}.pdf", "content": pdf}, {"filename": f"{fname}.xlsx", "content": xlsx}])
    status = (res or {}).get("status")
    result = {"month": start.strftime("%Y-%m"), "total": len(items), "recipients": recipients, "status": status,
              "ok": status == "sent", "method": (res or {}).get("method"), "sent_at": datetime.now(timezone.utc).isoformat()}
    await db.report_settings.update_one(SETTINGS_KEY, {"$set": {"last_sent_at": result["sent_at"], "last_result": result}}, upsert=True)
    return result


async def job_monthly_certificates_report():
    """Día 1 de cada mes: envía el reporte del mes anterior una sola vez (bloqueo atómico por mes)."""
    month = _prev_month(datetime.now(VE_TZ).date())[0].strftime("%Y-%m")
    doc = await db.report_settings.find_one_and_update(
        {**SETTINGS_KEY, "enabled": True, "recipients.0": {"$exists": True}, "last_sent_month": {"$ne": month}},
        {"$set": {"last_sent_month": month}})
    if doc:
        await send_monthly_report(doc["recipients"])


@router.post("/integrators-reports/certificates-monthly/send-now")
async def monthly_send_now(authorization: Optional[str] = Header(None)):
    await _require_admin(authorization)
    doc = await db.report_settings.find_one(SETTINGS_KEY, {"_id": 0}) or {}
    if not doc.get("recipients"):
        raise HTTPException(status_code=400, detail="Configure al menos un destinatario")
    return await send_monthly_report(doc["recipients"])


@router.get("/integrators-reports/certificates-issued/{kind}")
async def certificates_issued_export(kind: str, date_from: Optional[str] = None, date_to: Optional[str] = None, authorization: Optional[str] = Header(None)):
    await get_current_user(authorization)
    if kind not in ("pdf", "xlsx"):
        raise HTTPException(status_code=404, detail="Formato no soportado")
    return _report_response(_rep(await _issued(date_from, date_to), date_from, date_to), kind)


def _d(s: Optional[str]) -> str:
    return "/".join(reversed(s.split("-"))) if s else ""


def _names(v) -> list:
    if isinstance(v, str):
        return [x.strip() for x in re.split(r",| / ", v) if x.strip()]
    return [str(x.get("name") if isinstance(x, dict) else x) for x in (v or [])]
