# Iter418: suggested-contacts returns client contacts from all hierarchy levels with level/purposes
import os
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
PID = "prj_4775b7fc1958"


@pytest.fixture(scope="module")
def s():
    ss = requests.Session()
    r = ss.post(f"{BASE_URL}/api/auth/login", json={"email": "test_iter418_admin@example.com", "password": "TestIter418*Qa!"})
    if r.status_code != 200:
        pytest.skip(f"login failed {r.status_code}")
    tok = r.json().get("session_token") or r.json().get("token")
    ss.headers.update({"Authorization": f"Bearer {tok}"})
    return ss


@pytest.fixture(scope="module")
def contacts(s):
    r = s.get(f"{BASE_URL}/api/projects/{PID}/suggested-contacts")
    assert r.status_code == 200, r.text
    return r.json()


def test_requires_auth():
    r = requests.get(f"{BASE_URL}/api/projects/{PID}/suggested-contacts")
    assert r.status_code in (401, 403)


def test_404_unknown_project(s):
    assert s.get(f"{BASE_URL}/api/projects/prj_nope_xyz/suggested-contacts").status_code == 404


def test_client_contacts_have_level_fields(contacts):
    client = [c for c in contacts if c["source"] == "client"]
    assert client
    for c in client:
        assert c["level_label"] in ("Sucursal", "RIF / Razón Social", "Marca", "Grupo Económico")
        assert isinstance(c["purposes"], list)
        assert c["email"]
        assert "_id" not in c


def test_brand_contact_present(contacts):
    m = [c for c in contacts if c["email"].lower() == "test.marca@example.com"]
    assert m, "TEST Marca contact missing"
    c = m[0]
    assert c["level_label"] == "Marca" and c["scope"] == "marca"
    assert "facturacion" in c["purposes"]
    assert c["name"] == "TEST Marca"


def test_rif_email_present(contacts):
    m = [c for c in contacts if c["source"] == "client" and c["email"].lower() == "abastisimosupermercado@gmail.com"]
    assert m
    assert m[0]["level_label"] == "RIF / Razón Social"


def test_no_duplicate_client_emails(contacts):
    keys = [(c["email"].lower(), c["source"], c.get("bank_name") or "") for c in contacts]
    assert len(keys) == len(set(keys))


def test_bank_contacts_shape(contacts):
    for c in [c for c in contacts if c["source"] == "bank"]:
        assert c.get("bank_name") and c.get("email")
        assert "level_label" not in c
