"""Samuel, 10 Dec 12:59: "Send feedback" in the account menu emails hello@hurrahapp.com, with the subject filled in
and a line asking what happened; the address shows under it; its arrow sits on the right like the other rows."""
from urllib.parse import unquote

from common import new_page, sync_playwright

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.set_viewport_size({"width": 360, "height": 800})
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.members = []; __t.st.orgName = 'Brian'; __t.st.signed = true; __t.st.email = 'brian@example.org'; __t.sheet('acct')"); page.wait_for_timeout(300)
    page.click('.sheet [data-arg="help"]'); page.wait_for_timeout(200)  # B340: under Help
    a = page.locator('.sheet a[data-fb]')
    ok(a.count() == 1, "Account menu has one Send feedback row")
    href = a.get_attribute('href') or ''
    ok(href.startswith('mailto:hello@hurrahapp.com?'), f"It emails hello@hurrahapp.com ({href[:40]})")
    ok('subject=hurrah.%20feedback' in href, "Subject: hurrah. feedback")
    ok('What happened, and on which screen?' in unquote(href), "The email asks what happened, and on which screen")
    txt = a.inner_text()
    ok('Send feedback' in txt and 'hello@hurrahapp.com' in txt, "The row shows the address, for phones without an email app")
    gap = page.evaluate("""(() => { const e = document.querySelector('.sheet a[data-fb]'); const s = [...e.querySelectorAll('svg')].pop(); return Math.round(e.getBoundingClientRect().right - s.getBoundingClientRect().right); })()""")
    ok(gap <= 8, f"Its arrow sits on the right ({gap})")
    sheet = page.inner_text('.sheet')
    ok(0 < sheet.find('How hurrah. works') < sheet.find('Send feedback') < sheet.find('Rate hurrah.'), "Under How hurrah. works (B340: in Help)")
    ok(not errs, f"No page errors ({errs[:2]})")
    b.close()

print("ALL PASS" if not fails else f"{len(fails)} FAILED")
