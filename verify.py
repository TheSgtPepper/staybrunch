import sys, json
from playwright.sync_api import sync_playwright
base = sys.argv[1] if len(sys.argv)>1 else "http://localhost:8731/staybrunch/"
tag = sys.argv[2] if len(sys.argv)>2 else "local"
out = "/workspace/sites_migration/staybrunch/verify/"
res = {}
with sync_playwright() as p:
    br = p.chromium.launch()
    for name, vp, mob in [("desktop", (1440, 900), False), ("mobile", (390, 844), True)]:
        ctx = br.new_context(viewport={"width": vp[0], "height": vp[1]}, device_scale_factor=1 if not mob else 2, is_mobile=mob, has_touch=mob)
        pg = ctx.new_page(); errs = []; bad = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        pg.goto(base, wait_until="networkidle")
        pg.screenshot(path=f"{out}{tag}_{name}_fold.png")
        # scroll to trigger lazy images
        h = pg.evaluate("document.body.scrollHeight")
        for y in range(0, h, 600):
            pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(120)
        pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(800)
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
        broken = pg.evaluate("[...document.images].filter(i=>!i.closest('#lb')).filter(i=>!(i.complete&&i.naturalWidth>0)).map(i=>i.currentSrc||i.src)")
        ov = pg.evaluate("({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth, wide:[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.right>document.documentElement.clientWidth+1 && getComputedStyle(e).position!=='fixed' && !e.closest('.rc-track')}).slice(0,5).map(e=>e.className||e.tagName)})")
        robots = pg.evaluate("document.querySelector('meta[name=robots]')?.content")
        books = pg.evaluate("[...new Set([...document.querySelectorAll('a')].map(a=>a.href).filter(h=>h.includes('eviivo')||h.includes('book.staybrunch')))]")
        nimg = pg.evaluate("document.images.length")
        pg.screenshot(path=f"{out}{tag}_{name}_full.png", full_page=True)
        if mob:
            pg.click(".burger"); pg.wait_for_timeout(400); pg.screenshot(path=f"{out}{tag}_mobile_menu.png"); pg.click(".burger")
        pg.click(".g-item >> nth=0"); pg.wait_for_timeout(700); pg.screenshot(path=f"{out}{tag}_{name}_lightbox.png"); pg.keyboard.press("Escape")
        res[name] = dict(console_errors=errs, http_errors=bad, broken_images=broken, images=nimg, overflow=ov, robots=robots, booking_links=books)
        ctx.close()
    br.close()
print(json.dumps(res, indent=1))
