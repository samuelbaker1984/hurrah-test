"""B56 (agreed 11 Dec, item 450; v122 end-to-end test A95): every tap target at least 44 pixels high and wide, at 360 wide.
Page 2 and Settle up first (must pass); every other organiser and friend screen is measured and listed, so the rest can follow."""
import sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

SMALL = """(() => { const out = []; document.querySelectorAll('#view button, #view a, #view [data-act], #view [data-sheet], #view [data-go], #view input, #view select').forEach(e => { const r = e.getBoundingClientRect(); if (!r.width || !r.height) return; const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none') return; if (r.height < 43.5 || r.width < 43.5) out.push(`${(e.innerText || e.getAttribute('aria-label') || e.dataset.act || '').trim().split('\\n')[0].slice(0, 24)} ${Math.round(r.width)}x${Math.round(r.height)}`); }); return out; })()"""

with sync_playwright() as p:
    b, page, errs = new_page(p, 360, 800)
    E = page.evaluate
    tap(page, '[data-go="brief"]')
    page.fill("#notes", "Tom's stag in Majorca, 10 of us, June, 3 nights, about £400 each. Go-karting and a nice dinner.")
    tap(page, "#buildBtn", wait=1500)
    for _ in range(40):
        if page.locator('[data-act="toPlan"]').count(): break
        page.wait_for_timeout(300)
    sm = E(SMALL)
    ok(E("__t.st.screen") == 'playback' and not sm, f"page 2: every tap target at least 44 px ({sm[:6]})")
    E("__t.ACT.timeTo(7)"); page.wait_for_timeout(300); E("__t.go('settle')"); page.wait_for_timeout(400)
    sm = E(SMALL)
    ok(not sm, f"Settle up: every row and button at least 44 px ({sm[:6]})")
    # every other screen: listed, to do next
    rest = {}
    for n in range(0, 9):
        E(f"__t.ACT.timeTo({n})"); page.wait_for_timeout(250)
        for tab in ['home', 'itin', 'group', 'money']:
            try: E(f"__t.tabTo('{tab}')"); page.wait_for_timeout(120)
            except Exception: continue
            c = E(SMALL)
            if c: rest[f"stage {n} {tab}"] = c
    # B74 (v125 test): every organiser and friend screen, and page 1's badges
    for n in range(0, 6):
        try: E(f"__t.ACT.pTimeTo({n})"); page.wait_for_timeout(250)
        except Exception: continue
        for tab in ['home', 'itin', 'money', 'photos']:
            try: E(f"__t.tabTo('{tab}')"); page.wait_for_timeout(120)
            except Exception: continue
            c = E(SMALL)
            if c: rest[f"friend {n} {tab}"] = c
    # B88 (v129 re-check): also the screens the tabs don't reach: itinerary, kitty, and the start screen
    for n in range(0, 9):
        E(f"__t.ACT.timeTo({n})"); page.wait_for_timeout(200)
        for scr in ['itin', 'kitty', 'bookings']:
            try: E(f"__t.go('{scr}')"); page.wait_for_timeout(150)
            except Exception: continue
            c = E(SMALL)
            if c: rest[f"stage {n} {scr}"] = c
    E("__t.st.screen = 'start'; __t.render()"); page.wait_for_timeout(200)
    c = E(SMALL)
    if c: rest["start"] = c
    ok(not rest, f"B74: every organiser and friend screen at 360 wide has every tap target at least 44 px ({dict(list(rest.items())[:4])})")
    E("__t.st.screen = 'brief'; __t.st.notes = 'Stag in Leeds in May'; __t.render()"); page.wait_for_timeout(300)
    sm = E(SMALL)
    ok(not sm, f"B74: page 1's badges at least 44 px ({sm[:4]})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
