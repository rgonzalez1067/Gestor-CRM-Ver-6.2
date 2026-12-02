"""Reconstrucción de estructuras derivadas tras restaurar datos.

Grupo Económico → Marca → RIF → Sucursal, Referentes y Productos para Integración
(línea base de certificación) se derivan de los datos de clientes, contactos iniciales
e integradores. Al restaurar un respaldo de una versión anterior esas estructuras no
vienen en el archivo: se recalculan aquí. Todo es idempotente.
"""
import logging
from datetime import datetime, timezone

from config import db

logger = logging.getLogger(__name__)


async def pending_structures() -> dict:
    """Cuántos registros siguen sin su estructura derivada."""
    return {
        "rif_sin_marca": await db.clients.count_documents({
            "is_branch": {"$ne": True}, "fantasy_name": {"$nin": [None, ""]},
            "$or": [{"marca_id": {"$exists": False}}, {"marca_id": None}, {"marca_id": ""}]}),
        "contactos_sin_referente": await db.initial_contacts.count_documents({
            "referred_by": {"$nin": [None, ""]}, "referente_id": {"$in": [None, ""]}}),
        "integradores_sin_linea_base": await db.integrators.count_documents({
            "cert_baseline": {"$exists": False},
            "integrator_id": {"$in": await db.integrator_certificates.distinct("integrator_id", {"status": {"$ne": "anulado"}})}}),
        "productos_integracion": await db.productos_integracion.count_documents({}),
        "marcas": await db.brands.count_documents({}),
        "grupos_economicos": await db.economic_groups.count_documents({}),
        "referentes": await db.referentes.count_documents({}),
    }


async def rebuild_client_structures(reason: str = "manual") -> dict:
    from routes.clients import restore_client_hierarchy
    from services.client_hierarchy import migrate_brands, relink_orphan_branches
    from routes.referentes import migrate_free_text_referidos
    from routes.productos_integracion import seed_products_and_baselines

    before = await pending_structures()
    steps = {}
    for name, fn in (
        ("jerarquia_clientes", restore_client_hierarchy),
        ("marcas", lambda: migrate_brands(force=True)),
        ("sucursales_huerfanas", lambda: relink_orphan_branches(force=True)),
        ("referentes", migrate_free_text_referidos),
        ("productos_integracion", lambda: seed_products_and_baselines(force=True)),
    ):
        try:
            steps[name] = (await fn()) or "ok"
        except Exception as e:  # noqa: BLE001
            logger.error(f"[rebuild-structures] {name} falló: {e}")
            steps[name] = {"error": str(e)}
    after = await pending_structures()
    result = {"reason": reason, "before": before, "after": after, "steps": steps,
              "ran_at": datetime.now(timezone.utc).isoformat()}
    await db.bitacora.insert_one({"action": "rebuild_client_structures", **{k: v for k, v in result.items()}})
    logger.info(f"[rebuild-structures] {reason}: antes={before} después={after}")
    return result
