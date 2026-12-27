"""B102–B104 (Samuel, Wed 16 Dec 06:27–06:39):
B102 the budget sheet has five amounts to tap (per person £200, £300, £400, £500, £750; in total those times the group,
     or £2,000–£7,500 when the group size isn't known); tapping fills the box, Done saves it, typing still works;
B103 the reading screen shows only the step line, on its own: no heading, no explanation, no card;
B104 the AI's place suggestion reads plainly: "Suggested: Ibiza Town. …" with "Use Ibiza Town", not "We've picked … great …"."""
import sys
from common import new_page, sync_playwright, tap, P1CHIPS

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.set_viewport_size({'width': 360, 'height': 800})
    E = page.evaluate
    tap(page, '[data-go="brief"]'); page.fill("#notes", "Hen do in Porto, in August, 2 nights. Bottomless brunch and a port cellar tour."); page.wait_for_timeout(400)
    tap(page, '#view .p1r:has-text("Budget")', wait=400)
    labels = E("[...document.querySelectorAll('[data-act=\"budPick\"]')].map(b => b.innerText.trim())")
    ok(labels == ['£200', '£300', '£400', '£500', '£750'], f"five amounts per person ({labels})")
    hs = E("[...document.querySelectorAll('[data-act=\"budPick\"]')].map(b => Math.round(b.getBoundingClientRect().height))")
    ok(min(hs) >= 44, f"each is at least 44 px tall ({hs})")
    tap(page, '[data-act="budPick"][data-arg="400"]', wait=200)
    ok(E("document.getElementById('budv').value") == '400', "tapping £400 fills the box")
    ok(E("document.querySelector('[data-act=\"budPick\"].on').dataset.arg") == '400', "and shows it picked")
    tap(page, '[data-act="budSave"]', wait=400)
    ok(E("__t.st.d.hi") == 400 and not E("__t.st.d.total"), f"Done saves £400 each ({E('__t.st.d.hi')})")
    tap(page, '#view .p1r:has-text("Budget")', wait=400)
    page.fill('#budv', '650')
    ok(E("document.querySelectorAll('[data-act=\"budPick\"].on').length") == 0, "typing another amount unpicks the buttons")
    tap(page, '[data-act="budTot"][data-arg="total"]', wait=300)
    labels = E("[...document.querySelectorAll('[data-act=\"budPick\"]')].map(b => b.innerText.trim())")
    n = E("__t.st.d.n || 0")
    want = [f"£{round(v * n / 100) * 100:,}" for v in (200, 300, 400, 500, 750)] if n > 1 else ['£2,000', '£3,000', '£4,000', '£5,000', '£7,500']
    ok(labels == want, f"In total: the same amounts for the group ({labels}, group {n})")
    E("__t.st.sheet = null; __t.render()"); page.fill("#notes", "Hen do in Porto, in August, 2 nights, 12 of us. Bottomless brunch and a port cellar tour."); page.wait_for_timeout(400)
    tap(page, '#view .p1r:has-text("Budget")', wait=400)
    tap(page, '[data-act="budTot"][data-arg="total"]', wait=300)
    labels = E("[...document.querySelectorAll('[data-act=\"budPick\"]')].map(b => b.innerText.trim())")
    ok(labels == ['£2,400', '£3,600', '£4,800', '£6,000', '£9,000'], f"In total for 12 people ({labels})")
    E("__t.st.sheet = null; __t.render()")
    # B103
    E("__t.st.readT0 = Date.now(); __t.st.screen = 'reading'; __t.render()")
    v = page.inner_text('#view')
    # B187 (17 Dec) replaced B103's single line with design B: the step as the heading, the brief in a card
    ok('Working out what you want' not in v and page.locator('#view h1#readStep').count() == 1, "reading screen: the step is the heading, no old explanation (B187)")
    ok('Reading your brief' in v, f"the first step shows ({v.strip()[:40]!r})")
    # B104
    E("""__t.st.screen = 'playback'; Object.assign(__t.st.d, {where: 'Ibiza Town', country: 'Spain', whereOk: false, aiWhere: {note: 'Ibiza is an island with several bases.', level: 'region',
        sug: [{place: 'Ibiza Town', why: 'Old town, restaurants and cocktail bars', getting_there: 'Ibiza airport, 15 minutes by taxi'}, {place: 'San Antonio', why: 'Sunset bars and clubs', getting_there: 'Ibiza airport, 25 minutes'}]}}); __t.render()""")
    v = page.inner_text('#view')
    ok('Suggested: Ibiza Town.' in v and 'Use Ibiza Town' in v, "the AI's pick reads 'Suggested: Ibiza Town.' with 'Use Ibiza Town'")
    ok('We’ve picked' not in v and 'Yes, go with' not in v, "no 'We've picked' or 'Yes, go with'")
    ok(not errs, f"no page errors {errs}")
print("PASS" if not fails else f"FAIL {len(fails)}")
sys.exit(1 if fails else 0)
