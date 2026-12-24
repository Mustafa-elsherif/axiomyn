from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import os

base=os.getenv("AXIOMYN_TEST_URL","http://127.0.0.1:8000")
out=Path("artifacts/browser");out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for name,viewport in [("desktop",{"width":1440,"height":1000}),("mobile",{"width":390,"height":844})]:
        page=browser.new_page(viewport=viewport)
        errors=[];page.on("pageerror",lambda err:errors.append(str(err)))
        page.goto(base,wait_until="domcontentloaded")
        expect(page.locator("#proof")).to_have_text("128",timeout=30000)
        expect(page.locator("#fusionproof")).to_have_text("16")
        expect(page.locator("#testrows")).to_have_text("489")
        page.locator("#critical").click()
        page.locator("#sensor button[type=submit]").click()
        expect(page.locator("#verdict")).to_have_text("STOP")
        expect(page.locator("#chart svg")).to_be_visible()
        page.locator("#example").click()
        page.locator("#compare").click()
        expect(page.locator("#heatmap")).to_be_visible(timeout=30000)
        expect(page.locator("#visionResult")).to_have_text("DIFFERENCE FLAGGED")
        page.locator("#fuse").click()
        expect(page.locator("#fusionstatus")).to_have_text("STOP")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),"Horizontal overflow"
        assert not errors,errors
        page.screenshot(path=str(out/(name+".png")),full_page=True)
        page.close()
        print(name+": browser flows passed")
    browser.close()
