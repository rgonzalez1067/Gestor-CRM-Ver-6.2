# Iter417: Equipment quote discount on creation + modification (new version) + PDF regeneration
import os
import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')
EMAIL = os.environ.get('T1_EMAIL', 'test_qa_t1@example.com')
PWD = os.environ.get('T1_PWD', 'TestT1Admin2026*Ok')
CREATED = []


@pytest.fixture(scope="module")
def s():
    ss = requests.Session()
    r = ss.post(f"{BASE_URL}/api/auth/login", json={"email": EMAIL, "password": PWD})
    if r.status_code != 200 or not r.json().get("session_token"):
        pytest.skip(f"login failed {r.status_code}")
    ss.headers.update({"Authorization": f"Bearer {r.json()['session_token']}"})
    yield ss
    for qid in CREATED:
        ss.delete(f"{BASE_URL}/api/quotes/{qid}")


@pytest.fixture(scope="module")
def client(s):
    r = s.get(f"{BASE_URL}/api/clients")
    data = r.json()
    data = data if isinstance(data, list) else data.get("clients", data.get("items", []))
    assert data, "no clients"
    return data[0]


def _create(s, client, disc_type=None, disc_value=0, disc_amt=0):
    payload = {
        "client_id": client["client_id"], "cliente_nombre": "TEST_" + (client.get("legal_name") or "x"),
        "cliente_rif": client.get("rif", ""), "equipment_type": "Verifone",
        "items": [{"name": "TEST_POS A", "hardware_type": "POS", "quantity": 2, "unit_price_usd": 100, "total_usd": 200}],
        "notes": "TEST_iter417", "discount_type": disc_type, "discount_value": disc_value, "discount_amount_usd": disc_amt,
    }
    r = s.post(f"{BASE_URL}/api/quotes/generate-equipment-pdf", json=payload)
    assert r.status_code == 200, r.text[:300]
    qid = r.headers.get("X-Quote-Id")
    CREATED.append(qid)
    return qid


class TestEquipDiscount:
    state = {}

    def test_create_with_discount_persisted_get_by_id(self, s, client):
        qid = _create(s, client, "percent", 10, 20)
        self.state["qid"] = qid
        q = s.get(f"{BASE_URL}/api/quotes/{qid}").json()
        assert abs(q["total_usd"] - 208.8) < 0.01, q["total_usd"]
        # discount fields must reach the frontend (dialog reads quote.discount_amount_usd)
        assert q.get("discount_amount_usd") == 20, f"GET /quotes/{{id}} discount fields: {q.get('discount_type')} {q.get('discount_value')} {q.get('discount_amount_usd')}"

    def test_list_endpoint_exposes_discount(self, s):
        qid = self.state["qid"]
        lst = s.get(f"{BASE_URL}/api/quotes").json()
        q = next((x for x in lst if x["quote_id"] == qid), None)
        assert q is not None
        assert q.get("discount_amount_usd") == 20 and q.get("discount_type") == "percent", \
            f"GET /quotes list strips discount: {q.get('discount_type')} {q.get('discount_amount_usd')}"

    def test_new_version_change_discount_to_amount(self, s):
        qid = self.state["qid"]
        d = s.post(f"{BASE_URL}/api/quotes/{qid}/duplicate", params={"mode": "new_version"})
        assert d.status_code == 200, d.text[:300]
        nid = d.json()["new_quote_id"]
        CREATED.append(nid)
        self.state["nid"] = nid
        upd = {"equipment_items": [{"hardware_id": "", "name": "TEST_POS A", "hardware_type": "POS", "quantity": 2,
                                    "unit_price_usd": 100, "total_usd": 200}],
               "subtotal_usd": 200, "total_usd": round(195 * 1.16, 2), "notes": "TEST_iter417 v2",
               "discount_type": "amount", "discount_value": 5, "discount_amount_usd": 5}
        r = s.put(f"{BASE_URL}/api/quotes/{nid}", json=upd)
        assert r.status_code == 200, r.text[:300]
        r = s.post(f"{BASE_URL}/api/quotes/{nid}/regenerate-equipment-pdf", json={})
        assert r.status_code == 200, r.text[:300]
        # verify persisted in DB via raw export (GET by id may strip)
        q = s.get(f"{BASE_URL}/api/quotes/{nid}").json()
        assert abs(q["total_usd"] - 226.2) < 0.01, q["total_usd"]
        assert q["discount_type"] == "amount" and q["discount_value"] == 5 and q["discount_amount_usd"] == 5
        assert q.get("version", 1) >= 2

    def test_pdf_contains_discount(self, s):
        nid = self.state["nid"]
        q = s.get(f"{BASE_URL}/api/quotes/{nid}").json()
        url = q.get("quote_pdf_url")
        assert url, "no pdf url"
        full = url if url.startswith("http") else f"{BASE_URL}{url if url.startswith('/api') else '/api' + url}"
        r = s.get(full)
        assert r.status_code == 200 and r.content[:4] == b"%PDF", f"{full} {r.status_code}"
        try:
            import io
            from pypdf import PdfReader
            txt = "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(r.content)).pages)
            assert "Descuento" in txt and "5.00" in txt, txt[-800:]
        except ImportError:
            pytest.skip("pypdf not installed")

    def test_add_discount_to_quote_without(self, s, client):
        qid = _create(s, client)
        q = s.get(f"{BASE_URL}/api/quotes/{qid}").json()
        assert abs(q["total_usd"] - 232) < 0.01
        d = s.post(f"{BASE_URL}/api/quotes/{qid}/duplicate", params={"mode": "new_version"}).json()
        nid = d["new_quote_id"]
        CREATED.append(nid)
        r = s.put(f"{BASE_URL}/api/quotes/{nid}", json={"discount_type": "percent", "discount_value": 10,
                                                        "discount_amount_usd": 20, "total_usd": 208.8, "subtotal_usd": 200})
        assert r.status_code == 200
        assert s.post(f"{BASE_URL}/api/quotes/{nid}/regenerate-equipment-pdf", json={}).status_code == 200
        q = s.get(f"{BASE_URL}/api/quotes/{nid}").json()
        assert abs(q["total_usd"] - 208.8) < 0.01
