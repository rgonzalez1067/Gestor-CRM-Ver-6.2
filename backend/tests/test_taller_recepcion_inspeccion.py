# Taller > Recepción de Equipos: Tapa/Cable/Diagnóstico Previo validation, persistence, audit and PDF
import io
import os
import uuid

import pytest
import requests
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
load_dotenv("/app/backend/.env")
BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
EMAIL = "qa.integradores@megasoft.com.ve"
PASSWORD = "QaIntegr2026*Ok"

_mdb = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
CREATED_RECS = []


@pytest.fixture(scope="module")
def s():
    sess = requests.Session()
    r = sess.post(f"{BASE_URL}/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    if r.status_code != 200 or not r.json().get("session_token"):
        pytest.skip(f"login failed {r.status_code} {r.text[:200]}")
    sess.headers.update({"Authorization": f"Bearer {r.json()['session_token']}"})
    yield sess
    # cleanup only records we created
    for rid in CREATED_RECS:
        _mdb.taller_equipos.delete_many({"recepcion_id": rid, "serial": {"$regex": "^TEST-"}})
        _mdb.recepciones_equipos.delete_one({"recepcion_id": rid})


@pytest.fixture(scope="module")
def ctx(s):
    # Dedicated TEST_ client with example.com email so the reception notification never CCs a real client
    cid = f"cli_test_{uuid.uuid4().hex[:8]}"
    cl = {"client_id": cid, "fantasy_name": "TEST_RecepcionCli", "legal_name": "TEST_RecepcionCli C.A.",
          "rif": "J-99999999-0", "email": "test.recepcion@example.com", "contacts": []}
    _mdb.clients.insert_one(dict(cl))
    hw = _mdb.hardware.find_one({"type": {"$in": ["POS", "Pinpad"]}}, {"_id": 0, "hardware_id": 1, "name": 1})
    assert hw
    yield cl, hw
    _mdb.clients.delete_one({"client_id": cid})


def _payload(ctx, equipos):
    cl, hw = ctx
    return {"client_id": cl["client_id"], "client_name": cl.get("fantasy_name") or "TEST_cli", "client_rif": cl.get("rif", ""),
            "detalles_recepcion": "TEST_ obs", "models": [{"model_id": hw["hardware_id"], "model_name": hw["name"], "equipos": equipos}]}


def _ser():
    return f"TEST-{uuid.uuid4().hex[:8].upper()}"


OK = {"trajo_tapa": "S", "trajo_cable": "N", "diagnostico_previo": "TAMPER", "diagnostico_otro_detalle": ""}


@pytest.mark.parametrize("override,label", [
    ({"trajo_tapa": ""}, "tapa missing"),
    ({"trajo_cable": ""}, "cable missing"),
    ({"trajo_tapa": "X"}, "tapa invalid"),
    ({"diagnostico_previo": ""}, "diag missing"),
    ({"diagnostico_previo": "FOO"}, "diag invalid"),
    ({"diagnostico_previo": "OTRO", "diagnostico_otro_detalle": "   "}, "otro empty"),
])
def test_validation_400(s, ctx, override, label):
    serial = _ser()
    r = s.post(f"{BASE_URL}/api/taller/recepcion", json=_payload(ctx, [{"serial": serial, **OK, **override}]))
    assert r.status_code == 400, f"{label}: {r.status_code} {r.text}"
    assert "detail" in r.json()
    assert _mdb.taller_equipos.count_documents({"serial": serial}) == 0


def test_partial_invalid_creates_nothing(s, ctx):
    good, bad = _ser(), _ser()
    r = s.post(f"{BASE_URL}/api/taller/recepcion", json=_payload(ctx, [{"serial": good, **OK}, {"serial": bad, **OK, "trajo_cable": ""}]))
    assert r.status_code == 400
    assert _mdb.taller_equipos.count_documents({"serial": {"$in": [good, bad]}}) == 0


def test_valid_reception_persist_audit_pdf(s, ctx):
    s1, s2 = _ser(), _ser()
    eq = [{"serial": s1, **OK},
          {"serial": s2, "trajo_tapa": "N", "trajo_cable": "S", "diagnostico_previo": "OTRO",
           "diagnostico_otro_detalle": "Puerto USB sulfatado"}]
    r = s.post(f"{BASE_URL}/api/taller/recepcion", json=_payload(ctx, eq))
    assert r.status_code == 200, r.text
    d = r.json()
    CREATED_RECS.append(d["recepcion_id"])
    import re
    assert re.fullmatch(r"REC-\d{4}-\d{2}-\d{4}", d["numero"]), d["numero"]
    assert d["created"] == 2 and d["estatus"] == "Recibido"

    docs = {x["serial"]: x for x in _mdb.taller_equipos.find({"recepcion_id": d["recepcion_id"]}, {"_id": 0})}
    assert set(docs) == {s1, s2}
    assert docs[s1]["trajo_tapa"] == "S" and docs[s1]["trajo_cable"] == "N"
    assert docs[s1]["diagnostico_previo"] == "TAMPER" and docs[s1]["diagnostico_otro_detalle"] is None
    assert docs[s2]["diagnostico_previo"] == "OTRO" and docs[s2]["diagnostico_otro_detalle"] == "Puerto USB sulfatado"
    assert docs[s2]["recepcion_numero"] == d["numero"] and docs[s2]["estatus"] == "Recibido"

    rec = _mdb.recepciones_equipos.find_one({"recepcion_id": d["recepcion_id"]}, {"_id": 0})
    assert rec and rec["numero"] == d["numero"] and len(rec["detalle"]) == 2

    a_rec = _mdb.audit_trails.find_one({"entidad": "recepciones_equipos", "accion": "CREATE", "registro_id": d["recepcion_id"]})
    assert a_rec and a_rec["modulo"] == "Taller" and a_rec["usuario_email"] == EMAIL
    for te in docs.values():
        a = _mdb.audit_trails.find_one({"entidad": "taller_equipos", "accion": "CREATE", "entidad_id": te["taller_equipo_id"]})
        assert a and a["modulo"] == "Taller"
        assert a["valores_nuevos"].get("diagnostico_previo") == te["diagnostico_previo"]

    p = s.get(f"{BASE_URL}/api/taller/recepciones/{d['recepcion_id']}/pdf")
    assert p.status_code == 200 and p.headers["content-type"].startswith("application/pdf")
    assert d["numero"] in p.headers.get("content-disposition", "")
    from pypdf import PdfReader
    text = "\n".join(pg.extract_text() or "" for pg in PdfReader(io.BytesIO(p.content)).pages)
    print(text)
    for needle in ["Relación de Equipos Recibidos", f"Nro. {d['numero']}", "Tapa", "Cable", "Diagnóstico Previo",
                   "Otro: Puerto USB sulfatado", "Tamper", s1, s2]:
        assert needle in text, f"missing {needle!r}"


def test_otro_detalle_truncated_255(s, ctx):
    ser = _ser()
    r = s.post(f"{BASE_URL}/api/taller/recepcion", json=_payload(ctx, [{"serial": ser, **OK, "diagnostico_previo": "OTRO",
                                                                         "diagnostico_otro_detalle": "x" * 400}]))
    assert r.status_code == 200
    CREATED_RECS.append(r.json()["recepcion_id"])
    assert len(_mdb.taller_equipos.find_one({"serial": ser})["diagnostico_otro_detalle"]) == 255


def test_all_seven_codes_accepted(s, ctx):
    codes = ["TAMPER", "LECTOR_CHIP_DANADO", "NO_ENCIENDE", "REPROGRAMACION", "PERDIDA_LLAVES", "SE_DESCONOCE_FALLA", "OTRO"]
    eq = [{"serial": _ser(), "trajo_tapa": "S", "trajo_cable": "S", "diagnostico_previo": c,
           "diagnostico_otro_detalle": "TEST det" if c == "OTRO" else "ignored"} for c in codes]
    r = s.post(f"{BASE_URL}/api/taller/recepcion", json=_payload(ctx, eq))
    assert r.status_code == 200, r.text
    rid = r.json()["recepcion_id"]
    CREATED_RECS.append(rid)
    docs = list(_mdb.taller_equipos.find({"recepcion_id": rid}))
    assert len(docs) == 7
    assert all(x["diagnostico_otro_detalle"] is None for x in docs if x["diagnostico_previo"] != "OTRO")


def test_pdf_404_and_auth(s):
    assert s.get(f"{BASE_URL}/api/taller/recepciones/rec_nope/pdf").status_code == 404
    assert requests.get(f"{BASE_URL}/api/taller/recepciones/rec_nope/pdf").status_code == 401
    assert requests.post(f"{BASE_URL}/api/taller/recepcion", json={"client_id": "x", "models": []}).status_code == 401


def test_empty_models_400(s, ctx):
    r = s.post(f"{BASE_URL}/api/taller/recepcion", json=_payload(ctx, []))
    assert r.status_code == 400
