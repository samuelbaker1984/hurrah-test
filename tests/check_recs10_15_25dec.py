"""End to end test v177, recommendations 10 to 15 (25 Dec):
10 "I've paid": no future day, no Yes without a day, and after "Not yet" the friend is told it hasn't arrived;
11 removing the bank details keeps the payment links, and links alone can be saved;
12 on the one link, "Are you Tom?" is answered before anyone can join;
13 with the dates set, "Yes, I'm in" is the yes (no second "Can you make it?"), and the thanks says the dates;
15 a late arrival moves a must-do that won't fit before dinner, and our things after the leave-by time come out."""
import sys, re
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    # 10: the friend's "I've paid"
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.pTimeTo(2)"); page.wait_for_timeout(500)
    E("(() => { __t.st.depAsked = true; delete __t.st.dep[__t.me()]; __t.st.sheet = 'paidQ'; __t.st.arg = 'dep'; __t.st.paidDay = 'other'; __t.st.paidOther = ''; __t.render(); })()"); page.wait_for_timeout(200)
    ok(page.locator('.sheet [data-act="paidYes"]').is_disabled(), "10: 'Another day' with no day picked: Yes is greyed out")
    mx = E("document.getElementById('paidDate').max")
    ok(mx == E("__t.isoD(__t.today())"), f"10: the date box stops at today ({mx})")
    page.fill('#paidDate', '2027-06-01'); page.wait_for_timeout(150)
    ok(page.locator('.sheet [data-act="paidYes"]').is_disabled(), "10: a day still to come can't be picked")
    E("__t.ACT.paidYes('dep')"); page.wait_for_timeout(150)
    ok(E("__t.st.dep[__t.me()]") != 'said', "10: …and isn't accepted")
    page.fill('#paidDate', E("__t.isoD(__t.today())")); page.wait_for_timeout(150)
    ok(not page.locator('.sheet [data-act="paidYes"]').is_disabled(), "10: today's date is fine")
    # Not yet: the organiser sends it back
    me = E("__t.me()")
    E(f"(() => {{ __t.st.sheet = null; __t.st.dep['{me}'] = 'said'; __t.ACT.notYet('{me}'); __t.st.sheet = null; __t.tabTo('money'); }})()"); page.wait_for_timeout(300)
    ok('hasn’t seen your payment arrive yet' in page.inner_text('#view'), "10: after 'Not yet' the friend's card says it hasn't arrived")
    b.close()
    # 11: payment details
    b, page, errs = new_page(p)
    E = page.evaluate
    E("(() => { __t.ACT.timeTo(4); __t.st.payDet = {SB: {name: 'Sam B', sort: '00-00-00', acct: '00000000', links: {monzo: 'monzo.me/samtest'}}}; __t.st.sheet = 'payDet'; __t.render(); })()"); page.wait_for_timeout(200)
    ok(page.locator('.sheet [data-act="pdDelBank"]').count() == 1, "11: 'Remove the bank details' is offered on its own")
    E("__t.ACT.pdDelBank()"); page.wait_for_timeout(200)
    d = E("__t.st.payDet.SB")
    ok(d and not d.get('sort') and d.get('links', {}).get('monzo') == 'monzo.me/samtest', f"11: removing the bank details keeps the Monzo link ({d})")
    E("(() => { __t.st.sheet = 'payDet'; __t.render(); })()"); page.wait_for_timeout(200)
    for f in ['pdName', 'pdSort', 'pdAcct']:
        if page.locator('#' + f).count(): page.fill('#' + f, '')
    E("__t.ACT.pdSave()"); page.wait_for_timeout(200)
    ok(E("__t.st.sheet") != 'payDet' and E("!__t.st.payDet.SB.sort"), "11: a link alone can be saved, with the bank boxes empty")
    b.close()
    # 12 and 13: the one link for everyone, dates set
    b, page, errs = new_page(p)
    E = page.evaluate
    E("(() => { __t.ACT.timeTo(2); const s = __t.st; s.honMode = 'none'; s.gIsHon = null; s.gStep = 0; s.gName = ''; s.gAns = {}; s.date = __t.pollList()[0]; s.datesFixed = true; __t.go('guest'); })()"); page.wait_for_timeout(300)
    if E("__t.oneLinkOn()"):
        ok(page.locator('[data-act="gInn"]').count() == 0 and 'First, answer' in page.inner_text('#gAns'), "12: 'Are you in?' waits for 'Are you Tom?'")
        E("__t.ACT.gInn('in')"); E("__t.ACT.gSend()"); page.wait_for_timeout(150)
        ok(E("__t.st.gStep") == 0 and not E("__t.st.guest"), "12: …and can't be got round")
        E("__t.ACT.gIsHon('0')"); page.wait_for_timeout(150)
        page.locator('[data-act="gInn"]').first.click(); page.wait_for_timeout(150); page.fill('#gname', 'Chris'); page.fill('#gcontact', 'chris@example.com'); page.wait_for_timeout(150)
        ok(not page.locator('#gSend').is_disabled(), "12: after 'No', Chris can answer")
    else:
        ok(False, "set-up: the one link for everyone is on")
    ok(page.locator('[data-act="gAns"]').count() == 0 and E("Object.values(__t.st.gAns)").count('Yes') == 1, "13: with the dates set, I'm in counts as yes, and nothing asks again")
    E("(() => { __t.st.gStep = 3; __t.render(); })()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok('You’re down for' in v and 'Sam will confirm the date' not in v, "13: the thanks says the dates, not 'Sam will confirm the date'")
    b.close()
    # 15: a 19:00 landing
    b, page, errs = new_page(p)
    E = page.evaluate
    t = 'Stag do for Tom in Lisbon, 8 of us, June, 3 nights, £500 each. Go-karting and a boat party.'
    E(f"(() => {{ const t = {t!r}; __t.st.notes = t; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(800)
    E("(() => { const k = __t.allItems().find(([k, it]) => it && it.must && __t.dayOfKey(k) > 0 && __t.isAct(it)); if (k) __t.moveTo(k[0], 0); __t.render(); })()")
    E("(() => { __t.st.sheet = 'times'; __t.render(); })()"); page.wait_for_timeout(200)
    E("(() => { const a = document.getElementById('tArr'); if (a) a.value = '19:00'; const d = document.getElementById('tDep'); if (d) d.value = '08:30'; __t.ACT.timesSave(); })()"); page.wait_for_timeout(300)
    late = E("(() => { const S = __t.daySched(0) || {}; return __t.dayItems(0).filter(([k, it]) => it && it.must && __t.isAct(it) && !__t.isNightIt(it)).map(([k, it]) => [it.n, S[k]]); })()")
    sh = page.inner_text('.sheet') if page.locator('.sheet').count() else ''
    ok(not late or 'no time before dinner' in sh, f"15: a must-do that won't fit before dinner after a 19:00 landing is moved, or shown as a clash ({late}; {sh[:160]!r})")
    L = E("__t.DAYS().length")
    after = E(f"(() => {{ const out = []; __t.dayItems({L} - 1).forEach(([k, it]) => {{ if (!it || it.must || it.mine || it.i === 'bed') return; const t = __t.hOf(__t.itTime(k, it)); if (t != null && t + 0.5 > __t.leaveH() + 0.01 && !/brunch|home/i.test(it.n)) out.push(it.n + ' ' + __t.itTime(k, it)); }}); return out; }})()")
    ok(not after, f"15: nothing of ours on the last day after the 08:30 leave-by ({after})")
    ok(not errs, f"no page errors {errs}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
