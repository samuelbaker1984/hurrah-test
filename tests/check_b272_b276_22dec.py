"""B272–B276 (Testers Community's report, 22 Dec; Samuel 16:02 "build"): the account menu has Rate hurrah. and Tell a friend
about hurrah. (the tagged store link, nothing personal); Log out asks first; Back on the first screen asks before exiting and
on another tab page goes Home; the stores' review card is asked for once, after the invite is shared or settle up finishes,
never on opening (window.hurrahReview, set by the app)."""
import os, sys, re
from urllib.parse import unquote
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'b108', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.add_init_script("window.__rv = 0; window.hurrahReview = () => { window.__rv++; };")
    E("(() => { window.__rv = 0; window.hurrahReview = () => { window.__rv++; }; })()")
    build(page, "Stag do for Tom in Barcelona, 8 of us, June, 2 nights, £500 each. Go-karting and a boat party.")
    page.wait_for_timeout(1800)
    ok(E("window.__rv") == 0, "no review card when the plan opens")
    E("__t.sheet('acct')"); page.wait_for_timeout(300)
    page.click('.sheet [data-arg="help"]'); page.wait_for_timeout(200)
    t = page.inner_text('.sheet')
    ok('Rate hurrah.' in t and 'Tell a friend about hurrah.' in t and 'Log out' in t, "account menu: Rate hurrah., Tell a friend about hurrah., Log out")
    msg = E("__t.tellMsg()"); link = re.findall(r'https://\S+', msg)
    ok(link and link[0].startswith('https://hurrahapp.com/?utm_source=hurrah-app') and 'utm_campaign=tell-a-friend' in unquote(link[0]) and not re.search(r'trip|code|@|Tom', unquote(link[0])), f"the tagged store link, nothing personal ({link})")
    page.locator('.sheet [data-sheet="logoutQ"]').click(); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('Log out?' in t and page.locator('.sheet [data-act="signOut"]').count() == 1 and page.locator('.sheet [data-close]').count() >= 1, "Log out? with Log out and Cancel")
    E("__t.st.sheet = null; __t.render()")
    E("__t.st.shared = false; __t.st.rateAsked = null; __t.render()"); E("__t.st.shared = true; __t.render()"); page.wait_for_timeout(1800)
    ok(E("window.__rv") == 1, f"the review card is asked for once the invite is shared ({E('window.__rv')})")
    E("__t.render()"); page.wait_for_timeout(1800)
    ok(E("window.__rv") == 1, "only once")
    # B276
    E("__t.st.sheet = null; __t.st.screen = __t.homeScreen(); __t.render()")
    E("window.hurrahBackTop()"); page.wait_for_timeout(300)
    ok('Are you sure you want to exit?' in (page.inner_text('.sheet') if page.locator('.sheet').count() else ''), "Back on Home asks before exiting")
    E("window.hurrahBackTop()"); page.wait_for_timeout(300)
    ok(page.locator('.sheet').count() == 0, "Back again closes the question (Stay)")
    E("__t.tabTo('group')"); page.wait_for_timeout(300)
    E("window.hurrahBackTop()"); page.wait_for_timeout(300)
    ok(E("__t.st.screen") == E("__t.homeScreen()") and page.locator('.sheet').count() == 0, "Back on another tab page goes Home")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
