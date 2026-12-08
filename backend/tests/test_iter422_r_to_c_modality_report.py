# Iter422: Matrix R->C (no recertificar -> cert_baseline, excluded from next certificate), S->P regression,
# partial PUT keeps other fields, and Productos para Integración "certificados por Modalidad" report (JSON + PDF)
import io, os, random, time, pytest, requests


def _url():
    u = os.environ.get('REACT_APP_BACKEND_URL')
    if not u:
        u = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0]
    return u.rstrip('/')


BASE_URL = _url()
IMPL_UID = "user_3e41fd15d6d5"  # Fernando Aloisi (has cert template)
STATE = {}


@pytest.fixture(scope="module")
def s():
    ss = requests.Session()
    r = ss.post(f"{BASE_URL}/api/auth/login", json={"email": "qa.integradores@megasoft.com.ve", "password": "QaIntegr2026*Ok"})
    if r.status_code != 200 or not r.json().get("session_token"):
        pytest.skip(f"login failed {r.status_code} {r.text[:200]}")
    ss.headers["Authorization"] = f"Bearer {r.json()['session_token']}"
    yield ss
    if STATE.get("iid"):
        ss.delete(f"{BASE_URL}/api/integrators/{STATE['iid']}")
    if STATE.get("emp"):
        ss.delete(f"{BASE_URL}/api/integrator-companies/{STATE['emp']}")


def _matrix_payload(intg, certs):
    # Mirrors Integrators.jsx toggleCert payload
    return {"name": intg["name"], "integrator_type": intg.get("integrator_type"), "integration_type": intg.get("integration_type"),
            "app_name": intg.get("app_name"), "integration_modality": intg.get("integration_modality"),
            "integrator_status": intg.get("integrator_status"), "gestor": intg.get("gestor"), "categoria": intg.get("categoria"),
            "last_contact_date": intg.get("last_contact_date"), "certifications": certs}


def _pdf_text(content):
    from pypdf import PdfReader
    return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(content)).pages)


class TestModalityReport:
    def test_report_json(self, s):
        r = s.get(f"{BASE_URL}/api/productos-integracion/reportes/modalidad")
        assert r.status_code == 200, r.text
        groups = r.json()
        assert isinstance(groups, list) and groups
        STATE["groups"] = groups
        for g in groups:
            assert set(g) >= {"modalidad", "total", "integradores", "apps"}
            assert g["total"] == len(g["apps"])
            assert g["integradores"] <= g["total"]
            for a in g["apps"]:
                assert "certifications" not in a and isinstance(a["productos"], list)
        # sort: Sin modalidad last, then by total desc
        names = [g["modalidad"] for g in groups]
        if "Sin modalidad" in names:
            assert names[-1] == "Sin modalidad"
        tots = [g["total"] for g in groups if g["modalidad"] != "Sin modalidad"]
        assert tots == sorted(tots, reverse=True)
        print("groups:", [(g["modalidad"], g["total"]) for g in groups])

    def test_total_matches_certified_count(self, s):
        r = s.get(f"{BASE_URL}/api/integrators")
        assert r.status_code == 200
        data = r.json()
        items = data if isinstance(data, list) else data.get("items") or data.get("integrators") or []
        n_cert = sum(1 for i in items if i.get("integrator_status") == "Certificado")
        total = sum(g["total"] for g in STATE["groups"])
        print("certified in list:", n_cert, "report total:", total)
        if items:
            assert total == n_cert

    def test_pdf_all(self, s):
        r = s.get(f"{BASE_URL}/api/productos-integracion/reportes/modalidad/pdf")
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("application/pdf") and r.content[:4] == b"%PDF"
        assert "Certificados_por_Modalidad_" in r.headers.get("content-disposition", "")
        txt = _pdf_text(r.content)
        total = sum(g["total"] for g in STATE["groups"])
        assert f"({total})" in txt

    def test_pdf_one_modality(self, s):
        g = STATE["groups"][0]
        r = s.get(f"{BASE_URL}/api/productos-integracion/reportes/modalidad/pdf", params={"modalidad": g["modalidad"]})
        assert r.status_code == 200 and r.content[:4] == b"%PDF"
        txt = _pdf_text(r.content)
        assert f"({g['total']})" in txt and g["modalidad"] in txt

    def test_pdf_sin_modalidad_and_unknown(self, s):
        r = s.get(f"{BASE_URL}/api/productos-integracion/reportes/modalidad/pdf", params={"modalidad": "Sin modalidad"})
        assert r.status_code == 200 and r.content[:4] == b"%PDF"
        r = s.get(f"{BASE_URL}/api/productos-integracion/reportes/modalidad/pdf", params={"modalidad": "TEST_NOPE"})
        assert r.status_code == 200 and "(0)" in _pdf_text(r.content)

    def test_requires_auth(self):
        assert requests.get(f"{BASE_URL}/api/productos-integracion/reportes/modalidad").status_code in (401, 403)
        assert requests.get(f"{BASE_URL}/api/productos-integracion/reportes/modalidad/pdf").status_code in (401, 403)


class TestRtoC:
    def test_create_project(self, s):
        prods = s.get(f"{BASE_URL}/api/integrators/products").json()
        prods = prods if isinstance(prods, list) else prods.get("products", [])
        assert len(prods) >= 3
        STATE["p"] = [(p.get("service_id") or p.get("id"), p.get("name")) for p in prods[:3]]
        rif = f"J-9{random.randint(1000000, 9999999)}-{random.randint(0, 9)}"
        r = s.post(f"{BASE_URL}/api/integrator-companies", json={
            "tipo_persona": "Jurídica", "razon_social": f"TEST_Empresa Iter422 {int(time.time())}", "rif": rif,
            "direccion_fiscal": "TEST dir", "contacts": [{"full_name": "TEST Corp", "email": "test.corp422@example.com", "role": "Gerente"}]})
        assert r.status_code in (200, 201), r.text
        STATE["emp"] = r.json().get("empresa_id") or (r.json().get("empresa") or {}).get("empresa_id")
        r = s.post(f"{BASE_URL}/api/integrators", json={
            "name": "x", "integrator_type": "Integrador", "integration_type": "API REST", "app_name": "TEST_App422",
            "empresa_integradora_id": STATE["emp"], "implementador": "Fernando Aloisi", "implementador_user_id": IMPL_UID,
            "principal_contact_name": "TEST C1", "principal_contact_email": "test.c1@example.com", "componente_version": "TEST_Comp 1.0",
            "contacts": [{"name": "TEST C1", "email": "test.c1@example.com"}]})
        assert r.status_code == 200, r.text
        STATE["iid"] = r.json()["integrator_id"]
        STATE["intg"] = r.json()

    def test_set_r_and_c(self, s):
        (p1, _), (p2, _), (p3, _) = STATE["p"]
        certs = {**(STATE["intg"].get("certifications") or {}), p1: "R", p2: "C", p3: "S"}
        r = s.put(f"{BASE_URL}/api/integrators/{STATE['iid']}", json=_matrix_payload(STATE["intg"], certs))
        assert r.status_code == 200, r.text
        d = r.json()
        assert d["certifications"][p1] == "R" and d["certifications"][p3] == "S"
        assert p1 not in (d.get("cert_baseline") or [])
        STATE["intg"] = d

    def test_r_to_c_adds_baseline_keeps_fields(self, s):
        (p1, _), (p2, _), (p3, _) = STATE["p"]
        certs = {**STATE["intg"]["certifications"], p1: "C"}
        r = s.put(f"{BASE_URL}/api/integrators/{STATE['iid']}", json=_matrix_payload(STATE["intg"], certs))
        assert r.status_code == 200, r.text
        g = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}").json()
        assert g["certifications"][p1] == "C"
        assert p1 in (g.get("cert_baseline") or []) and p2 not in (g.get("cert_baseline") or [])
        assert g.get("componente_version") == "TEST_Comp 1.0"
        assert g.get("principal_contact_email") == "test.c1@example.com"
        assert any(c.get("email") == "test.c1@example.com" for c in g.get("contacts") or [])
        assert g.get("implementador_user_id") == IMPL_UID
        STATE["intg"] = g

    def test_s_to_p(self, s):
        (p1, _), (p2, _), (p3, _) = STATE["p"]
        certs = {**STATE["intg"]["certifications"], p3: "P"}
        r = s.put(f"{BASE_URL}/api/integrators/{STATE['iid']}", json=_matrix_payload(STATE["intg"], certs))
        assert r.status_code == 200
        g = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}").json()
        assert g["certifications"][p3] == "P" and p1 in g["cert_baseline"]
        assert g.get("componente_version") == "TEST_Comp 1.0"
        STATE["intg"] = g

    def test_preview_excludes_r_to_c_product(self, s):
        (p1, n1), (p2, n2), _ = STATE["p"]
        r = s.post(f"{BASE_URL}/api/integrators/{STATE['iid']}/close/preview",
                   data={"componente": "TEST_Comp", "version_componente": "1.0"})
        assert r.status_code == 200, r.text[:300]
        txt = " ".join(_pdf_text(r.content).split())
        print("preview text:", txt[:800])
        assert n2 in txt, "freshly certified product must print"
        assert n1 not in txt, "R->C product must NOT print on next certificate"

    def test_c_to_na_prunes_baseline(self, s):
        (p1, _), _, _ = STATE["p"]
        certs = {**STATE["intg"]["certifications"], p1: "N/A"}
        r = s.put(f"{BASE_URL}/api/integrators/{STATE['iid']}", json=_matrix_payload(STATE["intg"], certs))
        assert r.status_code == 200
        g = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}").json()
        assert p1 not in (g.get("cert_baseline") or [])
