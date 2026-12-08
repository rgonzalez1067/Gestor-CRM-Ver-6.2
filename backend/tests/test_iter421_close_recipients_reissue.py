# Iter421: Close recipients (Para multi-select), grouped To+CC closure email, key-data reissue, audit_trails
import os, re, random, time, pytest, requests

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
    # cleanup only what we created
    if STATE.get("iid"):
        ss.delete(f"{BASE_URL}/api/integrators/{STATE['iid']}")
    if STATE.get("emp"):
        ss.delete(f"{BASE_URL}/api/integrator-companies/{STATE['emp']}")


def _full(intg, **patch):
    keys = ["name", "integrator_type", "integration_type", "app_name", "integration_modality", "integrator_status", "gestor",
            "categoria", "ticket_number", "certifications", "contacts", "integration_phase", "coordinador", "implementador",
            "implementador_user_id", "componente_version", "principal_contact_name", "principal_contact_email", "empresa_integradora_id", "email"]
    p = {k: intg.get(k) for k in keys if k in intg}
    p.update(patch)
    return p


class TestRecipients:
    def test_xetux_recipients(self, s):
        r = s.get(f"{BASE_URL}/api/integrators/int_37e69d627065/close/recipients")
        assert r.status_code == 200
        emails = [x["email"].lower() for x in r.json()["recipients"]]
        assert "acastellanos@xetux.com" in emails and "jperaza@xetux.com" in emails
        assert len(emails) == len(set(emails))
        for x in r.json()["recipients"]:
            assert set(x.keys()) >= {"name", "email", "role", "source"}

    def test_404(self, s):
        assert s.get(f"{BASE_URL}/api/integrators/int_nope_000/close/recipients").status_code == 404

    def test_create_test_project(self, s):
        rif = f"J-9{random.randint(1000000, 9999999)}-{random.randint(0, 9)}"
        r = s.post(f"{BASE_URL}/api/integrator-companies", json={
            "tipo_persona": "Jurídica", "razon_social": f"TEST_Empresa Iter421 {int(time.time())}", "rif": rif,
            "direccion_fiscal": "TEST dir", "contacts": [
                {"full_name": "TEST Corp One", "email": "test.corp1@example.com", "role": "Gerente"},
                {"full_name": "TEST Dup", "email": "TEST.c1@example.com", "role": "Dup"}]})
        assert r.status_code in (200, 201), r.text
        emp = r.json().get("empresa_id") or (r.json().get("empresa") or {}).get("empresa_id")
        assert emp
        STATE["emp"] = emp
        r = s.post(f"{BASE_URL}/api/integrators", json={
            "name": "x", "integrator_type": "Integrador", "integration_type": "API REST", "app_name": "TEST_App421",
            "empresa_integradora_id": emp, "implementador": "Fernando Aloisi", "implementador_user_id": IMPL_UID,
            "principal_contact_name": "TEST C1", "principal_contact_email": "test.c1@example.com",
            "email": "test.c2@example.com  'TEST C3' <test.c3@example.com>",
            "contacts": [{"name": "TEST C1", "email": "test.c1@example.com"}, {"name": "TEST C2", "email": "test.c2@example.com"},
                         {"name": "TEST C3", "email": "test.c3@example.com"}]})
        assert r.status_code == 200, r.text
        d = r.json()
        STATE["iid"] = d["integrator_id"]
        assert d["project_scope"] == "new"
        assert d["name"].startswith("TEST_Empresa")

    def test_recipients_dedup_and_empresa(self, s):
        r = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}/close/recipients")
        rec = r.json()["recipients"]
        emails = [x["email"].lower() for x in rec]
        assert emails.count("test.c1@example.com") == 1
        assert {"test.c1@example.com", "test.c2@example.com", "test.c3@example.com", "test.corp1@example.com"} <= set(emails)
        assert any(x["source"] == "Empresa Integradora" for x in rec)


class TestClose:
    def test_set_product_C(self, s):
        intg = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}").json()
        certs = dict(intg["certifications"]); pid = list(certs.keys())[0]
        certs[pid] = "C"; STATE["pid"] = pid
        r = s.put(f"{BASE_URL}/api/integrators/{STATE['iid']}", json=_full(intg, certifications=certs))
        assert r.status_code == 200, r.text
        assert r.json()["certifications"][pid] == "C"

    def test_close_empty_to_400(self, s):
        r = s.post(f"{BASE_URL}/api/integrators/{STATE['iid']}/close",
                   data={"componente": "TEST_Comp", "version_componente": "1.0", "to_recipients": " ", "responsable_email": "test.c1@example.com"})
        assert r.status_code == 400 and "Destinatario" in r.text

    def test_close_grouped(self, s):
        r = s.post(f"{BASE_URL}/api/integrators/{STATE['iid']}/close", data={
            "componente": "TEST_Comp", "version_componente": "1.0", "responsable_email": "test.c1@example.com",
            "to_recipients": "test.c1@example.com, test.c2@example.com", "extra_recipients": "test.cc@example.com"})
        assert r.status_code == 200, r.text
        d = r.json()
        assert d["certificate_generated"] is True
        assert d["integrator"]["integrator_status"] == "Certificado"
        n = d["notification"]
        assert n and sorted(n["recipients"]) == ["test.c1@example.com", "test.c2@example.com"], n

    def test_email_log_one_mail_to_cc(self, s):
        import asyncio
        from motor.motor_asyncio import AsyncIOMotorClient
        from dotenv import dotenv_values
        env = dotenv_values('/app/backend/.env')
        async def q():
            db = AsyncIOMotorClient(env['MONGO_URL'])[env['DB_NAME']]
            return await db.email_logs.find({"to": "test.c2@example.com"}, {"_id": 0, "to": 1, "cc": 1, "status": 1, "attachment_names": 1}).sort("created_at", -1).to_list(5)
        logs = asyncio.run(q())
        assert logs, "no email log"
        last = logs[0]
        print(last)
        assert sorted(last["to"]) == ["test.c1@example.com", "test.c2@example.com"]
        assert last["cc"] == ["test.cc@example.com"]


class TestReissue:
    def test_reissue_no_change_400(self, s):
        r = s.post(f"{BASE_URL}/api/integrators/{STATE['iid']}/certificates/reissue", data={})
        assert r.status_code == 400, r.text

    def test_app_name_change_marks_outdated(self, s):
        intg = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}").json()
        assert intg["integrator_status"] == "Certificado"
        r = s.put(f"{BASE_URL}/api/integrators/{STATE['iid']}", json=_full(intg, app_name="TEST_App421 Renamed", change_reason="TEST rename"))
        assert r.status_code == 200, r.text
        d = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}").json()
        assert d["cert_outdated"] is True and "Nombre del Aplicativo" in d["cert_outdated_reason"]
        certs = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}/certificates").json()["certificates"]
        assert certs[0]["status"] == "desactualizado"

    def test_reissue_ok(self, s):
        r = s.post(f"{BASE_URL}/api/integrators/{STATE['iid']}/certificates/reissue", data={})
        assert r.status_code == 200, r.text
        certs = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}/certificates").json()["certificates"]
        assert certs[0]["status"] == "vigente" and certs[0]["origin"] == "reissue"
        assert all(c["status"] == "reemplazado" for c in certs[1:])
        d = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}").json()
        assert d["cert_outdated"] is False
        # second reissue without changes -> 400
        assert s.post(f"{BASE_URL}/api/integrators/{STATE['iid']}/certificates/reissue", data={}).status_code == 400

    def test_componente_version_change_marks_outdated(self, s):
        intg = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}").json()
        r = s.put(f"{BASE_URL}/api/integrators/{STATE['iid']}", json=_full(intg, componente_version="TEST_Comp 2.0", change_reason="TEST componente version change"))
        assert r.status_code == 200, r.text
        d = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}").json()
        assert d["cert_outdated"] is True

    def test_razon_social_change_marks_outdated(self, s):
        # reissue first to clear
        assert s.post(f"{BASE_URL}/api/integrators/{STATE['iid']}/certificates/reissue", data={}).status_code == 200
        emp = s.get(f"{BASE_URL}/api/integrator-companies/{STATE['emp']}")
        e = emp.json() if emp.status_code == 200 else None
        if not e:
            lst = s.get(f"{BASE_URL}/api/integrator-companies").json()
            lst = lst if isinstance(lst, list) else lst.get("items") or lst.get("companies") or []
            e = next(x for x in lst if x["empresa_id"] == STATE["emp"])
        r = s.put(f"{BASE_URL}/api/integrator-companies/{STATE['emp']}", json={
            "tipo_persona": e["tipo_persona"], "razon_social": e["razon_social"] + " RENAMED", "rif": e["rif"],
            "direccion_fiscal": e["direccion_fiscal"], "contacts": e["contacts"]})
        assert r.status_code == 200, r.text
        d = s.get(f"{BASE_URL}/api/integrators/{STATE['iid']}").json()
        assert d["name"].endswith("RENAMED") and d["cert_outdated"] is True

    def test_audit_trails(self, s):
        r = s.get(f"{BASE_URL}/api/audit-trails", params={"registro": STATE["iid"], "page_size": 200})
        assert r.status_code == 200, r.text
        acts = [i.get("accion") for i in r.json()["items"]]
        print(acts)
        for a in ("CERTIFICADO_DESACTUALIZADO", "CERTIFICADO_REEMITIDO", "CORREO_CIERRE_ENVIADO"):
            assert a in acts, a
