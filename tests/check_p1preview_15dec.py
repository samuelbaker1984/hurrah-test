"""Samuel, 15 Dec 07:49: a P1 Travel preview for the screenshots P1 asked for, only on the hidden link ?preview=p1.
Each demo screen shows its card with the commission line under the button; the normal link shows none of it."""
import sys
from common import new_page, sync_playwright, BASE
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    for s, name, url in [('f1', 'Spanish GP 2027 - Fri/Sat/Sun', 'https://www.p1travel.com/en/motorsports/formula-1/spanish-gp-2027-fri-sat-sun'),
                         ('football', 'Arsenal vs Newcastle United', 'https://www.p1travel.com/en-GB/football/premier-league/arsenal-vs-newcastle-united'),
                         ('dates', 'Spanish GP 2027 - Fri/Sat/Sun', 'https://www.p1travel.com/en/motorsports/formula-1/spanish-gp-2027-fri-sat-sun')]:
        page.goto(BASE + '?preview=p1&screen=' + s); page.wait_for_timeout(1500)
        c = page.locator('.p1card')
        ok(c.count() == 1, f"{s}: one P1 Travel card")
        t = c.first.inner_text() if c.count() else ''
        ok(name in t and 'Preview' in t.title() and 'Book with P1 Travel' in t, f"{s}: name, Preview label and button")
        a = page.locator('.p1card a')
        ok(a.count() == 1 and a.first.get_attribute('href') == url, f"{s}: links to the product page with no extra parameters")
        nxt = page.evaluate("(() => { const a = document.querySelector('.p1card a'); const n = a && a.nextElementSibling; return n ? n.textContent : ''; })()")
        ok(nxt == 'We may earn a commission. Your price is the same.', f"{s}: commission line directly under the button")
        if s == 'dates':
            ok('Official tickets and packages: P1 Travel' in page.inner_text('#view') and 'Spanish Grand Prix weekend' in page.inner_text('#view'), "dates: the line sits with the Grand Prix weekend notice")
    stored = page.evaluate("Object.keys(localStorage).filter(k => /^hurrah/.test(k)).length")
    page.goto(BASE); page.wait_for_timeout(800)
    ok(page.locator('.p1card, [data-p1preview]').count() == 0 and 'P1 Travel' not in page.inner_text('body'), "the normal link shows nothing of it")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
