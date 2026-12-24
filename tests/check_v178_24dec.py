"""Checks on v178 by the testing thread (24 Dec), six corrections:
1 Home's next step asks "Do you have dates agreed?" first (also after Yes with no dates), never straight to the vote;
2 a paid bill's sheet says "You paid Jack £x" with the day;
3 bill rows during the trip say they're paid in Settle up after the trip (Samuel's pop-up: later, in Settle up);
4 "Friday tapas: your items" lists the items;
5 the Bills and kitty sheet has a pay button once Settle up is open;
6 before the invite goes out, Group shows no stand-in names, just how many are still to invite."""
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
    # 1 and 6: a signed-in organiser's new hen do, saved, dates question not answered
    E("(() => { const t = 'Hen do for Kate in Brighton, 6 of us, March, 1 night, £200 each.'; __t.st = Object.assign(__t.st, {notes: t, signed: true, started: true, screen: 'reading', found: null, spreadOnce: undefined}); __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); })()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(1000)
    E("__t.ACT.save()"); page.wait_for_timeout(300)
    E("(() => { __t.st.datesAgreed = undefined; __t.st.pollSaved = false; __t.st.shared = false; __t.st.date = null; __t.render(); })()")
    t0 = E("__t.todos()[0]")
    ok(t0[1] == 'Do you have dates agreed?' and t0[3] == 'go:datesQ', f"1: unanswered, Home asks the dates question ({t0[1]}, {t0[3]})")
    E("(() => { __t.st.datesAgreed = true; __t.render(); })()")
    t0 = E("__t.todos()[0]")
    ok(t0[3] == 'go:datesQ' and 'weekends' not in t0[1].lower(), f"1: Yes with no dates, Home goes back to picking them ({t0[1]}, {t0[3]})")
    E("(() => { __t.st.datesAgreed = false; __t.render(); })()")
    t0 = E("__t.todos()[0]")
    ok(t0[3] == 'go:poll', f"1: after No, the vote ({t0[1]})")
    E("(() => { __t.st.datesAgreed = undefined; __t.render(); })()")
    E("__t.tabTo('home')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Choose some weekends' not in v, "1: Home doesn't offer 'Choose some weekends' before the question")
    E("__t.tabTo('group')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    sample = E("__t.ppl().filter(([i]) => i !== 'SB' && !__t.isHon(i)).map(([, n]) => n)")
    ok('Not invited yet' not in v and not any(n in v for n in sample[:4]), f"6: no stand-in names before the invite ({[n for n in sample[:4] if n in v]})")
    ok('more to invite' in v, "6: says how many are still to invite")
    b.close()
    # 2-5: the sample stag do, friend's view
    b, page, errs2 = new_page(p)
    E = page.evaluate
    E("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(500); E("__t.tabTo('money')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Due now · in Settle up' not in v and 'Paid in Settle up, after the trip' in v, "3: on the trip, bills are paid in Settle up after the trip")
    btn = page.locator('#view [data-sheet="pPayHow"]')
    if btn.count():
        btn.first.click(); page.wait_for_timeout(300)
        sh = page.inner_text('.sheet')
        ok(page.locator('.sheet button:has-text("Pay ")').count() == 0, "5: no pay button during the trip")
        ok(re.search(r'tapas £[\d.]+', sh) is not None, f"4: the tapas line lists the items ({sh[:160]!r})")
    else:
        ok(False, "3-5: the friend has a bills row on the trip")
    E("(() => { __t.st.sheet = null; __t.render(); })()")
    E("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(500); E("__t.tabTo('money')"); page.wait_for_timeout(300)
    mine = E("__t.PAYS().filter(x => x.from === __t.me()).map(x => x.id)")
    ok(len(mine) >= 1, f"set-up: the friend pays someone ({mine})")
    if mine:
        pid = mine[0]
        E(f"(() => {{ __t.st.settle[{pid!r}] = 'open'; __t.st.sheet = 'pPayHow'; __t.st.arg = {pid!r}; __t.render(); }})()"); page.wait_for_timeout(200)
        ok(page.locator('.sheet button:has-text("Pay ")').count() == 1, "5: Settle up open, the sheet has a pay button")
        E(f"(() => {{ __t.st.settle[{pid!r}] = 'done'; __t.st.settleOn = {{[{pid!r}]: __t.st.nowD}}; __t.render(); }})()"); page.wait_for_timeout(200)
        sh = page.inner_text('.sheet')
        ok(re.search(r'You paid \w+', sh) and 'You pay ' not in sh and re.search(r'Paid on \w{3} \d+ \w{3}', sh), f"2: a paid one says 'You paid' with the day ({sh[:220]!r})")
        ok(page.locator('.sheet button:has-text("Pay ")').count() == 0, "2: no pay button once paid")
    ok(not errs and not errs2, f"no page errors {errs + errs2}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
