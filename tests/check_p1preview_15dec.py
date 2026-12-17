"""The P1 Travel preview (Samuel, 15 Dec 07:49) was only on the hidden link ?preview=p1. B27.3 (17 Dec) replaced it with
the live P1 links, so the hidden link now shows the normal app, with no preview card or Preview label."""
import sys
from common import new_page, sync_playwright, BASE
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    for s in ['f1', 'football', 'dates']:
        page.goto(BASE + '?preview=p1&screen=' + s); page.wait_for_timeout(1200)
        ok(page.locator('.p1card, [data-p1preview]').count() == 0 and 'Preview' not in page.inner_text('body'), f"{s}: the old preview is gone")
    src = open(__file__.rsplit('/tests/', 1)[0] + '/index.html', encoding='utf-8').read()
    ok('P1PREVIEW' not in src and 'preview=p1' not in src and 'data-p1preview' not in src, "no preview code left in the prototype")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("ALL PASSED" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
