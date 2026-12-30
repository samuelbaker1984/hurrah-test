"""Deposits for real, the prototype's part (23 Dec; Samuel, 22 Dec: "I've paid" reaches the organiser, bank details shown to
friends from our server; built for the 23 Dec 18:30 phone build). With a real guest list (st.members, as in the app):
- moneyPublic() is what the friends' page reads (trips.money): what's asked, amounts, due dates, pay links, the reference tag,
  and the organiser's confirmations by member id; never a sort code or account number.
- a friend's claim (their own answers.paid) shows as Says paid with the day; It's in confirms it; Not yet keeps that claim
  out (no:<time>), and a new claim shows again; Undo takes it away.
- bank details go to window.hurrahBank once per change, never in the saved state.
- B286: a friend's "Bills and kitty: to Sam" row opens how it's worked out, as a running sum."""
import re, sys
from common import new_page, sync_playwright, confirm_pay, pay_totals
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(5)"); page.wait_for_timeout(500)
    # a real guest list: the app's st.members (friends in the order they joined) fill the friend slots
    E("""(() => { const st = __t.st; st.members = [
        {id: '11111111-1111-1111-1111-111111111111', name: 'Raj', rsvp: 'yes', answers: {}},
        {id: '22222222-2222-2222-2222-222222222222', name: 'Dan', rsvp: 'yes', answers: {}},
        {id: '33333333-3333-3333-3333-333333333333', name: 'Jack', rsvp: 'yes', answers: {}}];
      st.payDet = {SB: {name: 'Samuel Baker', sort: '12-34-56', acct: '12345678', links: {monzo: 'monzo.me/samuelb', revolut: 'revolut.me/samb'}}};
      for (const i of ['RK', 'DM', 'JW']) { delete st.dep[i]; __t.setBal(i, undefined); }
      st.balReq = false; st.payNo = {}; st.memClaim = {}; __t.render(); })()"""); page.wait_for_timeout(300)
    slots = E("['RK','DM','JW'].map(i => (__t.memOf(i) || {}).name)")
    ok(slots == ['Raj', 'Dan', 'Jack'], f"members fill the friend slots ({slots})")
    m = E("__t.moneyPublic()")
    ok(m.get('asked', {}).get('dep') is True and m.get('asked', {}).get('bal') is False, f"asked: the deposit, not the balance yet ({m.get('asked')})")
    ok(abs(m['dep']['each'] - E("__t.depOf()")) < 0.005 and re.match(r'\w{3} \d+ \w{3}', m['dep']['due']), f"the deposit each and its due date ({m['dep']})")
    ok(m['links'] == {'monzo': 'monzo.me/samuelb', 'revolut': 'revolut.me/samb'} and m['bank'] is True, f"pay links, and that bank details exist ({m['links']}, {m['bank']})")
    txt = str(m)
    ok('12345678' not in txt and '123456' not in txt and '12-34-56' not in txt, "no sort code or account number in what friends read from the trip")
    ok(re.fullmatch(r'[A-Z0-9]+', m.get('refTag') or 'X') is not None, f"a reference tag ({m.get('refTag')})")
    # Raj says he paid
    E("""(() => { __t.st.members[0].answers = {paid: {dep: {on: 'Wed 23 Dec', at: '2026-12-23T10:00:00Z'}}}; __t.render(); })()"""); page.wait_for_timeout(300)
    ok(E("__t.st.dep.RK") == 'said' and E("__t.st.paidOn['RK:dep']") == 'Wed 23 Dec', f"Raj's claim shows as Says paid with the day ({E('__t.st.dep.RK')})")
    E("__t.go('money')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('to confirm' in v, "organiser: Money says there's one to confirm"); page.evaluate("__t.sheet('person', 'RK')"); page.wait_for_timeout(200); ok('Says paid Wed 23 Dec' in page.inner_text('.sheet'), "organiser: Raj's page says he paid, with the day"); page.evaluate("__t.st.sheet = null; __t.render()")
    confirm_pay(page, 'RK')  # screens review (27 Dec): Confirm on his row
    page.wait_for_timeout(300)
    ok(E("__t.st.dep.RK") == 'paid' and E("__t.moneyPublic().conf['11111111-1111-1111-1111-111111111111']") == {'dep': 'paid'}, "It's in: confirmed, and the friend's page sees it")
    E("__t.render()"); ok(E("__t.st.dep.RK") == 'paid', "a confirmed payment stays confirmed")
    # Dan says he paid; it hasn't arrived
    E("""(() => { __t.st.members[1].answers = {paid: {dep: {on: 'Tue 22 Dec', at: '2026-12-23T10:05:00Z'}}}; __t.render(); })()"""); page.wait_for_timeout(200)
    ok(E("__t.st.dep.DM") == 'said', "Dan's claim shows")
    E("__t.go('money')"); page.wait_for_timeout(200)
    page.evaluate("__t.st.sheet = null; __t.tabTo('group')"); page.wait_for_timeout(200); page.click('#view [data-sheet="person"][data-arg="DM"]'); page.wait_for_timeout(300)  # screens review (27 Dec): "Not in my bank yet" is on his page
    page.click('.sheet [data-act="notYet"]'); page.wait_for_timeout(300)
    E("__t.render()"); page.wait_for_timeout(100)
    ok(E("__t.st.dep.DM") != 'said', "Not yet: the same claim doesn't come back")
    ok(E("__t.moneyPublic().conf['22222222-2222-2222-2222-222222222222']") == {'dep': 'no:2026-12-23T10:05:00Z'}, "Not yet: the friend's page is told it hasn't arrived")
    E("""(() => { __t.st.members[1].answers = {paid: {dep: {on: 'Wed 23 Dec', at: '2026-12-23T11:00:00Z'}}}; __t.render(); })()"""); page.wait_for_timeout(100)
    ok(E("__t.st.dep.DM") == 'said' and E("__t.st.paidOn['DM:dep']") == 'Wed 23 Dec', "a new claim after Not yet shows again")
    # Jack says, then takes it back
    E("""(() => { __t.st.members[2].answers = {paid: {dep: {on: 'Wed 23 Dec', at: '2026-12-23T12:00:00Z'}}}; __t.render(); })()"""); page.wait_for_timeout(100)
    ok(E("__t.st.dep.JW") == 'said', "Jack's claim shows")
    E("""(() => { __t.st.members[2].answers = {}; __t.render(); })()"""); page.wait_for_timeout(100)
    ok(E("__t.st.dep.JW") != 'said', "Jack's Undo takes it away")
    # the balance, once asked
    E("""(() => { __t.st.balReq = true; __t.st.members[0].answers = {paid: {dep: {on: 'Wed 23 Dec', at: '2026-12-23T10:00:00Z'}, bal: {on: 'Sat 27 Mar', at: '2027-03-27T10:00:00Z'}}}; __t.render(); })()"""); page.wait_for_timeout(100)
    ok(E("__t.st.bal.RK") == 'said' and E("__t.moneyPublic().asked.bal") is True, "the balance: asked, and Raj's claim shows")
    # bank details out, once per change
    E("""(() => { window.__bankCalls = []; window.hurrahBank = (t, d) => window.__bankCalls.push([t, d]); __t.st.tripId = 'trip-1'; __t.st.bankSent = null; __t.render(); __t.render(); })()"""); page.wait_for_timeout(100)
    calls = E("window.__bankCalls")
    ok(len(calls) == 1 and calls[0][0] == 'trip-1' and calls[0][1] == {'name': 'Samuel Baker', 'sort': '12-34-56', 'acct': '12345678'}, f"bank details sent once ({calls})")
    E("(() => { __t.st.payDet.SB = null; __t.render(); })()"); page.wait_for_timeout(100)
    calls = E("window.__bankCalls")
    ok(len(calls) == 2 and calls[1][1] is None, f"removed details clear the server's copy ({calls[-1:]})")
    # 29 Dec: a phone that never had the details (after logging out, or a new one) leaves the server's copy alone
    E("(() => { const p0 = __t.st.bankSent; window.__bankCalls = []; __t.st.payDet.SB = null; __t.st.bankSent = null; __t.render(); __t.st.bankSent = p0; })()"); page.wait_for_timeout(100)
    ok(E("window.__bankCalls.length") == 0, "a new phone without the details never clears them on the server")
    bs = E("__t.st.bankSent || ''")
    ok('12345678' not in bs and '123456' not in bs, f"the saved state keeps only a check value ({bs})")
    E("delete window.hurrahBank")
    # the prototype (no guest list) publishes nothing and changes nothing
    E("(() => { delete __t.st.members; })()")
    ok(E("__t.moneyPublic()") == {} and E("__t.memPaidSync()") is False, "no real guest list: nothing published or changed")
    # B286
    E("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(500); E("__t.tabTo('money')"); page.wait_for_timeout(300)
    btn = page.locator('#view [data-sheet="pPayHow"]')
    ok(btn.count() >= 1, f"B286: the friend's bills row opens how it's worked out ({btn.count()})")
    if btn.count():
        btn.first.click(); page.wait_for_timeout(300)
        sh = page.inner_text('.sheet')
        sh = '\n'.join(l for l in sh.split('\n') if ' · ' not in l and not re.match(r'^(tapas|cava|soft drinks|bread) £|^Pay ', l))  # nor the Pay button (24 Dec)  # the items line under a bill (24 Dec) isn't part of the sum
        vals = [float(x.replace(',', '')) * (-1 if s == '−' else 1) for s, x in re.findall(r'(−|\+)?\s?£([\d,]+(?:\.\d\d)?)', sh)]
        ok(re.search(r'What you pay \w+', sh) and len(vals) >= 2 and abs(sum(vals[:-1]) - vals[-1]) < 0.011, f"B286: a running sum that adds up ({vals})")
    ok(not errs, f"no page errors {errs}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
