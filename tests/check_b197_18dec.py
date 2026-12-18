"""B197 (testing chat, 18 Dec; Samuel: build now, for Friday's 18:07 build): a new What's new card. Organisers: the weekend map,
dates already agreed, P1 Travel's packages, Spabreaks.com spa days. Friends: the weekend map. Plain words, no emoji. Shown only
to someone who used an earlier version (B67), including someone who closed the last card (v126)."""
import sys, re
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

URL = "http://127.0.0.1:8765/index.html"
EMOJI = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705]')
with sync_playwright() as p:
    b, page, errs = new_page(p, 360, 800)
    E = page.evaluate
    nw = E("[__t.NEWS.id, __t.NEWS.items, __t.NEWS.friend, __t.NEWS.title]")
    ok(nw[0] == 'v156' and len(nw[1]) == 4, f"a new card, id v156, 4 lines ({nw[0]}, {len(nw[1])})")
    it = ' | '.join(nw[1])
    ok('weekend on a map' in it and 'Google Maps' in it, "line: the weekend map with directions in Google Maps")
    ok('Dates already agreed' in it and 'no vote' in it, "line: dates agreed, no vote")
    ok('P1 Travel' in it and 'Grand Prix' in it, "line: official match and Grand Prix packages on P1 Travel")
    ok('Spabreaks.com' in it and 'UK' in it, "line: spa days on Spabreaks.com for UK trips")
    ok(len(nw[2]) == 1 and 'weekend on a map' in nw[2][0], f"friends: the weekend map ({nw[2]})")
    ok(not EMOJI.search(it + ''.join(nw[2]) + nw[3]), "no emoji")
    ok("New in this test version" not in E("document.body.innerText"), "a brand-new user sees no card on the start screen")
    E("__t.ACT.timeTo(1); __t.tabTo('home')"); page.wait_for_timeout(300)
    ok("New in this test version" not in E("document.body.innerText"), "nor on Home")
    b.close()
    # someone who closed the last card (v126): sees this one on Home, 3 lines and See everything new; friends see theirs
    b, page, errs2 = new_page(p, 360, 800)
    E = page.evaluate
    E("localStorage.setItem('hurrah-news', JSON.stringify({first: 'old', seen: 'v126'}))")
    page.goto(URL); page.wait_for_timeout(800)
    E = page.evaluate
    try:
        E("__t.ACT.timeTo(1); __t.tabTo('home')"); page.wait_for_timeout(300)
        t = E("document.body.innerText")
        ok("New in this test version" in t and nw[1][0] in t and nw[1][2] in t and nw[1][3] not in t, "a returning user sees the card on Home: the first 3 lines")
        tap(page, '#view [data-sheet="news"]', wait=300)
        t = E("document.body.innerText")
        ok(all(x in t for x in nw[1]), "See everything new lists all 4")
        E("__t.st.sheet = null; __t.ACT.pTimeTo(3)"); page.wait_for_timeout(300)
        t = E("document.body.innerText")
        ok(nw[2][0] in t and nw[1][1] not in t, "a friend sees the friends' line only")
        E("__t.ACT.timeTo(1); __t.tabTo('home')"); page.wait_for_timeout(300)
        tap(page, '#view [data-act="newsSeen"]', wait=300)
        ok("New in this test version" not in E("document.body.innerText"), "Got it hides it")
        page.goto(URL); page.wait_for_timeout(800)
        E("__t.ACT.timeTo(1); __t.tabTo('home')"); page.wait_for_timeout(300)
        ok("New in this test version" not in E("document.body.innerText"), "and it stays hidden after reopening")
    except Exception as e:
        ok(False, f"returning user flow ({e})")
    ok(not errs and not errs2, f"no console errors ({(errs + errs2)[:2]})")
    b.close()
print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
