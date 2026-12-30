"""Samuel's phone tests of 24 Dec (version 34), items 1-4, checked in the prototype:
1 signed in already, a new plan asks "Do you have dates agreed?" before any vote (no "Next: pick some weekends" until he says No);
2 after locking, "Ask everyone for the deposit" after saving payment details, on Money's "What everyone pays" card and on
  Collect the money's deposit;
3 the waiting line names the stag or hen when they haven't answered ("Waiting on Tom and 1 more");
4 the organiser shows as Paid on Collect the money from locking."""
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
    # 1: a signed-in organiser builds a new plan
    E("(() => { const t = 'Stag do for Tom in Brighton, 4 of us, March, 1 night, £200 each.'; __t.st = Object.assign(__t.st, {notes: t, signed: true, started: true, screen: 'reading', found: null, spreadOnce: undefined}); __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); })()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(1500)
    v = page.inner_text('#view')
    ok('pick some weekends' not in v.lower(), "1: no 'Next: pick some weekends' before the dates question")
    btn = page.locator('#view button:has-text("Next: the dates"), #view button:has-text("Save and pick dates")')
    ok(btn.count() >= 1, "1: the plan's button leads to the dates")
    btn.first.click(); page.wait_for_timeout(400)
    ok(E("__t.st.screen") == 'datesQ' and 'Do you have dates agreed?' in page.inner_text('#view'), f"1: it asks 'Do you have dates agreed?' ({E('__t.st.screen')})")
    j = [r for r in E("__t.journey()") if r[1] == 'Dates and invites'][0]
    ok(j[4] == 'datesQ', f"1: Home's Dates and invites step goes to the question first ({j[4]})")
    page.click('[data-act="datesYes"]'); page.wait_for_timeout(200)
    ok(page.locator('#fixDate').count() == 1, "1: Yes goes straight to the day you arrive")
    page.click('[data-act="datesNo"]'); page.wait_for_timeout(300)
    ok(E("__t.st.screen") == 'poll', "1: No, let the group vote opens the weekends")
    ok(E("__t.pollGo()") == 'poll', "1: after No, the vote is the next step")
    # 3: waiting on the stag by name
    E("(() => { __t.st.shared = true; __t.render(); })()")
    inv, ans = E("__t.INV()"), E("__t.answeredN()")
    L = E("__t.ansLong()")
    hon = E("__t.PN('TS')")
    if inv - ans >= 2:
        ok(f"Waiting on {hon} and {inv - ans - 1} more" in L, f"3: the waiting line names the stag ({L})")
    else:
        ok(hon in L or 'Waiting' not in L, f"3: the waiting line names the stag ({L})")
    # 2 and 4: locked, deposit not asked yet
    E("__t.ACT.timeTo(4)"); page.wait_for_timeout(500)
    E("(() => { const s = __t.st; s.depAsked = false; Object.keys(s.dep).forEach(i => { if (i !== 'SB') s.dep[i] = undefined; }); s.balReq = false; s.dep.SB = undefined; __t.render(); })()"); page.wait_for_timeout(300)
    ok(E("__t.depAsked()") is False, "set-up: locked, deposit not asked")
    ok(E("__t.st.dep.SB") == 'paid', "4: the organiser's own share counts as paid from locking")
    E("__t.tabTo('money')"); page.wait_for_timeout(400)
    ok(page.locator('#view [data-act="askDep"]:has-text("Ask everyone for the deposit")').count() >= 1, "2: the Money tab (Collect the money, 27 Dec) offers 'Ask everyone for the deposit'")
    E("__t.go('money')"); page.wait_for_timeout(400)
    v = page.inner_text('#view')
    ok(page.locator('#view [data-act="askDep"]').count() >= 1 and 'not asked for yet' in v.lower(), "2: Collect the money's deposit says not asked, with the button")
    E("__t.go('group')"); page.wait_for_timeout(200); me_row = page.locator('[data-paytable] button').filter(has_text='You')  # screens review (27 Dec): one row each
    ok(me_row.count() >= 1 and 'Paid' in me_row.first.inner_text() and 'to pay' not in me_row.first.inner_text(), f"4: you show as Paid ({me_row.first.inner_text() if me_row.count() else ''})"); E("__t.go('money')"); page.wait_for_timeout(300)
    page.locator('#view [data-act="askDep"]').first.click(); page.wait_for_timeout(300)
    ok(E("__t.st.sheet") == 'remindFree' and E("__t.st.arg") == 'askdep', "2: the button opens the deposit message")
    E("(() => { __t.st.sheet = null; __t.render(); })()")
    # a plain Save of the payment details goes on to the ask
    E("__t.sheet('payDet')"); page.wait_for_timeout(300)
    page.fill('#pdName', 'S Test'); page.fill('#pdSort', '000000'); page.fill('#pdAcct', '00000000')
    page.click('.sheet [data-act="pdSave"]'); page.wait_for_timeout(300)
    ok(E("__t.st.sheet") == 'remindFree' and E("__t.st.arg") == 'askdep', f"2: after Save, the deposit message opens ({E('__t.st.sheet')})")
    ok('Ask for the deposit' in page.inner_text('.sheet'), "2: titled Ask for the deposit")
    page.click('.sheet [data-act="copyRemind"]'); page.wait_for_timeout(300)
    ok(E("__t.depAsked()") is True, "2: copying it marks the deposit as asked")
    ok(E("__t.st.dep.SB") == 'paid', "4: still paid after asking")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
