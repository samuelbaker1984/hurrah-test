"""B82–B84 (Samuel's Magaluf hen, 15 Dec 21:26; "Build now"): the destination they wrote is never changed (Magaluf stays Magaluf);
a destination typed on page 2 sticks, as typed; page 1 has a Flying from chip for trips abroad, so page 2 asks only what page 1 didn't settle."""
import sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

BR = "Hen do in Magaluf, in August, 3 nights. We want a proper party weekend: a cocktail bar crawl and fancy dress night, plus a good dinner and a night out."
with sync_playwright() as p:
    b, page, errs = new_page(p, 360, 800)
    E = page.evaluate
    ok(E(f"__t.parse({BR!r}).where") == 'Magaluf', "B82: 'Magaluf' stays Magaluf")
    ok(E("__t.parse('Stag in Palma in May, 10 of us').where") == 'Palma', "B82: 'Palma' stays Palma")
    tap(page, '[data-go="brief"]'); page.fill('#notes', BR); page.wait_for_timeout(500)
    cs = E("[...document.querySelectorAll('#view .chip')].map(c => c.innerText.replace(/\\s+/g, ' ').trim())")
    ok('Where: Magaluf' in cs, f"B82: page 1 says Where: Magaluf ({[c for c in cs if 'Where' in c]})")
    ok('Flying from? Add it' in cs, f"B84: page 1 asks where they fly from, for a trip abroad ({[c for c in cs if 'lying' in c]})")
    tap(page, '#view .chip:has-text("Flying from")', wait=400)
    tap(page, '.sheet [data-act="fromPick"][data-arg="Manchester"]', wait=400)
    tap(page, '#view .chip:has-text("Budget")', wait=400)
    page.fill('#budv', '500'); tap(page, '[data-act="budSave"]', wait=400)
    cs = E("[...document.querySelectorAll('#view .chip')].map(c => c.innerText.replace(/\\s+/g, ' ').trim())")
    ok('Flying from: Manchester' in cs and any(c.startswith('Budget: £500 each, with flights') for c in cs), f"page 1 now has Flying from: Manchester and the budget with flights ({cs[:7]})")
    tap(page, '#buildBtn', wait=1500)
    if page.locator('[data-act="honPick"]').count(): tap(page, '[data-act="honPick"][data-arg="0"]')
    v = page.inner_text('#view')
    ok('Where are you flying from' not in v and 'include flights?' not in v, "B84: page 2 doesn't ask again about flights or where they fly from")
    ok('Magaluf' in v and 'Majorca' not in v, "B82: page 2 shows Magaluf")
    for typed in ['Benidorm', 'Sant Antoni de Portmany', 'Magaluf']:
        tap(page, '#view [data-sheet="editchip"][data-arg="where|0"]', wait=400)
        page.fill('.sheet #chipv', typed); tap(page, '.sheet [data-act="chipSave"]', wait=500)
        ok(E("__t.st.d.where") == typed and typed in page.inner_text('#view'), f"B83: '{typed}' typed on page 2 sticks, as typed ({E('__t.st.d.where')})")
    ok(not errs, f"no console errors ({errs[:2]})")
    b.close()
print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
