import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
pages = sys.argv[1].split(","); widths = [int(w) for w in sys.argv[2].split(",")]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for name in pages:
        for w in widths:
            pg = b.new_page(viewport={"width": w, "height": 900})
            pg.goto(f"file://{ROOT}/{name}.html"); pg.wait_for_timeout(1500)
            pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager');document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'))"); pg.wait_for_timeout(800)
            pg.screenshot(path=f"/tmp/v_{name.replace('/','_')}_{w}.png", full_page=True)
            print(name, w, pg.evaluate("document.documentElement.scrollWidth"), pg.evaluate("document.documentElement.scrollHeight"))
    b.close()
