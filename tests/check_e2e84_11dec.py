"""11 Dec: the v84 end-to-end test's fixes (items 442-449, 451) and Samuel's invite page point (453)."""
import sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p, w=360, h=800)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    # 445: three lines and See everything new
    page.evaluate("localStorage.setItem('hurrah-news', JSON.stringify({first:'old', seen:null})); __t.st.newsSeen = null; __t.go('home'); __t.render()")  # B67: a returning user; page.wait_for_timeout(200)
    t = page.inner_text('#view')
    n = page.evaluate("__t.newsList().length")
    shown = sum(1 for x in page.evaluate("__t.newsList()") if x[:40] in t)
    ok(shown == min(3, n) and (('See everything new' in t) == (n > 3)), f"the card shows up to 3 of {n} lines, and See everything new only when there are more ({shown})")
    page.evaluate("__t.sheet('news')"); page.wait_for_timeout(300)
    st_ = page.inner_text('.sheet')
    ok(all(x[:40] in st_ for x in page.evaluate("__t.newsList()")), "See everything new lists them all")
    # 443: friends get their own lines
    fl = page.evaluate("(() => { __t.st.viewAs = 'friend'; const l = __t.newsList(); __t.st.viewAs = null; return l; })()")
    ok(len(fl) >= 1 and not any('kitty' in x.lower() or 'Money tab' in x for x in fl), f"friends have their own lines, none organiser-only ({fl})")
    # 446: one night is two days
    nights = page.evaluate("__t.parse('Brighton, 1 night, 10 of us').nights")
    ok(nights == 1, f"'1 night' is read as one night ({nights})")
    ok(page.evaluate("__t.parse('a night out in Brighton for 10, 2 nights').nights") != 1, "'a night out' isn't one night")
    d = page.evaluate("(() => { const o = __t.st.d.nights; __t.st.d.nights = 1; const n = __t.DAYS0().length; __t.st.d.nights = o; return n; })()")
    ok(d == 2, f"a one-night trip has 2 days ({d})")
    # 447: no name: 'the stag' in lower case, and we ask for it
    h = page.evaluate("(() => { const o = __t.st.d.name; __t.st.d.name = null; __t.st.d.type = 'stag'; const r = [__t.hon(), __t.Hon()]; __t.go('playback'); __t.render(); const t = document.getElementById('view').innerText; __t.st.d.name = o; return [r, t]; })()")
    ok(h[0] == ['the stag', 'the stag'] and 'What’s the stag’s name?' in h[1] and 'guest of honour (the guest of honour)' not in h[1], f"no name: 'the stag' and the question ({h[0]})")
    page.evaluate("__t.render()")
    # 453: the invite page says there are two links, before anything else
    page.evaluate("__t.st.date = null; __t.go('invite'); __t.render()"); page.wait_for_timeout(200)
    t = page.inner_text('#view')
    ok(t.find('link is different') > -1 and t.find('link is different') < t.find('Your first name' if 'Your first name' in t else 'SHARE WITH EVERYONE ELSE') and 'group chat' not in t.lower() and 'only' in t, f"B255: the different link explained at the top, never 'group chat' ({t[:300]!r})")
    box = page.evaluate("(() => { const el = [...document.querySelectorAll('#view .card')].find(c => c.innerText.includes('link is different')); const r = el.getBoundingClientRect(); return r.bottom; })()")
    ok(box < 800, f"the two-links box is on the first screen at 360x800 (ends at {box})")
    tap(page, '[data-act="invJump"]', wait=600)
    top_ = page.evaluate("document.getElementById('invHon').getBoundingClientRect().top")
    ok(top_ < 400, f"'link is below' scrolls to the guest of honour's link ({top_})")
    b.close()
    ok(not errs, f"no page errors {errs[:2]}")
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
