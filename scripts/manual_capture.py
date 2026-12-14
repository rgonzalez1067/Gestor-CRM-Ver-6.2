"""Captura pantallas para los manuales de usuario (Integradores + Ventas)."""
import asyncio, json, os, sys
import requests
from playwright.async_api import async_playwright

BASE = os.environ["APP_URL"]
OUT = "/app/docs/manual_shots"
os.makedirs(OUT, exist_ok=True)
EMAIL, PWD = "qa.integradores@megasoft.com.ve", "QaIntegr2026*Ok"
PROJ = "int_4f59193d1eac"
EMP = "emp_d5282a00764e"
APP_CERT = "int_393f7e75d799"
GROUP, BRAND, CLIENT = "grp_a80ef506f35b", "mrc_5fdbd559aab4", "cli_2503893281a8"
ONLY = set(sys.argv[1:])


async def main():
    r = requests.post(f"{BASE}/api/auth/login", json={"email": EMAIL, "password": PWD}).json()
    token, user = r["session_token"], r["user"]
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1600, "height": 900})
        await ctx.add_init_script(f"localStorage.setItem('session_token', {json.dumps(token)});"
                                  f"localStorage.setItem('user', {json.dumps(json.dumps(user))});")
        page = await ctx.new_page()

        async def shot(name, locator=None):
            await page.wait_for_timeout(900)
            path = f"{OUT}/{name}.png"
            if locator is not None:
                await locator.screenshot(path=path)
            else:
                await page.screenshot(path=path)
            print("OK", name, flush=True)

        async def go(path, wait):
            await page.goto(BASE + path, wait_until="domcontentloaded")
            await page.wait_for_selector(wait, timeout=25000)
            await page.wait_for_timeout(1500)

        async def esc():
            await page.keyboard.press("Escape"); await page.wait_for_timeout(500)

        async def dialog():
            return page.locator('[role="dialog"]').last

        steps = []
        def step(fn):
            steps.append(fn); return fn

        tid = lambda t: page.locator(f'[data-testid="{t}"]').first

        @step
        async def int_directorio():
            await go("/integrators", '[data-testid="company-directory"]')
            await shot("int_01_directorio")
            await page.fill('[data-testid="company-search"]', "3MIT"); await page.wait_for_timeout(1200)
            await tid(f"company-toggle-{EMP}").click(); await page.wait_for_timeout(1200)
            await shot("int_02_directorio_expandido")
            await tid(f"company-ficha-btn-{EMP}").click(); await page.wait_for_timeout(1500)
            await shot("int_03_ficha_empresa", await dialog()); await esc()
            await tid(f"company-app-view-{APP_CERT}").click()
            await page.wait_for_selector('[data-testid="app-ficha-dialog"]', timeout=15000)
            await shot("int_04_app_datos", tid("app-ficha-dialog"))
            for t, n in [("app-tab-matrix", "int_05_app_matriz"), ("app-tab-contacts", "int_06_app_contactos"), ("app-tab-certs", "int_07_app_certificados")]:
                await tid(t).click(); await page.wait_for_timeout(1200)
                await shot(n, tid("app-ficha-dialog"))
            await esc()
            try:
                await tid("directory-maintenance").scroll_into_view_if_needed()
                await shot("int_08_mantenimiento", tid("directory-maintenance"))
            except Exception as e:
                print("skip mantenimiento", e)
            await tid("new-company-btn").click(); await page.wait_for_timeout(1000)
            await shot("int_09_nueva_empresa", await dialog()); await esc()

        @step
        async def int_proyectos():
            await go("/integrators", '[data-testid="company-directory"]')
            await tid("integrators-view-projects").click(); await page.wait_for_timeout(2500)
            await shot("int_10_proyectos")
            await tid("filter-project-type-expansion").click(); await page.wait_for_timeout(1200)
            await shot("int_11_proyectos_filtro_tipo")
            await tid("filter-project-type-all").click(); await page.wait_for_timeout(800)
            row = tid(f"integrator-row-{PROJ}")
            await row.scroll_into_view_if_needed()
            await shot("int_12_acciones", tid(f"actions-{PROJ}"))
            for t, n in [("detail", "int_13_matriz"), ("timeline", "int_14_historico"), ("bitacora", "int_15_bitacora"),
                         ("notify", "int_16_notificar"), ("edit", "int_17_editar"), ("close-project", "int_18_cierre"),
                         ("suspend-project", "int_19_suspender")]:
                try:
                    await tid(f"{t}-{PROJ}").click(); await page.wait_for_timeout(2000)
                    await shot(n, await dialog())
                    if t == "close-project":
                        nxt = page.locator('[data-testid="close-modal1-next"]')
                        if await nxt.count():
                            await nxt.first.click(); await page.wait_for_timeout(1500)
                            await shot("int_18b_cierre_paso2", await dialog())
                    await esc(); await esc()
                except Exception as e:
                    print("skip", n, e); await esc()

        @step
        async def extra():
            await go("/integrators", '[data-testid="company-directory"]')
            await tid("integrators-view-projects").click(); await page.wait_for_timeout(2500)
            X = "int_37e69d627065"
            await tid(f"integrator-row-{X}").scroll_into_view_if_needed()
            for t, n in [("timeline", "int_14_historico"), ("bitacora", "int_15_bitacora")]:
                await tid(f"{t}-{X}").click(); await page.wait_for_timeout(2000)
                await shot(n, await dialog()); await esc()
            await tid(f"close-project-{PROJ}").click(); await page.wait_for_timeout(1500)
            d = await dialog()
            inputs = d.locator("input")
            await inputs.nth(0).fill("Plugin WooCommerce"); await inputs.nth(1).fill("v2.4.1")
            await tid("close-modal1-next").click(); await page.wait_for_timeout(3000)
            await shot("int_18b_cierre_paso2", await dialog()); await esc(); await esc()

        @step
        async def int_toolbar():
            await go("/integrators", '[data-testid="company-directory"]')
            await shot("int_20_barra", page.locator('[data-testid="create-integrator-btn"]').locator("xpath=../.."))
            for t, n in [("create-integrator-btn", "int_21_nuevo_proyecto"), ("summary-btn", "int_22_resumen"),
                         ("cert-config-btn", "int_23_certificado"), ("mass-comm-btn", "int_24_comunicacion_masiva"),
                         ("import-integrators-btn", "int_25_importar"), ("purge-integrators-btn", "int_26_vaciar")]:
                try:
                    await tid(t).click(); await page.wait_for_timeout(1800)
                    await shot(n, await dialog()); await esc(); await esc()
                except Exception as e:
                    print("skip", n, e); await esc()
            await go("/integrators/communications", "main")
            await page.wait_for_timeout(2000)
            await shot("int_27_plantillas")

        @step
        async def productos():
            await go("/catalogs/productos-integracion", '[data-testid="productos-table"]')
            await shot("pi_01_catalogo")
            cell = page.locator('[data-testid^="producto-certificados-"]').first
            await cell.hover(); await page.wait_for_timeout(1500)
            await shot("pi_02_hover_certificados")
            await page.mouse.move(5, 5)
            await tid("productos-modality-report-btn").click(); await page.wait_for_timeout(2000)
            await shot("pi_03_reporte_modalidad", await dialog()); await esc()
            await page.locator('[data-testid^="producto-edit-"]').first.click(); await page.wait_for_timeout(1200)
            await shot("pi_04_editar_producto", await dialog()); await esc()

        @step
        async def ventas():
            await go("/grupos-economicos", '[data-testid="economic-groups-page"]')
            await page.fill('[data-testid="group-search-input"]', "Casiolandia"); await page.wait_for_timeout(1200)
            await tid(f"group-expand-{GROUP}").click(); await page.wait_for_timeout(1800)
            await shot("v_01_grupos")
            await tid(f"group-edit-{GROUP}").click(); await page.wait_for_timeout(2000)
            dlg = tid("group-dialog")
            await shot("v_02_grupo_ficha", dlg)
            await dlg.evaluate("e => e.scrollTop = e.scrollHeight / 2"); await page.wait_for_timeout(600)
            await shot("v_03_grupo_caracteristicas", dlg); await esc()
            await go("/marcas", '[data-testid="brands-page"]')
            await page.fill('[data-testid="brand-search-input"]', "CUBITT MARGARITA"); await page.wait_for_timeout(1200)
            await tid(f"brand-expand-{BRAND}").click(); await page.wait_for_timeout(1500)
            await shot("v_04_marcas")
            await tid(f"brand-edit-{BRAND}").click(); await page.wait_for_timeout(2000)
            d = await dialog(); await shot("v_05_marca_ficha", d)
            await d.evaluate("e => e.scrollTop = e.scrollHeight"); await page.wait_for_timeout(600)
            await shot("v_06_marca_contactos", d); await esc()
            await tid(f"brand-mass-select-{BRAND}").click(); await page.wait_for_timeout(500)
            await tid("mass-actions-btn").click(); await page.wait_for_timeout(800)
            await shot("v_07_marca_acciones_masivas"); await esc()
            await go("/clients", '[data-testid="clients-page"]')
            await page.fill('input[placeholder^="Buscar por RIF, nombre"]', "J000115486"); await page.wait_for_timeout(2500)
            await shot("v_08_clientes")
            try:
                await tid(f"drilldown-toggle-{CLIENT}").click(); await page.wait_for_timeout(1800)
                await shot("v_09_sucursales")
            except Exception as e:
                print("skip drill", e)
            await tid(f"client-actions-{CLIENT}").click(); await page.wait_for_timeout(600)
            await page.get_by_role("menuitem", name="Editar").first.click(); await page.wait_for_timeout(2500)
            d = await dialog(); await shot("v_10_rif_ficha", d)
            for frac, n in [(0.35, "v_11_rif_caracteristicas"), (0.65, "v_12_rif_herencia"), (1.0, "v_13_rif_contactos")]:
                await d.evaluate(f"e => {{ const s=[e, ...e.querySelectorAll('*')].find(x=>x.scrollHeight>x.clientHeight+20 && getComputedStyle(x).overflowY!='visible'); if(s) s.scrollTop = s.scrollHeight*{frac}; }}")
                await page.wait_for_timeout(700); await shot(n, d)
            await esc()

        SID = "int_25f4d4aa67d9"
        X = "int_37e69d627065"

        async def to_projects():
            await go("/integrators", '[data-testid="company-directory"]')
            await tid("integrators-view-projects").click(); await page.wait_for_timeout(2500)

        async def pick(trigger, idx=0, name=None):
            await tid(trigger).click(); await page.wait_for_timeout(600)
            opt = page.get_by_role("option", name=name).first if name else page.get_by_role("option").nth(idx)
            await opt.click(); await page.wait_for_timeout(600)

        @step
        async def ops():
            await to_projects()
            try:
                await shot("o_01_kpis", page.get_by_text("Total Activos", exact=True).locator("xpath=ancestor::div[contains(@class,'grid')][1]"))
            except Exception as e: print("skip kpis", e)
            try:
                await shot("o_02_filtros", tid("filter-project-type").locator("xpath=.."))
            except Exception as e: print("skip filtros", e)
            await tid("filter-status").click(); await page.wait_for_timeout(700)
            await shot("o_03_filtro_estatus"); await esc()
            await page.fill('input[placeholder*="Buscar"]', "Steam"); await page.wait_for_timeout(1500)
            await shot("o_04_busqueda")
            await tid(f"detail-{SID}").click(); await page.wait_for_timeout(2000)
            dlg = tid("project-matrix-dialog")
            await shot("o_05_matriz_inicial", dlg)
            cells = dlg.locator('[data-testid^="matrix-cell-"]')
            n = await cells.count(); changed = 0
            for i in range(n):
                t = (await cells.nth(i).inner_text()).strip()
                if t.startswith("S") or t.startswith("C") or t.endswith("S") or t.endswith("C"):
                    await cells.nth(i).click(); await page.wait_for_timeout(300); changed += 1
                if changed >= 2: break
            await shot("o_06_matriz_cambios", dlg)
            await tid("matrix-cancel-btn").click(); await page.wait_for_timeout(1000)
            await esc()
            await tid(f"bitacora-{SID}").click(); await page.wait_for_timeout(1500)
            await page.fill('[data-testid="bitacora-description"]', "Reunión de seguimiento: el integrador confirma pruebas de Pago Móvil para la próxima semana.")
            await page.fill('[data-testid="bitacora-contact-input"]', "Responsable técnico")
            await page.fill('[data-testid="bitacora-commitment"]', "Enviar evidencias de pruebas")
            await shot("o_07_bitacora_llena", tid("bitacora-modal")); await esc()
            await tid(f"notify-{SID}").click(); await page.wait_for_timeout(2000)
            await shot("o_08_notificar", await dialog()); await esc()
            await tid(f"edit-{SID}").click(); await page.wait_for_timeout(1800)
            d = await dialog(); await shot("o_09_editar_1", d)
            await d.evaluate("e => { const s=[e, ...e.querySelectorAll('*')].find(x=>x.scrollHeight>x.clientHeight+20 && getComputedStyle(x).overflowY!='visible'); if(s) s.scrollTop = s.scrollHeight; }")
            await page.wait_for_timeout(700); await shot("o_10_editar_2", d); await esc()
            await tid(f"close-project-{SID}").click(); await page.wait_for_timeout(1500)
            d = await dialog(); inputs = d.locator("input")
            await inputs.nth(0).fill("Plugin WooCommerce"); await inputs.nth(1).fill("v2.4.1")
            await shot("o_11_cierre_paso1", d)
            await tid("close-modal1-next").click()
            try:
                await page.wait_for_selector('[data-testid="close-preview-modal"]', timeout=25000); await page.wait_for_timeout(3000)
                await shot("o_12_cierre_vista_previa", tid("close-preview-modal"))
                await tid("close-preview-approve").click(); await page.wait_for_timeout(2500)
                await shot("o_13_cierre_destinatarios", await dialog())
            except Exception as e: print("skip preview", e)
            await esc(); await esc(); await esc()
            await page.fill('input[placeholder*="Buscar"]', ""); await page.wait_for_timeout(1200)
            await tid(f"suspend-project-{SID}").click(); await page.wait_for_timeout(1200)
            await page.fill('[data-testid="suspend-reason-input"]', "El integrador solicitó pausar el proyecto hasta el próximo trimestre por cambios internos.")
            await shot("o_14_suspender_lleno", tid("suspend-project-dialog")); await tid("suspend-cancel-btn").click(); await page.wait_for_timeout(500)
            try:
                await tid(f"integrator-row-{X}").scroll_into_view_if_needed()
                await shot("o_15_fila_suspendida", tid(f"integrator-row-{X}"))
                await tid(f"reactivate-project-{X}").click(); await page.wait_for_timeout(1200)
                await shot("o_16_reactivar", await dialog()); await esc()
            except Exception as e: print("skip reactivar", e)
            await tid(f"timeline-{X}").click(); await page.wait_for_timeout(1500)
            await page.fill('[data-testid="timeline-search"]', "suspend"); await page.wait_for_timeout(800)
            await shot("o_17_historico_busqueda", tid("timeline-modal")); await esc()

        @step
        async def wizard():
            await go("/integrators", '[data-testid="company-directory"]')
            await tid("create-integrator-btn").click(); await page.wait_for_timeout(1200)
            await page.fill('[data-testid="wizard-name-search"]', "Steam"); await page.wait_for_timeout(1500)
            await shot("w_01_busqueda", await dialog())
            await page.fill('[data-testid="wizard-name-search"]', "Comercializadora Demo Manual"); await page.wait_for_timeout(1200)
            await shot("w_02_no_existe", await dialog())
            await tid("wizard-register-new-btn").click(); await page.wait_for_timeout(1200)
            await shot("w_03_alta_nuevo", await dialog())
            await esc(); await page.wait_for_timeout(800)
            await tid("create-integrator-btn").click(); await page.wait_for_timeout(1200)
            await page.fill('[data-testid="wizard-name-search"]', "Steam"); await page.wait_for_timeout(1500)
            await tid("wizard-suggestion").click(); await page.wait_for_timeout(2000)
            await shot("w_04_paso2", await dialog())
            await tid("wizard-scope-expansion").click(); await page.wait_for_timeout(800)
            r = page.locator('[data-testid^="wizard-expand-radio-"]').first
            await r.click(); await page.wait_for_timeout(1200)
            await shot("w_05_ampliacion", await dialog())
            await tid("wizard-scope-new-type").click(); await page.wait_for_timeout(1000)
            await shot("w_06_nuevo_tipo", await dialog())
            await tid("wizard-scope-test-env").click(); await page.wait_for_timeout(1000)
            await shot("w_07_ambiente_prueba", await dialog()); await esc()

        @step
        async def direct():
            await go("/direct-projects", '[data-testid="direct-project-page"]')
            await shot("dp_01_inicio")
            await tid("dp-quote-type").click(); await page.wait_for_timeout(600)
            await shot("dp_02_tipo_proyecto", tid("dp-params-card"))
            await page.get_by_role("option", name="VPOS", exact=True).click(); await page.wait_for_timeout(800)
            await tid("scope-level-MARCA").click(); await page.wait_for_timeout(1200)
            await shot("dp_03_nivel", tid("dp-params-card"))
            try:
                await page.fill('[data-testid="scope-brands-search"]', "TODOHOGAR"); await page.wait_for_timeout(800)
            except Exception: pass
            await tid("scope-brands-check-mrc_e60c7af06467").click(); await page.wait_for_timeout(2000)
            await tid("scope-rifs-check-cli_f46d67bcc1cc").click(); await page.wait_for_timeout(3000)
            await shot("dp_04_alcance_sucursales", tid("dp-params-card"))
            try: await shot("dp_05_grilla_sucursales", tid("scope-stores-grid"))
            except Exception as e: print("skip grid", e)
            await tid("dp-sponsor-type-cliente").click(); await page.wait_for_timeout(800)
            await tid("dp-sponsor-type-block").evaluate("e => e.scrollIntoView({block:'center'})")
            await shot("dp_06_patrocinio_cliente", tid("dp-sponsor-type-block"))
            await tid("dp-sponsor-type-banco").click(); await page.wait_for_timeout(500)
            await pick("dp-sponsor-bank", name="Banco Mercantil")
            await tid("dp-sponsor-type-block").evaluate("e => e.scrollIntoView({block:'center'})")
            await shot("dp_07_patrocinio_banco", tid("dp-sponsor-type-block"))
            await tid("dp-integrator").click(); await page.wait_for_timeout(700)
            await page.get_by_role("option").nth(2).click(); await page.wait_for_timeout(1200)
            try:
                if await tid("dp-integrator-app").count(): await pick("dp-integrator-app", 0)
            except Exception: pass
            await pick("dp-pinpad-model", 0)
            await pick("dp-pinpad-provider", name="El cliente")
            await tid("dp-add-pinpad-serial").click(); await page.wait_for_timeout(400)
            await page.locator('input[placeholder="Serial"]').first.fill("PP-000123456")
            await shot("dp_08_integracion_hw", tid("dp-integration-card"))
            await pick("dp-reel-bank-select", name="Banco Mercantil")
            await tid("dp-reel-select-all").click(); await page.wait_for_timeout(500)
            await shot("dp_09_reel_selector", tid("dp-reel-selector"))
            await tid("dp-reel-add-selected").click(); await page.wait_for_timeout(1000)
            await shot("dp_10_reel_grilla", tid("dp-boxes-grid").locator("xpath=ancestor::div[contains(@class,'rounded-xl') or contains(@class,'rounded-lg')][1]"))
            try:
                await shot("dp_11_tecnicos_campos", tid("dp-server-name").locator("xpath=ancestor::div[contains(@class,'grid')][1]"))
            except Exception as e: print("skip tech", e)
            await tid("dp-attachments-card").scroll_into_view_if_needed()
            await page.fill('[data-testid="dp-instructions"]', "Coordinar instalación con el gerente de cada tienda en horario no comercial.")
            await shot("dp_12_anexos", tid("dp-attachments-card"))
            await tid("dp-instructions").scroll_into_view_if_needed(); await page.wait_for_timeout(500)
            await tid("dp-errors").evaluate("e => e.scrollIntoView({block:'center'})")
            await shot("dp_13_errores_envio", tid("dp-errors"))
            await go("/projects/prj_cb903fb15ca4", "main"); await page.wait_for_timeout(3500)
            await shot("dp_14_proyecto_creado")

        P1, P2 = "prj_95c22f8ae12c", "prj_4775b7fc1958"

        async def dshot(name):
            await shot(name, await dialog())

        async def try_(name, fn):
            try:
                await fn()
            except Exception as e:
                print("skip", name, str(e)[:160]); await esc()

        @step
        async def projects():
            await go("/projects", '[data-testid="projects-page"]')
            await page.wait_for_timeout(2500)
            await shot("pr_01_lista")
            await try_("kpis", lambda: shot("pr_02_kpis", page.get_by_text("Por Asignar", exact=True).first.locator("xpath=ancestor::div[contains(@class,'grid')][1]")))
            await try_("filtros", lambda: shot("pr_03_filtros", tid("project-search").locator("xpath=ancestor::div[contains(@class,'flex')][2]")))
            await try_("acciones", lambda: shot("pr_04_acciones_fila", tid(f"actions-grid-{P1}")))
            await try_("fila", lambda: shot("pr_05_fila", tid(f"project-row-{P1}")))
            async def assign():
                await tid(f"assign-btn-{P1}").click(); await page.wait_for_timeout(1500); await dshot("pr_06_asignar"); await esc()
            await try_("assign", assign)
            async def bulk():
                await tid("bulk-reassign-open-btn").click(); await page.wait_for_timeout(1500); await dshot("pr_07_reasignacion_masiva"); await esc()
            await try_("bulk", bulk)
            async def follow():
                await tid("projects-followup-report-btn").click(); await page.wait_for_timeout(2000); await dshot("pr_08_reporte_seguimiento"); await esc()
            await try_("follow", follow)
            async def tpl():
                await tid("projects-templates-btn").click(); await page.wait_for_timeout(1800); await dshot("pr_09_plantillas"); await esc()
            await try_("tpl", tpl)
            async def trash():
                await tid("projects-trash-btn").click(); await page.wait_for_timeout(1800); await dshot("pr_10_papelera"); await esc()
            await try_("trash", trash)
            async def commit():
                await tid(f"commitment-btn-{P1}").click(); await page.wait_for_timeout(1500); await dshot("pr_11_compromiso"); await esc()
            await try_("commit", commit)
            async def master():
                await tid(f"master-edit-btn-{P1}").click(); await page.wait_for_timeout(1800); await dshot("pr_12_edicion_maestra"); await esc()
            await try_("master", master)

        @step
        async def project_detail():
            await go(f"/projects/{P1}", '[data-testid="project-detail-page"]'); await page.wait_for_timeout(3000)
            await shot("pd_01_detalle")
            await try_("cab", lambda: shot("pd_02_cabecera", tid("project-title").locator("xpath=ancestor::div[contains(@class,'rounded')][1]")))
            async def status():
                await tid("detail-status-btn").click(); await page.wait_for_timeout(1200); await dshot("pd_03_cambiar_estado")
                await page.locator('[data-testid^="status-option-"]').filter(has_text="Configurado").first.click(); await page.wait_for_timeout(600)
                await page.fill('[data-testid="status-change-comment"]', "Equipos configurados; el cliente debe habilitar la red para las pruebas.")
                await dshot("pd_04_estado_seleccionado"); await esc()
            await try_("status", status)
            async def matrix():
                m = tid("implementation-matrix"); await m.scroll_into_view_if_needed(); await page.wait_for_timeout(800)
                await shot("pd_05_matriz", m)
            await try_("matrix", matrix)
            async def batch():
                await tid("batch-update-btn").click(); await page.wait_for_timeout(1500); await dshot("pd_06_actualizacion_masiva"); await esc()
            await try_("batch", batch)
            for t, n in [("open-progress-report-btn", "pd_07_reporte_avance"), ("notifications-btn", "pd_08_notif_cliente"),
                         ("notif-avance-project-btn", "pd_09_notif_avance"), ("notif-bank-client-btn", "pd_10_notif_unica"),
                         ("notif-prod-btn", "pd_11_notif_produccion"), ("adhoc-email-btn", "pd_12_otras_notif"),
                         ("open-implementer-alerts-btn", "pd_13_mis_alertas"), ("open-project-anexos-btn", "pd_14_anexos")]:
                async def f(t=t, n=n):
                    await tid(t).scroll_into_view_if_needed(); await tid(t).click(); await page.wait_for_timeout(2200); await dshot(n); await esc(); await esc()
                await try_(n, f)
            async def bit():
                b = tid("bitacora-form"); await b.scroll_into_view_if_needed()
                await page.fill('[data-testid="bitacora-text"]', "Se coordinó con la tienda CEACA la instalación de 4 cajas para el jueves.")
                await shot("pd_15_bitacora", tid("bitacora-tabs").locator("xpath=ancestor::div[contains(@class,'rounded')][1]"))
            await try_("bit", bit)
            async def ser():
                s = tid("pinpad-serials-section"); await s.scroll_into_view_if_needed(); await shot("pd_16_seriales", s)
            await try_("ser", ser)
            async def vt():
                s = tid("vtid-section"); await s.scroll_into_view_if_needed(); await shot("pd_17_vtid", s)
            await try_("vt", vt)
            await go(f"/projects/{P2}", '[data-testid="project-detail-page"]'); await page.wait_for_timeout(3000)
            await shot("pd_18_detalle_gateway")

        Q_ENV, Q_BOR, Q_APR = "quo_634603d0a2fe", "quo_fef4c4f550a5", "quo_2c94995d49ab"

        @step
        async def quotes():
            await go("/quotes", '[data-testid="quotes-page"]'); await page.wait_for_timeout(2500)
            await shot("q_01_lista")
            await try_("kpi", lambda: shot("q_02_kpis", tid("quotes-kpi-cards")))
            await try_("filt", lambda: shot("q_03_filtros", tid("quote-filters")))
            await try_("step", lambda: shot("q_04_fila", tid(f"quote-row-{Q_APR}")))
            await tid("create-quote-button").click(); await page.wait_for_timeout(800)
            await shot("q_05_nuevo_menu")
            await tid("new-impl-pyme").click(); await page.wait_for_timeout(1500)
            await dshot("q_06_wizard_inicio")
            await tid("select-quote-type").click(); await page.wait_for_timeout(700); await shot("q_07_tipos")
            await page.get_by_role("option", name="VPOS").first.click(); await page.wait_for_timeout(1000)
            await tid("select-pricing-model").click(); await page.wait_for_timeout(700); await shot("q_08_modelo_precios")
            await page.get_by_role("option").first.click(); await page.wait_for_timeout(800)
            await tid("scope-level-RIF").click(); await page.wait_for_timeout(1000)
            await page.fill('[data-testid="scope-rifs-search"]', "TODOHOGAR VISTAMAR"); await page.wait_for_timeout(900)
            await tid("scope-rifs-check-cli_f46d67bcc1cc").click(); await page.wait_for_timeout(2500)
            await shot("q_09_alcance", tid("quote-scope-selector"))
            await tid("sponsor-type-BANCO").click(); await page.wait_for_timeout(1200)
            await dshot("q_10_banco_patrocinante")
            await tid("sponsor-bank-modal-option-bnk_c970e2dfc93d").click(); await page.wait_for_timeout(1200)
            await shot("q_11_parametros", tid("sponsor-type-block").locator("xpath=ancestor::div[contains(@class,'rounded')][2]"))
            await tid("select-integrator").click(); await page.wait_for_timeout(700)
            await page.get_by_role("option").nth(2).click(); await page.wait_for_timeout(1200)
            try: await pick("select-pinpad", 0)
            except Exception: pass
            await shot("q_12_integracion", tid("select-integrator").locator("xpath=ancestor::div[contains(@class,'rounded')][1]"))
            async def bank():
                await tid("select-bank").scroll_into_view_if_needed(); await pick("select-bank", name="Banco Mercantil")
                await tid("multi-product-trigger").click(); await page.wait_for_timeout(1000); await shot("q_13_productos")
                opts = page.locator('[role="option"], [cmdk-item]')
                for i in range(min(2, await opts.count())): await opts.nth(i).click(); await page.wait_for_timeout(300)
                await page.keyboard.press("Escape"); await page.wait_for_timeout(800)
                await shot("q_14_banco_producto", tid("select-bank").locator("xpath=ancestor::div[contains(@class,'rounded')][1]"))
            await try_("bank", bank)
            async def setup():
                s = tid("descuento-setup-input"); await s.scroll_into_view_if_needed(); await page.wait_for_timeout(600)
                await shot("q_15_setup", s.locator("xpath=ancestor::div[contains(@class,'rounded')][2]"))
            await try_("setup", setup)
            async def rec():
                s = tid("descuento-recurrente-input"); await s.scroll_into_view_if_needed(); await page.wait_for_timeout(600)
                await shot("q_16_recurrentes", s.locator("xpath=ancestor::div[contains(@class,'rounded')][2]"))
            await try_("rec", rec)
            async def tot():
                s = tid("grand-total-section"); await s.scroll_into_view_if_needed(); await page.wait_for_timeout(600)
                await shot("q_17_totales", s)
                await tid("submit-quote-button").scroll_into_view_if_needed(); await page.wait_for_timeout(500)
                await dshot("q_18_resumen_guardar")
            await try_("tot", tot)
            await esc(); await esc()
            for qid, n in [(Q_BOR, "q_19_menu_borrador"), (Q_ENV, "q_20_menu_enviada"), (Q_APR, "q_21_menu_aprobada")]:
                async def menu(qid=qid, n=n):
                    await go("/quotes", '[data-testid="quotes-page"]'); await page.wait_for_timeout(2000)
                    await tid(f"quote-actions-{qid}").click(); await page.wait_for_timeout(900); await shot(n)
                await try_(n, menu)
            for qid, label, n in [(Q_BOR, "Enviar al Cliente", "q_22_enviar_cliente"), (Q_ENV, "Aprobación", "q_23_aprobacion"),
                                  (Q_APR, "Enviar a Implementación", "q_24_enviar_impl"), (Q_APR, "Ver PDF", "q_25_pdf")]:
                async def act(qid=qid, label=label, n=n):
                    await go("/quotes", '[data-testid="quotes-page"]'); await page.wait_for_timeout(2000)
                    await tid(f"quote-actions-{qid}").click(); await page.wait_for_timeout(800)
                    await page.get_by_role("menuitem").filter(has_text=label).first.click(); await page.wait_for_timeout(2500)
                    await dshot(n); await esc(); await esc()
                await try_(n, act)

        @step
        async def extra2():
            async def bit():
                f = tid("bitacora-form"); await f.scroll_into_view_if_needed()
                await page.fill('[data-testid="bitacora-text"]', "Se coordinó con la tienda CEACA la instalación de 4 cajas para el jueves.")
                await shot("pd_15_bitacora", f)
                await shot("pd_15b_bitacora_lista", tid("bitacora-list"))
            await go("/quotes", '[data-testid="quotes-page"]'); await page.wait_for_timeout(2000)
            await tid("create-quote-button").click(); await page.wait_for_timeout(800)
            await tid("new-impl-pyme").click(); await page.wait_for_timeout(1500)
            await tid("select-quote-type").click(); await page.wait_for_timeout(600)
            await page.get_by_role("option", name="VPOS").first.click(); await page.wait_for_timeout(900)
            await tid("select-pricing-model").click(); await page.wait_for_timeout(600)
            await page.get_by_role("option").first.click(); await page.wait_for_timeout(700)
            await tid("scope-level-RIF").click(); await page.wait_for_timeout(900)
            await page.fill('[data-testid="scope-rifs-search"]', "TODOHOGAR VISTAMAR"); await page.wait_for_timeout(900)
            await tid("scope-rifs-check-cli_f46d67bcc1cc").click(); await page.wait_for_timeout(2500)
            await tid("sponsor-type-BANCO").click(); await page.wait_for_timeout(1200)
            await tid("sponsor-bank-modal-option-bnk_c970e2dfc93d").click(); await page.wait_for_timeout(1200)
            await tid("select-integrator").click(); await page.wait_for_timeout(700)
            await page.get_by_role("option").nth(2).click(); await page.wait_for_timeout(1200)
            async def bank():
                await tid("select-bank").scroll_into_view_if_needed(); await pick("select-bank", name="Banco Mercantil")
                await tid("multi-product-trigger").click(); await page.wait_for_timeout(1000)
                await tid("multi-product-select-all").click(); await page.wait_for_timeout(500)
                await tid("multi-product-add-btn").click(); await page.wait_for_timeout(2000)
                await tid("select-bank").evaluate("e => e.scrollIntoView({block:'start'})"); await page.wait_for_timeout(700)
                await shot("q_14_banco_producto")
            await try_("bank", bank)
            for t, n in [("descuento-setup-input", "q_15_setup"), ("descuento-recurrente-input", "q_16_recurrentes"),
                         ("grand-total-section", "q_17_totales"), ("submit-quote-button", "q_18_resumen_guardar")]:
                async def f(t=t, n=n):
                    await tid(t).evaluate("e => e.scrollIntoView({block:'end'})"); await page.wait_for_timeout(800)
                    await shot(n)
                await try_(n, f)

        @step
        async def equip():
            await go("/quotes", '[data-testid="quotes-page"]'); await page.wait_for_timeout(2000)
            await tid("create-equipment-quote-button").click(); await page.wait_for_timeout(800)
            await shot("e_01_menu")
            await tid("new-equipment-pyme").click(); await page.wait_for_timeout(1500)
            await tid("equipment-select-client").click(); await page.wait_for_timeout(800)
            await page.locator('[data-testid="equipment-client-search-input"]').press_sequentially("TODOHOGAR VISTAMAR", delay=40); await page.wait_for_timeout(2500)
            await shot("e_01b_buscar_cliente")
            await page.get_by_role("option").filter(has_text="TODOHOGAR VISTAMAR").first.click(); await page.wait_for_timeout(1000)
            await dshot("e_02_paso1")
            await tid("equipment-step1-next").click(); await page.wait_for_timeout(1200)
            await dshot("e_03_paso2")
            await tid("equipment-category-verifone").click(); await page.wait_for_timeout(1000)
            await tid("equipment-step2-next").click(); await page.wait_for_timeout(2500)
            await dshot("e_04_paso3")
            adds = page.locator('[data-testid^="equipment-add-"]')
            for i in range(min(2, await adds.count())):
                await adds.nth(i).click(); await page.wait_for_timeout(600)
            try: await page.fill('[data-testid="equipment-quantity-0"]', "3"); await page.wait_for_timeout(600)
            except Exception: pass
            await dshot("e_05_items")
            async def tot():
                await tid("equipment-total").evaluate("e => e.scrollIntoView({block:'center'})"); await page.wait_for_timeout(600)
                await dshot("e_06_totales")
                await tid("equipment-confirm-btn").click(); await page.wait_for_timeout(1200)
                await dshot("e_07_confirmar"); await tid("equipment-confirm-cancel").click(); await page.wait_for_timeout(600)
            await try_("tot", tot)
            await esc(); await esc()
            async def menu():
                await go("/quotes", '[data-testid="quotes-page"]'); await page.wait_for_timeout(2000)
                await tid("quote-actions-quo_0a9815e2a565").click(); await page.wait_for_timeout(900); await shot("e_08_menu_equipos")
                await tid("preassign-btn-quo_0a9815e2a565").click(); await page.wait_for_timeout(2000); await dshot("e_09_preasignar"); await esc()
            await try_("menu", menu)
            async def deliver():
                await go("/quotes", '[data-testid="quotes-page"]'); await page.wait_for_timeout(2000)
                await tid("quote-actions-quo_0a9815e2a565").click(); await page.wait_for_timeout(800)
                await page.get_by_role("menuitem").filter(has_text="Entrega").first.click(); await page.wait_for_timeout(2000); await dshot("e_10_entrega"); await esc()
            await try_("deliver", deliver)

        @step
        async def repair():
            await go("/quotes", '[data-testid="quotes-page"]'); await page.wait_for_timeout(2000)
            await tid("create-repair-quote-button").click(); await page.wait_for_timeout(1500)
            await tid("equipment-select-client").click(); await page.wait_for_timeout(800)
            await page.locator('[data-testid="equipment-client-search-input"]').press_sequentially("J410064315", delay=40); await page.wait_for_timeout(2500)
            await shot("r_00_buscar_cliente")
            await page.get_by_role("option").filter(has_text="J410064315").first.click(); await page.wait_for_timeout(1000)
            await dshot("r_01_paso1")
            await tid("equipment-step1-next").click(); await page.wait_for_timeout(1500)
            if await tid("equipment-category-reparacion").count():
                await tid("equipment-category-reparacion").click(); await page.wait_for_timeout(2000)
            await dshot("r_02_equipos_recibidos")
            await page.get_by_text("Equipos en Taller", exact=True).first.click(); await page.wait_for_timeout(2000)
            eqs = page.locator('[data-testid^="taller-equipo-"]')
            for i in range(min(3, await eqs.count())):
                await eqs.nth(i).click(); await page.wait_for_timeout(300)
            try: await page.fill('textarea[placeholder^="Describa el problema"]', "Equipos no encienden; revisar fuente y pantalla.")
            except Exception: pass
            await dshot("r_03_seleccion")
            await tid("equipment-step2-next").click(); await page.wait_for_timeout(2500)
            await dshot("r_03b_paso3")
            adds = page.locator('[data-testid^="equipment-add-"]')
            if await adds.count(): await adds.first.click(); await page.wait_for_timeout(800)
            await dshot("r_03c_items")
            async def low():
                await tid("equipment-total").evaluate("e => e.scrollIntoView({block:'center'})"); await page.wait_for_timeout(600); await dshot("r_04_totales")
            await try_("low", low)
            await esc(); await esc()
            await go("/taller-recepcion", '[data-testid="taller-recepcion-page"]'); await page.wait_for_timeout(1500)
            await shot("r_05_recepcion_vacia")
            await page.fill('[data-testid="recepcion-client-search"]', "DELIPLAZA"); await page.wait_for_timeout(2000)
            await page.locator('[data-testid^="recepcion-client-option-"]').first.click(); await page.wait_for_timeout(1500)
            async def row():
                await pick("recepcion-model-select-0", 0)
                await page.fill('[data-testid="recepcion-serial-input-0"]', "SN-DEMO-0001"); await page.keyboard.press("Enter"); await page.wait_for_timeout(400)
                await page.fill('[data-testid="recepcion-serial-input-0"]', "SN-DEMO-0002"); await page.keyboard.press("Enter"); await page.wait_for_timeout(400)
            await try_("row", row)
            try: await page.fill('[data-testid="recepcion-detalles-input"]', "Equipos llegaron con caja dañada; prioridad alta.")
            except Exception: pass
            await shot("r_06_recepcion_llena")
            async def rev():
                await tid("recepcion-review-btn").click(); await page.wait_for_timeout(1500)
                await shot("r_07_recepcion_resumen", tid("recepcion-summary-dialog")); await esc()
            await try_("rev", rev)
            await go("/taller-equipos", '[data-testid="stat-total"]'); await page.wait_for_timeout(2500)
            await shot("r_08_consulta_taller")
            async def ed():
                await page.locator('[data-testid^="edit-status-taller-"]').first.click(); await page.wait_for_timeout(1200)
                await shot("r_09_cambiar_estatus", tid("status-edit-modal")); await esc()
            await try_("ed", ed)
            async def hist():
                await page.locator('[data-testid^="serial-link-"]').first.click(); await page.wait_for_timeout(1500)
                await shot("r_10_historial", tid("historial-modal")); await esc()
            await try_("hist", hist)
            await go("/taller-auditoria", '[data-testid="taller-audit-page"]'); await page.wait_for_timeout(1500)
            try: await tid("audit-run-btn").click(); await page.wait_for_timeout(4000)
            except Exception: pass
            await shot("r_11_auditoria")
            await go("/quotes", '[data-testid="quotes-page"]'); await page.wait_for_timeout(2500)
            await tid("screen-help-btn").click(); await page.wait_for_timeout(800)
            await shot("h_01_ayuda")

        for s in steps:
            if ONLY and s.__name__ not in ONLY:
                continue
            try:
                await s()
            except Exception as e:
                print("FAIL", s.__name__, str(e)[:300], flush=True)
        await b.close()

asyncio.run(main())
