"""7 Dec evening: on "Here's what we heard", every answer we still need looks the same: an orange
question with orange words to tap, no boxes (Samuel, 19:17: keep it short) (Samuel: "the same formatting each time an input is required").
Run from the repo root with the local server on 8765: python3 tests/check_asks_7dec.py [--shots]"""
import sys

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", "Stag do for Ollie in Albufeira. Must do a boat party.")
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=900)
    if page.locator('[data-act="whereOk"]').count():
        tap(page, '[data-act="whereOk"]')
    if SHOTS:
        page.screenshot(path="/tmp/a7_before.png", full_page=True)
    h = page.evaluate("document.querySelector('#view .card').getBoundingClientRect().height")
    print("  table height:", h)
    ok(h < 900, f"the table stays short ({h:.0f}px; CSS pixels now the phone view is full width, was under 640 at the old 0.61 scale)")
    card = page.locator("#view .card").first
    t = card.inner_text()
    qs = [q.inner_text() for q in page.locator("#view .askq").all()]
    print("  questions:", qs)
    for need in ["How many people", "When is it?", "How many nights?", "What’s the budget?", "Where are you flying from?"]:
        ok(any(need in q for q in qs), f"asks: {need}")
    ok("Where are you flying from? (optional)" in card.inner_text(), "flying from is marked optional")
    ok("Who pays" not in t and "The group covers Ollie’s share" in t, "Ollie's share: the group covers it, one line to change (v62 test)")
    plus_links = card.locator("button.link:not([data-act='honPay'])").count()
    ok(plus_links == 0, f"no purple '+ Add' links left in the table ({plus_links})")
    boxes = card.locator("button.chip").count()
    ok(boxes == 0, f"no boxed chips in the table ({boxes})")
    ok(card.locator("button.alink").count() >= 12, "answers are orange words to tap")
    tap(page, '.alink[data-act="setN"][data-arg="10"]')
    ok(page.evaluate("__t.st.d.n") == 10, "tapping 10 sets the group size")
    tap(page, '.alink[data-act="setLen"][data-arg="3"]')
    ok("How many nights?" not in page.inner_text("#view"), "tapping 3 nights answers it")
    tap(page, '.alink[data-act="fromPick"][data-arg="London"]')
    ok(page.evaluate("__t.st.d.from") == "London" and "flying from?" not in page.inner_text("#view"), "tapping London answers flying from")
    tap(page, '.alink[data-act="budNone"]')
    ok("What’s the budget?" not in page.inner_text("#view"), "No budget yet answers the budget")
    tap(page, '.alink[data-sheet="whenEdit"]', wait=300)
    ok(page.locator('[data-act="whenMonth"]').count() >= 6, "Pick a month or date opens the month picker")
    tap(page, '[data-act="whenMonth"]', nth=5)
    tap(page, '[data-act="whenDone"]')
    if SHOTS:
        page.screenshot(path="/tmp/a7_after.png", full_page=True)
    ok(not page.locator("#view .card .askq").count(), "nothing left to answer in the table")
    must = page.locator("#view .askq").all_inner_texts()
    print("  left:", must)
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
