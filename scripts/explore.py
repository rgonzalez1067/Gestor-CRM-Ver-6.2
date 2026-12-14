"""Exploración rápida: abre una ruta, ejecuta clics y lista testids visibles."""
import asyncio, json, os, sys
import requests
from playwright.async_api import async_playwright

BASE = os.environ["APP_URL"]
r = requests.post(f"{BASE}/api/auth/login", json={"email": "qa.integradores@megasoft.com.ve", "password": "QaIntegr2026*Ok"}).json()
path, clicks, out = sys.argv[1], json.loads(sys.argv[2]), sys.argv[3]


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1600, "height": 900})
        await ctx.add_init_script(f"localStorage.setItem('session_token', {json.dumps(r['session_token'])});"
                                  f"localStorage.setItem('user', {json.dumps(json.dumps(r['user']))});")
        page = await ctx.new_page()
        await page.goto(BASE + path); await page.wait_for_timeout(5000)
        for c in clicks:
            try:
                if c.startswith("fill:"):
                    _, sel, val = c.split(":", 2); await page.fill(sel, val)
                elif c.startswith("text:"):
                    await page.get_by_text(c[5:], exact=True).first.click()
                elif c.startswith("role:"):
                    await page.get_by_role("option", name=c[5:]).first.click()
                elif c.startswith("css:"):
                    await page.locator(c[4:]).first.click()
                else:
                    await page.locator(f'[data-testid="{c}"]').first.click()
                await page.wait_for_timeout(1500)
            except Exception as e:
                print("ERR", c, str(e)[:150])
        ids = await page.evaluate("() => [...document.querySelectorAll('[data-testid]')].filter(e => e.offsetParent !== null).map(e => e.dataset.testid)")
        print(" ".join(dict.fromkeys(ids)))
        await page.screenshot(path=out)
        await b.close()

asyncio.run(main())
