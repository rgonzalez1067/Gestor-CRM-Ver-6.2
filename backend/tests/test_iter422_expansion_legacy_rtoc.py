# Iter422: R->C on a separate expansion row whose certified base row is legacy (cert_baseline None) — does the R->C product print?
import os, random, time, pytest, requests

BASE_URL = (os.environ.get('REACT_APP_BACKEND_URL') or open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0]).rstrip('/')
IMPL_UID = "user_3e41fd15d6d5"
ST = {}


@pytest.fixture(scope="module")
def s():
    ss = requests.Session()
    r = ss.post(f"{BASE_URL}/api/auth/login", json={"email": "qa.integradores@megasoft.com.ve", "password": "QaIntegr2026*Ok"})
    if r.status_code != 200:
        pytest.skip("login failed")
    ss.headers["Authorization"] = f"Bearer {r.json()['session_token']}"
    yield ss
    for k in ("b", "a"):
        if ST.get(k):
            ss.delete(f"{BASE_URL}/api/integrators/{ST[k]}")
    if ST.get("emp"):
        ss.delete(f"{BASE_URL}/api/integrator-companies/{ST['emp']}")


def _mk(s, app):
    r = s.post(f"{BASE_URL}/api/integrators", json={
        "name": "x", "integrator_type": "Integrador", "integration_type": "API REST", "app_name": app,
        "empresa_integradora_id": ST["emp"], "implementador": "Fernando Aloisi", "implementador_user_id": IMPL_UID,
        "principal_contact_name": "TEST C1", "principal_contact_email": "test.c1@example.com",
        "contacts": [{"name": "TEST C1", "email": "test.c1@example.com"}]})
    assert r.status_code == 200, r.text
    return r.json()


def test_flow(s):
    prods = s.get(f"{BASE_URL}/api/integrators/products").json()
    (p1, n1), (p2, n2) = [((p.get("service_id") or p.get("id")), p["name"]) for p in prods[:2]]
    r = s.post(f"{BASE_URL}/api/integrator-companies", json={
        "tipo_persona": "Jurídica", "razon_social": f"TEST_Empresa Iter422b {int(time.time())}",
        "rif": f"J-9{random.randint(1000000, 9999999)}-{random.randint(0, 9)}", "direccion_fiscal": "TEST",
        "contacts": [{"full_name": "TEST Corp", "email": "test.corp422b@example.com", "role": "Gerente"}]})
    ST["emp"] = r.json().get("empresa_id") or (r.json().get("empresa") or {}).get("empresa_id")
    a = _mk(s, "TEST_App422A")
    ST["a"] = a["integrator_id"]
    certs = {**a["certifications"], p1: "C", p2: "C"}
    r = s.put(f"{BASE_URL}/api/integrators/{ST['a']}", json={"name": a["name"], "integrator_type": "Integrador",
              "integration_type": "API REST", "app_name": "TEST_App422A", "integrator_status": "Certificado", "certifications": certs})
    print("A put", r.status_code, r.json().get("integrator_status"), r.json().get("cert_baseline"))
    b = _mk(s, "TEST_App422B")
    ST["b"] = b["integrator_id"]
    print("B scope", b["project_scope"])
    assert b["project_scope"] == "expansion"
    certs = {**b["certifications"], p1: "R", p2: "C"}
    r = s.put(f"{BASE_URL}/api/integrators/{ST['b']}", json={"name": b["name"], "integrator_type": "Integrador",
              "integration_type": "API REST", "app_name": "TEST_App422B", "integrator_status": b["integrator_status"], "certifications": certs})
    assert r.status_code == 200, r.text
    certs[p1] = "C"
    r = s.put(f"{BASE_URL}/api/integrators/{ST['b']}", json={"name": b["name"], "integrator_type": "Integrador",
              "integration_type": "API REST", "app_name": "TEST_App422B", "integrator_status": b["integrator_status"], "certifications": certs})
    print("B baseline", r.json().get("cert_baseline"))
    r = s.post(f"{BASE_URL}/api/integrators/{ST['b']}/close", data={"componente": "TEST_Comp", "version_componente": "1.0",
               "to_recipients": "test.c1@example.com"})
    print("close", r.status_code, r.text[:300])
    if r.status_code == 200:
        ST["b"] = None  # consumed
        certs_list = s.get(f"{BASE_URL}/api/integrators/{ST['a']}/certificates").json()
        print("certs of A:", certs_list if not isinstance(certs_list, list) else [(c.get("product_ids"), c.get("productos")) for c in certs_list])
        print("p1", p1, n1, "p2", p2, n2)
