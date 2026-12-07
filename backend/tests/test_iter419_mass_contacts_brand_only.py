# Iter419: Mass "Mantenimiento de Contactos" (Marcas + Razón Social) and "Asignar solo Marca" (Razón Social).
# All write tests use TEST_ group/brands/clients created here and deleted on teardown (by id).
import os
import uuid
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
EMAIL = os.environ.get("ITER419_EMAIL", "test_iter419_admin@example.com")
PWD = os.environ.get("ITER419_PWD", "TestIter419*Admin")
SFX = uuid.uuid4().hex[:6]


@pytest.fixture(scope="module")
def s():
    ses = requests.Session()
    r = ses.post(f"{BASE_URL}/api/auth/login", json={"email": EMAIL, "password": PWD})
    if r.status_code != 200:
        pytest.skip(f"login failed {r.status_code}")
    ses.headers.update({"Authorization": f"Bearer {r.json()['session_token']}"})
    return ses


@pytest.fixture(scope="module")
def data(s):
    made = {"brands": [], "clients": [], "groups": []}
    g = s.post(f"{BASE_URL}/api/grupos-economicos", json={"name": f"TEST_Grupo419_{SFX}"})
    assert g.status_code == 200, g.text
    gid = g.json()["group_id"]; made["groups"].append(gid)
    shared = {"full_name": "TEST Shared", "email": f"test_shared_{SFX}@example.com", "phone": "111", "role": "Administrativo", "purposes": []}
    bA = s.post(f"{BASE_URL}/api/marcas", json={"name": f"TEST_MarcaA419_{SFX}", "group_id": gid, "contacts": [shared]}).json()
    bB = s.post(f"{BASE_URL}/api/marcas", json={"name": f"TEST_MarcaB419_{SFX}", "contacts": []}).json()
    bC = s.post(f"{BASE_URL}/api/marcas", json={"name": f"TEST_MarcaC419_{SFX}", "contacts": [shared, {"full_name": "TEST Only C", "email": f"test_onlyc_{SFX}@example.com", "role": "Técnico"}]}).json()
    for b in (bA, bB, bC):
        assert "brand_id" in b, b
        made["brands"].append(b["brand_id"])
    rif = f"J-9{SFX[:4].translate(str.maketrans('abcdef', '123456'))}419-0"
    p = s.post(f"{BASE_URL}/api/clients", json={"rif": rif, "legal_name": f"TEST_RS419_{SFX}", "marca_id": bB["brand_id"], "contacts": [shared]})
    assert p.status_code == 200, p.text
    made["clients"].append(p.json()["client_id"])
    br = s.post(f"{BASE_URL}/api/clients", json={"rif": rif, "legal_name": f"TEST_RS419_{SFX}", "sucursal": "TEST Suc", "marca_id": bB["brand_id"]})
    assert br.status_code == 200, br.text
    made["clients"].insert(0, br.json()["client_id"])
    yield {"gid": gid, "A": bA["brand_id"], "B": bB["brand_id"], "C": bC["brand_id"], "P": p.json()["client_id"],
           "BR": br.json()["client_id"], "shared": shared}
    for cid in made["clients"]:
        s.delete(f"{BASE_URL}/api/clients/{cid}")
    for bid in made["brands"]:
        s.delete(f"{BASE_URL}/api/marcas/{bid}")
    for gid in made["groups"]:
        s.delete(f"{BASE_URL}/api/grupos-economicos/{gid}")


def _brand_contacts(s, bid):
    return s.get(f"{BASE_URL}/api/marcas/{bid}").json().get("contacts") or []


def _bm(s, ids, ops):
    return s.post(f"{BASE_URL}/api/marcas/mass-action", json={"action": "contacts", "brand_ids": ids, "payload": {"ops": ops}})


class TestBrandMassContacts:
    def test_summary_union_dedup(self, s, data):
        r = s.post(f"{BASE_URL}/api/marcas/mass-contacts", json={"ids": [data["A"], data["B"], data["C"]]})
        assert r.status_code == 200
        j = r.json()
        assert j["total"] == 3
        by = {c["key"]: c for c in j["contacts"]}
        assert by[data["shared"]["email"].lower()]["count"] == 2
        assert by[f"test_onlyc_{SFX}@example.com"]["count"] == 1
        assert len(j["contacts"]) == 2

    def test_add_to_all(self, s, data):
        new = {"full_name": "TEST Added", "email": f"test_added_{SFX}@example.com", "phone": "222", "role": "Financiero", "purposes": ["facturacion"]}
        r = _bm(s, [data["A"], data["B"], data["C"]], [{"op": "add", "contact": new}])
        assert r.status_code == 200, r.text
        assert r.json()["processed"] == 3
        for b in (data["A"], data["B"], data["C"]):
            c = [x for x in _brand_contacts(s, b) if x.get("email") == new["email"]]
            assert len(c) == 1 and c[0]["role"] == "Financiero" and c[0]["purposes"] == ["facturacion"] and c[0].get("contact_id")

    def test_update_applies_only_where_present(self, s, data):
        key = data["shared"]["email"].lower()
        upd = {**data["shared"], "phone": "999", "role": "Director"}
        r = _bm(s, [data["A"], data["B"], data["C"]], [{"op": "update", "key": key, "contact": upd}])
        assert r.status_code == 200
        j = r.json()
        assert j["processed"] == 2
        assert [x["reasons"] for x in j["skipped"]] == [["Sin cambios"]]
        for b in (data["A"], data["C"]):
            c = [x for x in _brand_contacts(s, b) if x.get("email") == data["shared"]["email"]][0]
            assert c["phone"] == "999" and c["role"] == "Director"
        assert not [x for x in _brand_contacts(s, data["B"]) if x.get("email") == data["shared"]["email"]]

    def test_copy_to_all(self, s, data):
        key = f"test_onlyc_{SFX}@example.com"
        c = {"full_name": "TEST Only C", "email": key, "phone": "", "role": "Técnico", "purposes": []}
        r = _bm(s, [data["A"], data["B"], data["C"]], [{"op": "copy", "key": key, "contact": c}])
        assert r.status_code == 200
        for b in (data["A"], data["B"], data["C"]):
            assert len([x for x in _brand_contacts(s, b) if x.get("email") == key]) == 1

    def test_delete_from_all(self, s, data):
        key = f"test_onlyc_{SFX}@example.com"
        r = _bm(s, [data["A"], data["B"], data["C"]], [{"op": "delete", "key": key}])
        assert r.status_code == 200 and r.json()["processed"] == 3
        for b in (data["A"], data["B"], data["C"]):
            assert not [x for x in _brand_contacts(s, b) if x.get("email") == key]

    def test_invalid_contact_400(self, s, data):
        r = _bm(s, [data["A"]], [{"op": "add", "contact": {"full_name": "TEST x", "email": "bad"}}])
        assert r.status_code == 400 and "correo" in r.json()["detail"]
        r = _bm(s, [data["A"]], [{"op": "add", "contact": {"full_name": "", "email": "a@example.com"}}])
        assert r.status_code == 400

    def test_empty_ops_400(self, s, data):
        r = _bm(s, [data["A"]], [])
        assert r.status_code == 400

    def test_add_duplicate_email_case_insensitive_no_dup(self, s, data):
        dup = {"full_name": "TEST Added 2", "email": f"TEST_ADDED_{SFX}@example.com", "role": "Técnico"}
        r = _bm(s, [data["A"]], [{"op": "add", "contact": dup}])
        assert r.status_code == 200
        cs = [x for x in _brand_contacts(s, data["A"]) if (x.get("email") or "").lower() == f"test_added_{SFX}@example.com"]
        assert len(cs) == 1


class TestClientMassContacts:
    def test_summary_and_ops(self, s, data):
        ids = [data["P"], data["BR"]]
        r = s.post(f"{BASE_URL}/api/clients/mass-contacts", json={"ids": ids})
        assert r.status_code == 200
        j = r.json()
        assert j["total"] == 2
        assert {c["key"]: c["count"] for c in j["contacts"]}.get(data["shared"]["email"].lower()) == 1
        new = {"full_name": "TEST CliAdd", "email": f"test_cliadd_{SFX}@example.com", "role": "Operativo", "purposes": []}
        r = s.post(f"{BASE_URL}/api/clients/mass-action", json={"action": "contacts", "client_ids": ids, "payload": {"ops": [{"op": "add", "contact": new}]}})
        assert r.status_code == 200 and r.json()["processed"] == 2, r.text
        for cid in ids:
            cs = s.get(f"{BASE_URL}/api/clients/{cid}").json().get("contacts") or []
            assert any(c.get("email") == new["email"] for c in cs)
        r = s.post(f"{BASE_URL}/api/clients/mass-action", json={"action": "contacts", "client_ids": ids, "payload": {"ops": [{"op": "delete", "key": new["email"]}]}})
        assert r.status_code == 200 and r.json()["processed"] == 2


class TestBrandOnly:
    def test_brand_only_with_group(self, s, data):
        r = s.post(f"{BASE_URL}/api/clients/mass-action", json={"action": "brand_only", "client_ids": [data["P"], data["BR"]], "payload": {"marca_id": data["A"]}})
        assert r.status_code == 200, r.text
        j = r.json()
        assert j["processed"] == 1
        assert j["skipped"][0]["client_id"] == data["BR"] and j["skipped"][0]["reasons"] == ["Hereda la Marca de su Tienda Principal"]
        p = s.get(f"{BASE_URL}/api/clients/{data['P']}").json()
        assert p["marca_id"] == data["A"] and p["grupo_economico_id"] == data["gid"]
        br = s.get(f"{BASE_URL}/api/clients/{data['BR']}").json()
        assert br["marca_id"] == data["A"] and br["grupo_economico_id"] == data["gid"]

    def test_brand_only_without_group_clears_group(self, s, data):
        r = s.post(f"{BASE_URL}/api/clients/mass-action", json={"action": "brand_only", "client_ids": [data["P"]], "payload": {"marca_id": data["B"]}})
        assert r.status_code == 200
        p = s.get(f"{BASE_URL}/api/clients/{data['P']}").json()
        assert p["marca_id"] == data["B"] and not p.get("grupo_economico_id") and not p.get("grupo_economico")
        br = s.get(f"{BASE_URL}/api/clients/{data['BR']}").json()
        assert br["marca_id"] == data["B"] and not br.get("grupo_economico_id")

    def test_brand_only_invalid(self, s, data):
        r = s.post(f"{BASE_URL}/api/clients/mass-action", json={"action": "brand_only", "client_ids": [data["P"]], "payload": {"marca_id": "mrc_nope"}})
        assert r.status_code == 400

    def test_group_brand_still_works(self, s, data):
        bad = s.post(f"{BASE_URL}/api/clients/mass-action", json={"action": "group_brand", "client_ids": [data["P"]], "payload": {"marca_id": data["B"], "grupo_economico_id": data["gid"]}})
        assert bad.status_code == 400
        r = s.post(f"{BASE_URL}/api/clients/mass-action", json={"action": "group_brand", "client_ids": [data["P"]], "payload": {"marca_id": data["A"], "grupo_economico_id": data["gid"]}})
        assert r.status_code == 200 and r.json()["processed"] == 1
        assert s.get(f"{BASE_URL}/api/clients/{data['P']}").json()["marca_id"] == data["A"]


def test_real_brands_summary_readonly(s):
    r = s.post(f"{BASE_URL}/api/marcas/mass-contacts", json={"ids": ["mrc_31c33f7f5cb5", "mrc_ed3e14242afb", "mrc_f14928f54fdc"]})
    assert r.status_code == 200
    j = r.json()
    assert j["total"] == 3 and len(j["contacts"]) >= 2
    assert all(c["count"] == 1 for c in j["contacts"])


def test_no_auth_401():
    r = requests.post(f"{BASE_URL}/api/marcas/mass-contacts", json={"ids": []})
    assert r.status_code in (401, 403)
