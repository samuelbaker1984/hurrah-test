"""10 Dec (Samuel, 19:06 and 19:08): the booking details form asks whether to keep it a surprise; moving something already
booked (above all, paid) to another day warns first and asks to confirm. Run from the repo root with the server on 8765."""
import sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('plan'); __t.st.open = Object.fromEntries(__t.DAYS().map((d, i) => [i, true])); __t.render()"); page.wait_for_timeout(300)
    tap(page, '#view [data-sheet="pedit"][data-arg="quad"]', wait=400)
    tap(page, '.sheet [data-act="bkMark"]', wait=300)
    t = page.inner_text('.sheet')
    hon = page.evaluate("__t.st.d.name")
    ok(f"keep it a surprise from {hon}?".lower() in t.lower(), "the booking form asks whether to keep it a surprise")
    ok(t.lower().index("surprise from") < t.lower().index("booking reference"), "near the top, before the booking details")
    page.fill('#bkRef', 'QUAD123')
    tap(page, '.sheet [data-act="bkSurpTog"][data-arg$="|1"]', wait=200)
    ok(page.input_value('#bkRef') == 'QUAD123', "choosing keeps what's typed")
    page.fill('#bkSurpNote', 'Wear trainers')
    tap(page, '.sheet [data-act="bkSave"]', wait=400)
    sp = page.evaluate("(__t.st.surp || {}).quad")
    ok(sp and sp.get('note') == 'Wear trainers', f"saving makes it a surprise with the note ({sp})")
    ok(page.evaluate("__t.st.bkInfo.quad.ref") == 'QUAD123', "and saves the booking")
    # move a booked and paid thing: warn, then confirm
    page.evaluate("__t.st.sheet = null; __t.render()")
    tap(page, '#view [data-sheet="pedit"][data-arg="quad"]', wait=400)
    tap(page, '.sheet [data-act="peView"][data-arg="move"]', wait=300)
    t = page.inner_text('.sheet')
    ok("Already booked and paid" in t and "only changes your plan" in t and "lose what you paid" in t, "moving it warns that it's booked and paid")
    d0 = page.evaluate("__t.dayItems(1).some(([k]) => k === 'quad') ? 1 : __t.DAYS().findIndex((d, i) => __t.dayItems(i).some(([k]) => k === 'quad'))")
    page.locator('.sheet [data-act="moveDay"]').first.click(); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok("in your plan?" in t and page.locator('.sheet [data-act="mvNo"]').count() == 1, "picking a day asks to confirm")
    ok(page.evaluate("__t.DAYS().findIndex((d, i) => __t.dayItems(i).some(([k]) => k === 'quad'))") == d0, "nothing moves before confirming")
    tap(page, '.sheet [data-act="mvNo"]', wait=200)
    ok("Pick a day" in page.inner_text('.sheet'), "No keeps it where it was")
    page.locator('.sheet [data-act="moveDay"]').first.click(); page.wait_for_timeout(200)
    tap(page, '.sheet [data-act="moveDay"][data-arg$="|ok"]', wait=400)
    ok(page.evaluate("__t.DAYS().findIndex((d, i) => __t.dayItems(i).some(([k]) => k === 'quad'))") != d0, "Yes moves it in the plan")
    # something not booked moves straight away, with no warning
    page.evaluate("__t.st.sheet = null; __t.render()")
    k2 = page.evaluate("(() => { for (let i = 0; i < __t.DAYS().length; i++) for (const [k, it] of __t.dayItems(i)) if (k !== 'stay' && k !== 'quad' && it.i !== 'bed' && !(__t.st.bkInfo||{})[k] && document.querySelector(`#view [data-sheet=\"pedit\"][data-arg=\"${k}\"]`)) return k; return null; })()")
    if k2:
        tap(page, f'#view [data-sheet="pedit"][data-arg="{k2}"]', wait=300)
        if page.locator('.sheet [data-act="peView"][data-arg="move"]').count():
            tap(page, '.sheet [data-act="peView"][data-arg="move"]', wait=200)
            ok("Already booked" not in page.inner_text('.sheet'), f"no warning for something not booked ({k2})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
