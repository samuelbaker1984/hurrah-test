"""10 Dec (Samuel): the prototype always opens on the welcome screen, and an FAQ for testers explains how to get around.
Run from the repo root with the local server on 8765."""
import sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    browser, page, errs = new_page(p, 390, 844)
    ok(page.evaluate("__t.st.screen") == 'start', "a first visit opens on the welcome screen")
    ok(page.locator('#view [data-act="tool"][data-arg="faq"]').count() == 1, "the welcome screen has FAQ for testers")
    ok(page.locator('#pbar [data-arg="faq"]').count() == 1, "the testing bar has ❓ FAQ on every screen")
    tap(page, '#view [data-arg="faq"]')
    t = page.inner_text('.tbox')
    ok("FAQ for testers" in t and "See any stage" in t and "Comment on this screen" in t and "coming" in t, "the FAQ covers starting, stages, feedback and future features")
    page.screenshot(path="/tmp/faq.png")
    tap(page, '.tbox [data-close].btn')
    ok(not page.locator('.tbox').count(), "Got it closes the FAQ")
    # a saved stag do: still opens on welcome, with Carry on
    tap(page, '[data-go="brief"]')
    page.fill("#notes", "Tom's stag, 10 of us, Majorca in June, 3 nights, about £400 each.")
    tap(page, "#buildBtn", wait=1500)
    page.evaluate("__t.st.started = true; __t.st.screen = 'home'; __t.render()"); page.wait_for_timeout(300)
    name = page.evaluate("__t.st.d.name")
    page.goto(page.url); page.wait_for_timeout(800)
    ok(page.evaluate("__t.st.screen") == 'start', "a returning tester still opens on the welcome screen")
    ok(f"Carry on with {name}’s stag do" in page.inner_text('#app'), "with Carry on with their own stag do")
    page.screenshot(path="/tmp/welcome_resume.png")
    tap(page, '[data-act="resumeGo"]', wait=500)
    ok(page.evaluate("__t.st.started") and page.evaluate("__t.st.d.name") == name and page.evaluate("__t.st.screen") != 'start', "Carry on brings their stag do back")
    page.goto(page.url); page.wait_for_timeout(800)
    page.evaluate("__t.go('brief')"); page.wait_for_timeout(300)
    page.fill("#notes", "Emma's hen, 8 of us, Lisbon in May, 2 nights, £350 each.")
    tap(page, "#buildBtn", wait=1500)
    page.wait_for_timeout(500)
    dos = page.evaluate("(__t.st.dos || []).map(d => d.d && d.d.name)")
    ok(name in dos, f"starting a new one keeps the old one as another stag or hen do ({dos})")
    ok(not errs, f"no page errors {errs[:2]}")
    browser.close()
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
