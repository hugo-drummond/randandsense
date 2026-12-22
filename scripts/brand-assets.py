"""Rebuilds the free planner PDF, product covers, share image and icons from the live components.
Run the dev server on port 3003 first, then: python3 scripts/brand-assets.py"""
import io, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "public/images"
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3003"
(IMG / "covers").mkdir(exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    g = b.new_page()
    g.goto((ROOT / "scripts/free-planner.html").as_uri(), wait_until="networkidle")
    g.evaluate("document.fonts.ready")
    g.pdf(path=str(ROOT / "public/downloads/free-7-day-planner.pdf"), prefer_css_page_size=True, print_background=True)

    g = b.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=3)
    g.goto(BASE + "/products", wait_until="networkidle")
    for a in g.locator("main a[href^='/products/']").all():
        slug = a.get_attribute("href").split("/")[-1]
        shot = Image.open(io.BytesIO(a.locator("[role=img]").screenshot())).convert("RGB")
        shot.thumbnail((900, 1273))
        shot.quantize(128).save(IMG / f"covers/{slug}.png", optimize=True)

    mark = g.locator("header svg").first
    svg = mark.evaluate("e => e.outerHTML")
    for size, out, bg in [(180, "public/apple-icon.png", "#fff"), (512, "public/images/brand/logo.png", "#fff"), (64, "fav", "transparent")]:
        q = b.new_page(viewport={"width": size, "height": size})
        q.set_content(f"<style>body{{margin:0;height:100vh;display:grid;place-items:center;background:{bg}}}svg{{width:96%;height:auto}}</style>{svg}")
        png = q.screenshot(omit_background=True)
        if out == "fav":
            for ico in ("public/favicon.ico", "src/app/favicon.ico"):
                Image.open(io.BytesIO(png)).save(ROOT / ico, sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
        else:
            (ROOT / out).write_bytes(png)

    g = b.new_page(viewport={"width": 1200, "height": 630})
    g.goto(BASE + "/", wait_until="networkidle")
    g.evaluate("""() => {
      const h = document.querySelector('header').querySelector('a').innerHTML;
      document.body.innerHTML = `<div style="width:1200px;height:630px;background:#ffa62b;position:relative;overflow:hidden;padding:56px 64px">${h}
        <h1 style="font-size:78px;margin-top:56px;width:600px">Make your money last until the 25th</h1>
        <img src="/images/brand/hero.webp" style="position:absolute;right:0;bottom:16px;width:600px"></div>`;
    }""")
    g.wait_for_timeout(800)
    g.screenshot(path=str(IMG / "og-image.png"))
    b.close()
print("done")
