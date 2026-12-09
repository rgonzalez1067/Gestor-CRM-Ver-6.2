# Iter424: Proyectos de Integración view data + matrix confirm persistence/audit
import os, uuid, pytest, requests
from pymongo import MongoClient

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')
if not BASE_URL:
    with open('/app/frontend/.env') as f:
        for l in f:
            if l.startswith('REACT_APP_BACKEND_URL='):
                BASE_URL = l.split('=', 1)[1].strip().rstrip('/')


def _mongo():
    env = {}
    with open('/app/backend/.env') as f:
        for l in f:
            if '=' in l:
                k, v = l.strip().split('=', 1)
                env[k] = v.strip('"')
    return MongoClient(env['MONGO_URL'])[env['DB_NAME']]


@pytest.fixture(scope='module')
def s():
    ss = requests.Session()
    r = ss.post(f"{BASE_URL}/api/auth/login", json={"email": "qa.integradores@megasoft.com.ve", "password": "QaIntegr2026*Ok"})
    if r.status_code != 200:
        pytest.skip(f"login failed {r.status_code}")
    tok = r.json().get('session_token') or r.json().get('token')
    ss.headers.update({"Authorization": f"Bearer {tok}"})
    return ss


@pytest.fixture(scope='module')
def test_proj():
    """Insert a TEST_ in-progress expansion project directly (avoids wizard emails)."""
    db = _mongo()
    iid = f"intg_TEST_{uuid.uuid4().hex[:8]}"
    db.integrators.insert_one({
        "integrator_id": iid, "name": "TEST_Matrix Integrador", "app_name": "TEST_App", "integrator_type": "Integrador",
        "integration_type": "PG", "integration_modality": "Rest", "integrator_status": "En proceso", "project_scope": "expansion",
        "certifications": {"prod_tdd_tdc": "S", "prod_c2p": "R"}, "componente_version": "TEST_v9.9",
        "contacts": [{"name": "TEST_Contact", "email": "test_contact@example.com", "phone": "000"}],
        "observations": "TEST_obs",
    })
    yield iid
    db.integrators.delete_one({"integrator_id": iid})


def test_list_contains_statuses(s):
    r = s.get(f"{BASE_URL}/api/integrators")
    assert r.status_code == 200
    data = r.json()
    items = data if isinstance(data, list) else data.get('items', [])
    from collections import Counter
    print("status counts:", Counter(i.get('integrator_status') for i in items))
    print("scope counts:", Counter(i.get('project_scope') for i in items))
    assert len(items) > 0


def test_matrix_confirm_persists_and_audits(s, test_proj):
    r = s.get(f"{BASE_URL}/api/integrators/{test_proj}")
    assert r.status_code == 200, r.text
    intg = r.json()
    payload = {k: intg[k] for k in ['name', 'integrator_type', 'integration_type', 'app_name', 'integration_modality',
                                    'integrator_status', 'certifications', 'contacts', 'componente_version', 'project_scope', 'observations'] if intg.get(k) is not None}
    payload['certifications'] = {"prod_tdd_tdc": "P", "prod_c2p": "C"}
    u = s.put(f"{BASE_URL}/api/integrators/{test_proj}", json=payload)
    assert u.status_code == 200, u.text
    g = s.get(f"{BASE_URL}/api/integrators/{test_proj}").json()
    assert g['certifications']['prod_tdd_tdc'] == 'P'
    assert g['certifications']['prod_c2p'] == 'C'
    assert g['componente_version'] == 'TEST_v9.9'
    assert g['contacts'] and g['contacts'][0]['name'] == 'TEST_Contact'
    db = _mongo()
    a = list(db.audit_trails.find({"accion": "MATRIZ_PRODUCTOS_ACTUALIZADA", "registro_id": test_proj}, {"_id": 0}))
    mine = [x for x in a if test_proj in str(x)]
    print(mine[:1])
    assert mine, "audit MATRIZ_PRODUCTOS_ACTUALIZADA not found"
