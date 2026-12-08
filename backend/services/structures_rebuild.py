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
        **(await _orphan_counts()),
    }


async def _orphan_counts() -> dict:
    gids = set(await db.economic_groups.distinct("group_id"))
    bids = set(await db.brands.distinct("brand_id"))
    return {
        "clientes_grupo_inexistente": len([g for g in await db.clients.distinct("grupo_economico_id") if g and g not in gids]),
        "clientes_marca_inexistente": len([b for b in await db.clients.distinct("marca_id") if b and b not in bids]),
    }


async def relink_orphan_hierarchy() -> dict:
    """Clientes que apuntan a Grupos/Marcas inexistentes (p.ej. tras importar solo Clientes de otro
    ambiente): se re-enlazan por nombre a los existentes o se recrean con el mismo ID. Idempotente."""
    from services.client_hierarchy import norm_brand_key
    now = datetime.now(timezone.utc).isoformat()
    groups = await db.economic_groups.find({}, {"_id": 0, "group_id": 1, "name": 1}).to_list(100000)
    g_ids = {g["group_id"] for g in groups}
    g_by_name = {norm_brand_key(g["name"]): g["group_id"] for g in groups}
    res = {"grupos_reenlazados": 0, "grupos_recreados": 0, "marcas_reenlazadas": 0, "marcas_recreadas": 0, "marcas_con_grupo": 0}

    orphan_g = {}
    async for c in db.clients.find({"grupo_economico_id": {"$nin": [None, ""] + list(g_ids)}},
                                   {"_id": 0, "grupo_economico_id": 1, "grupo_economico": 1}):
        orphan_g.setdefault(c["grupo_economico_id"], c.get("grupo_economico") or "")
    for old, name in orphan_g.items():
        key = norm_brand_key(name)
        new = g_by_name.get(key) if key else None
        if new:
            await db.clients.update_many({"grupo_economico_id": old}, {"$set": {"grupo_economico_id": new}})
            await db.brands.update_many({"group_id": old}, {"$set": {"group_id": new}})
            res["grupos_reenlazados"] += 1
        elif key:
            await db.economic_groups.insert_one({"group_id": old, "name": " ".join(name.split()), "description": "",
                                                 "characteristics": {}, "contacts": [], "created_at": now, "updated_at": None, "migrated": True})
            g_by_name[key] = old
            res["grupos_recreados"] += 1
    g_ids = set(await db.economic_groups.distinct("group_id"))

    brands = await db.brands.find({}, {"_id": 0, "brand_id": 1, "name": 1}).to_list(100000)
    b_ids = {b["brand_id"] for b in brands}
    b_by_name = {norm_brand_key(b["name"]): b["brand_id"] for b in brands}
    orphan_b = {}
    async for c in db.clients.find({"marca_id": {"$nin": [None, ""] + list(b_ids)}},
                                   {"_id": 0, "marca_id": 1, "marca_name": 1, "fantasy_name": 1, "grupo_economico_id": 1}):
        ob = orphan_b.setdefault(c["marca_id"], {"name": c.get("marca_name") or c.get("fantasy_name") or "", "groups": {}})
        if c.get("grupo_economico_id") in g_ids:
            ob["groups"][c["grupo_economico_id"]] = ob["groups"].get(c["grupo_economico_id"], 0) + 1
    for old, ob in orphan_b.items():
        key = norm_brand_key(ob["name"])
        new = b_by_name.get(key) if key else None
        if new:
            await db.clients.update_many({"marca_id": old}, {"$set": {"marca_id": new}})
            res["marcas_reenlazadas"] += 1
        elif key:
            gid = max(ob["groups"], key=ob["groups"].get) if ob["groups"] else None
            await db.brands.insert_one({"brand_id": old, "name": " ".join(ob["name"].split()), "group_id": gid, "description": "",
                                        "characteristics": {}, "contacts": [], "created_at": now, "updated_at": None, "migrated": True})
            b_by_name[key] = old
            res["marcas_recreadas"] += 1

    # Marcas sin grupo (o con grupo inexistente): tomar el grupo predominante de sus RIF.
    async for b in db.brands.find({"$or": [{"group_id": None}, {"group_id": ""}, {"group_id": {"$nin": list(g_ids)}}]}, {"_id": 0, "brand_id": 1}):
        counts = {}
        async for c in db.clients.find({"marca_id": b["brand_id"], "grupo_economico_id": {"$in": list(g_ids)}}, {"_id": 0, "grupo_economico_id": 1}):
            counts[c["grupo_economico_id"]] = counts.get(c["grupo_economico_id"], 0) + 1
        if counts:
            await db.brands.update_one({"brand_id": b["brand_id"]}, {"$set": {"group_id": max(counts, key=counts.get), "updated_at": now}})
            res["marcas_con_grupo"] += 1
    logger.info(f"[relink-orphan-hierarchy] {res}")
    return res


async def rebuild_client_structures(reason: str = "manual") -> dict:
    from routes.clients import restore_client_hierarchy
    from services.client_hierarchy import migrate_brands, relink_orphan_branches
    from routes.referentes import migrate_free_text_referidos
    from routes.productos_integracion import seed_products_and_baselines

    before = await pending_structures()
    steps = {}
    for name, fn in (
        ("jerarquia_clientes", restore_client_hierarchy),
        ("grupos_marcas_huerfanos", relink_orphan_hierarchy),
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
