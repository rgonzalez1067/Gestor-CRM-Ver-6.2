# Iter419 UI fixture: create/delete TEST_ group, brands and clients for mass contacts / brand_only UI checks.
import json, os, sys, requests
BASE = os.environ["REACT_APP_BACKEND_URL"].rstrip("/")
s = requests.Session()
tok = s.post(f"{BASE}/api/auth/login", json={"email": "test_iter419_admin@example.com", "password": "TestIter419*Admin"}).json()["session_token"]
s.headers["Authorization"] = f"Bearer {tok}"
F = "/tmp/ui419.json"
if sys.argv[1] == "create":
    gid = s.post(f"{BASE}/api/grupos-economicos", json={"name": "TEST_UIGrupo419"}).json()["group_id"]
    sh = {"full_name": "TEST UI Shared", "email": "test_ui_shared419@example.com", "phone": "111", "role": "Administrativo", "purposes": []}
    a = s.post(f"{BASE}/api/marcas", json={"name": "TEST_UIMarca419 A", "group_id": gid, "contacts": [sh]}).json()["brand_id"]
    b = s.post(f"{BASE}/api/marcas", json={"name": "TEST_UIMarca419 B", "contacts": []}).json()["brand_id"]
    c = s.post(f"{BASE}/api/marcas", json={"name": "TEST_UIMarca419 C", "contacts": [sh, {"full_name": "TEST UI OnlyC", "email": "test_ui_onlyc419@example.com", "role": "Técnico"}]}).json()["brand_id"]
    p = s.post(f"{BASE}/api/clients", json={"rif": "J-99419419-0", "legal_name": "TEST_UIRS419", "marca_id": b, "contacts": [sh]}).json()["client_id"]
    br = s.post(f"{BASE}/api/clients", json={"rif": "J-99419419-0", "legal_name": "TEST_UIRS419", "sucursal": "TEST Suc UI", "marca_id": b}).json()["client_id"]
    json.dump({"gid": gid, "A": a, "B": b, "C": c, "P": p, "BR": br}, open(F, "w")); print(open(F).read())
else:
    d = json.load(open(F))
    for k in ("BR", "P"):
        print(k, s.delete(f"{BASE}/api/clients/{d[k]}").status_code)
    for k in ("A", "B", "C"):
        print(k, s.delete(f"{BASE}/api/marcas/{d[k]}").status_code)
    print("g", s.delete(f"{BASE}/api/grupos-economicos/{d['gid']}").status_code)
