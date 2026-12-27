"""End to end test v177, recommendations from 16 to 45 built on 25 Dec (worst first):
22 Christmas Day, Boxing Day and New Year's Day are flagged as closed days;
23 no beer garden as a Prague afternoon;
26 Hampstead ponds aren't "Free", Brighton Palace Pier is free to walk on (check_b58_15dec);
25 two versions at the same price show once (no "Pricier · £67 more" and "Priciest · £67 more");
29 (replaced 25 Dec 18:50 by v201 change 2: the kitty is its own optional line; see check_budget_7dec);
33 "Check your bank" sits on the organiser's Money tab when someone says they've paid;
35/39 the share to-do says who to send it to (everyone except the guest of honour; just them in a group of 2);
37 "Next up" on the trip is never a place we couldn't find;
38 no kitty top-up or "Running low" after the trip;
32 "Next: the dates" is a fixed bar for signed-in organisers too;
45 pay buttons stay on one line at 360 px;
42 logging out logs out straight away, with no "log back in with your email" after a Google sign-in, and one "Your account" heading;
43 no "About : our estimate" line when a thing has no time;
44 "an escape room" and "paintball" (no article), and "1 night" not "1 nights"."""
import sys
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # 44: words
    er = E("__t.artOf('Escape room')")
    ok(er == 'an escape room', f"44: 'an escape room' ({er})")
    ok(E("__t.artOf('Paintball')") == 'paintball', "44: 'paintball', with no 'a'")
    ok(E("__t.artOf('Cocktail class')") == 'a cocktail class', "44: 'a cocktail class'")
    ok(E("__t.plW(1, 'night', 'nights')") == '1 night' and E("__t.plW(2, 'night', 'nights')") == '2 nights', "44: '1 night', '2 nights'")
    # 23 and 26: the library
    ok(not E("__t.KNOWN.prague.some(x => /beer garden/i.test(x.n))"), "23: no beer garden in Prague's free things")
    hp = E("__t.priceTag(__t.localItem(__t.KNOWN.london.find(x => /Hampstead/.test(x.n))))")
    ok(not hp.startswith('Free'), f"26: Hampstead ponds (about £5) aren't shown as free ({hp})")
    # 25: two versions at the same price are one choice
    ok(E("__t.uniqCost([{cost:67.2}, {cost:67.4}, {cost:80}]).length") == 2, "25: versions at the same price show once")
    # 22: closed days
    E("__t.st.d.month = 'December'; delete __t.st.d.day")
    lab = E("(() => { const w = __t.WKALL().find(x => __t.busyOf(x[0]).includes('Christmas Day')); return w ? w[0] : null; })()")
    if lab:
        tag = E(f"__t.busyTag({lab!r})")
        ok('closed' in tag.lower() and 'Christmas Day' in tag, f"22: a Christmas weekend says most places are closed ({tag[-160:]!r})")
    else:
        ok(True, "22: no Christmas weekend in this year's list (skipped)")
    b.close()

    # 33: Check your bank on the Money tab
    b, page, errs2 = new_page(p); E = page.evaluate; errs += errs2
    E("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    E("(() => { const id = __t.payIds().find(i => i !== 'SB'); __t.st.depAsked = true; __t.st.dep[id] = 'said'; __t.tabTo('money'); })()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('check your bank' in v.lower() and 'ACTION NEEDED' in v.upper() and page.locator('#view [data-act="okPay"]').count() >= 1, "33: someone who says they've paid is on the Money tab, with Confirm (27 Dec)")
    E("__t.st.dep = {}; __t.render()"); page.wait_for_timeout(200)
    ok('check your bank' not in page.inner_text('#view').lower(), "33: …and goes when nobody is waiting to be checked")
    # 43: no empty time line
    ok('About :' not in E("document.body.innerText"), "43: no 'About :' line")
    # 42: log out
    E("__t.st.signed = true; __t.st.email = 'sam@example.com'; __t.st.sheet = 'logoutQ'; __t.render()"); page.wait_for_timeout(200)
    t = page.inner_text('.sheet')
    ok('with your email' not in t and 'Log back in to pick up' in t, f"42: the log-out sheet doesn't assume an email sign-in ({t[:120]!r})")
    E("__t.st.sheet = 'acct'; __t.render()"); page.wait_for_timeout(200)
    heads = E("[...document.querySelectorAll('.sheet *')].filter(x => x.children.length === 0 && /^your account$/i.test(x.textContent.trim())).length")
    ok(heads <= 1, f"42: one 'Your account' heading on the account sheet ({heads})")
    E("__t.ACT.signOut()"); page.wait_for_timeout(300)
    ok(E("__t.st.signed") is False, "42: logging out signs you out straight away")
    b.close()

    # 35/39: share to-do
    b, page, errs2 = new_page(p); E = page.evaluate; errs += errs2
    E("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    E("__t.st.shared = false; __t.st.honMode = 'own'; __t.render()"); page.wait_for_timeout(200)
    tds = E("JSON.stringify(__t.todos())")
    ok('everyone except' in tds or 'group chat' in tds, f"35: the share to-do says who to send it to")
    # 38: after the trip
    E("__t.ACT.timeTo(8)"); page.wait_for_timeout(400)
    E("__t.st.stage = 'after'; __t.tabTo('money'); __t.render()"); page.wait_for_timeout(300)
    v = E("document.body.innerText")
    ok('Running low' not in v and 'kitty is running low' not in v, "38: no 'Running low' after the trip")
    # 37: Next up is a real thing
    E("__t.ACT.timeTo(7)"); page.wait_for_timeout(400)
    E("(() => { const d = __t.dayItems(1); if (d[0]) { d[0][1].nf = true; d[0][1].n = 'Couldnt find test'; } __t.tabTo('home'); __t.render(); })()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    i = v.find('Next up')
    ok(i < 0 or 'Couldnt find test' not in v[i:i + 120], f"37: 'Next up' skips a place we couldn't find ({v[i:i+90]!r})")
    b.close()
    # 32: the next step stays on screen for a signed-in organiser
    b, page, errs2 = new_page(p, 360, 800); E = page.evaluate; errs += errs2
    E("__t.ACT.timeTo(1); __t.st.datesAgreed = null; __t.tabTo('itin')"); page.wait_for_timeout(400)
    bar = page.locator('[data-nextbar]')
    ok(bar.count() == 1 and 'Next' in bar.inner_text() and bar.bounding_box()['y'] + bar.bounding_box()['height'] <= 800, "32: 'Next: the dates' is a fixed bar, on screen without scrolling")
    # 45: pay buttons on one line at 360 px
    E("__t.ACT.pTimeTo(3); __t.tabTo('money')"); page.wait_for_timeout(400)
    hs = E("[...document.querySelectorAll('.paybtns > *')].map(e => [e.innerText, Math.round(e.getBoundingClientRect().height)])")
    ok(hs and all(h <= 52 for t, h in hs), f"45: each pay button is one line at 360 px ({hs})")
    # 44: a friend sees the organiser's budget, not "your budget"
    E("__t.st.d.hi = 350")
    bl = E("__t.budgetLine()")
    ok('your £' not in bl, f"44: a friend's budget line names the organiser's budget ({bl})")
    b.close()
    ok(not errs, f"no page errors {errs[:3]}")
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
sys.exit(1 if FAILS else 0)
