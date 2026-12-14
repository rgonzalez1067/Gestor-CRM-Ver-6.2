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

        for s in steps:
            if ONLY and s.__name__ not in ONLY:
                continue
            try:
                await s()
            except Exception as e:
                print("FAIL", s.__name__, str(e)[:300], flush=True)
        await b.close()

asyncio.run(main())
