"""Samuel's Porto screenshot (9 Dec, 21:51): a venue whose name already says what the activity is shows on its own
("Sould Park Bowling", not "Bowling: Sould Park Bowling"), unless the activity says more than the name (a boat party);
the night out says "Pay on the night" once, on the right, not again in the line underneath."""
from common import new_page, sync_playwright

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


CASES = [
    ('Bowling: Sould Park Bowling', 'Sould Park Bowling'),
    ('Go-karting: Daytona Karting', 'Daytona Karting'),
    ('Escape room: Clue Escape Rooms', 'Clue Escape Rooms'),
    ('Bowling: Bowling', 'Bowling'),
    ('Bowling: Lucky Voice', 'Bowling: Lucky Voice'),
    ('Boat party: Prague Boats', 'Boat party: Prague Boats'),
    ('Cocktail class: The Cocktail Club', 'Cocktail class: The Cocktail Club'),
]

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    for raw, want in CASES:
        got = page.evaluate("n => { __t.st.swaps.quad = {n, s:'Old town', p:12, i:'bolt', sup:n.split(': ').pop()}; __t.render(); return __t.item('quad').n; }", raw)
        ok(got == want, f"{raw} shows as {want} ({got})")
    page.evaluate("delete __t.st.swaps.quad; __t.go('plan'); __t.DAYS().forEach((_, i) => { __t.st.open[i] = true; }); __t.render()"); page.wait_for_timeout(300)
    html = page.evaluate("document.body.innerHTML")
    txt = page.inner_text('body')
    ok('pay on the night' in txt.lower(), "The night out says Pay on the night")
    ok('everyone pays on the night' not in html, "...and doesn't say it again underneath")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
