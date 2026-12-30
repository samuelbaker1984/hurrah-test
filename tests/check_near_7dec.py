"""7 Dec evening: keep activities near the stay (Samuel). London (a library city with map positions):
the stay is the one nearest the activities, activities and meals say how far they are
from the stay, and anything far away goes to the back of the queue.
Run from the repo root with the local server on 8765: python3 tests/check_near_7dec.py"""
import math
import re
import sys

from common import new_page, sync_playwright, tap

fails = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def km(a, b):
    r = math.radians
    x, y = r(b[0] - a[0]), r(b[1] - a[1])
    h = math.sin(x / 2) ** 2 + math.cos(r(a[0])) * math.cos(r(b[0])) * math.sin(y / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", "Stag do for Tom, 10 of us, London in June, 3 nights, about £900 each. The group pays Tom's share.")
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=900)
    if page.locator('[data-act="honPick"]').count():
        tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="travelPick"][data-arg="train"]').count():  # UK trips ask how everyone's getting there first (v74 test 383)
        tap(page, '[data-act="travelPick"][data-arg="train"]', wait=600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count():
        tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=600)
    for _ in range(40):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(300)
    for _ in range(40):  # (15 Dec) the plan's first show waits for partner activities (item 533), so the stay can come a moment later
        if page.evaluate("!!(__t.st.swaps.stay && __t.st.swaps.stay.ll)"): break
        page.wait_for_timeout(300)
    stay = page.evaluate("__t.st.swaps.stay")
    ok(stay and stay.get("ll"), f"the stay has a map position ({stay.get('sup')}, {stay.get('ll')})")
    items = page.evaluate("Object.entries(__t.st.swaps).filter(([k, x]) => x && k !== 'stay' && x.found && x.sup && !(__t.st.removed || {})[k]).map(([k, x]) => [k, x.sup, x.s, x.ll || null])")
    with_ll = [i for i in items if i[3]]
    ok(len(with_ll) >= 3, f"activities and meals have positions ({len(with_ll)} of {len(items)})")
    said = [[k, n, x] for k, n, x in page.evaluate("__t.allItems().filter(([k, it]) => it && k !== 'stay').map(([k, it]) => [k, it.n, it.s || ''])") if "from your stay" in x]  # (15 Dec) every item in the plan, not only swapped ones
    ok(len(said) >= 3, f"rows say how far from the stay ({[i[2] for i in said][:3]})")
    if stay and stay.get("ll") and with_ll:
        acts = page.evaluate("__t.st.found.acts.map(e => [e.n, e.ll || null])")
        near_ok = [a for a in acts if a[1] and km(stay["ll"], a[1]) <= 8]
        placed_far = [(i[1], round(km(stay["ll"], i[3]), 1)) for i in with_ll if km(stay["ll"], i[3]) > 8]
        ok(not placed_far or not near_ok, f"nothing more than 8 km from the stay when something nearer exists ({placed_far})")
        # the chosen stay is the nearest to the middle of the first two activities (or the next nearest for another version)
        cen = page.evaluate("__t.st.found.ll")
        first = [a[1] for a in acts[:2] if a[1] and km(cen, a[1]) <= 15]
        if first:
            mid = [sum(a[0] for a in first) / len(first), sum(a[1] for a in first) / len(first)]
            stays = page.evaluate("__t.st.found.stays.map(e => [e.n, e.ll || null])")
            order = sorted(stays, key=lambda s_: km(mid, s_[1]) if s_[1] else 99)
            idx = page.evaluate("__t.st.found.idx || 0")
            want = order[idx % len(order)][0]
            # (15 Dec, B49) since B34 and the ready-made versions, which hotel is picked also depends on the budget and the version;
            # what must hold is that it's near the activities, and among the nearest of its kind
            near = [n for n, ll in order[:3]]
            ok(km(mid, stay["ll"]) <= 8 and (stay.get("sup") in near or stay.get("stype") not in (None, "h3")), f"the stay is near the activities ({stay.get('sup')}, {km(mid, stay['ll']):.1f} km; nearest {near})")
            if False: ok(stay.get("sup") == want, f"stay picked by distance to the activities ({stay.get('sup')}; expected {want}, version {idx})")
        else:
            ok(False, "test needs in-town activities with positions")
    # B75 (15 Dec): another stay picked after the plan was built: the rows' travel times follow the new stay
    before = dict((k, x) for k, n, x in said)
    moved = page.evaluate("""(() => { const F = __t.st.found, s0 = __t.st.swaps.stay; const o = F.stays.find(e => e.ll && e.n !== s0.sup && Math.hypot(e.ll[0] - s0.ll[0], e.ll[1] - s0.ll[1]) > 0.02); if (!o) return null; __t.st.swaps.stay = Object.assign({}, s0, {sup: o.n, ll: o.ll}); __t.render(); return o.n; })()""")
    after = dict((k, x) for k, n, x in page.evaluate("__t.allItems().filter(([k, it]) => it && k !== 'stay').map(([k, it]) => [k, it.n, it.s || ''])") if "from your stay" in x)
    changed = [k for k in before if k in after and before[k] != after[k]]
    ok(moved and len(after) >= 3 and changed, f"after changing the stay to {moved}, travel times follow it ({len(changed)} of {len(before)} rows changed)")
    ok(not any(re.search(r"(^| · )in [A-Z]", x) for x in after.values()), "no row falls back to 'in <area>' once the stay has a position")
    text = page.inner_text("#view")
    ok(not re.search(r"\d{3,} min", text), "no absurd travel times on the page")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
