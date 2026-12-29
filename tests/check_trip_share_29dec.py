"""The trip for real, shared (29 Dec): bills, kitty spends and settle-up payments on two phones, the organiser's and a friend's, through a
made-up server that keeps rows the way ours does. Sections: python3 tests/check_trip_share_29dec.py [names]"""
import sys, re, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
from flow import *
from check_trip_real_29dec import real, opened, save, NAMES  # the same locked do
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
want = lambda k: len(sys.argv) < 2 or k in sys.argv[1:]
class Srv:
    """rows by ID; the last write wins; a deleted row stays deleted"""
    def __init__(s): s.t = {'bills': {}, 'spends': {}, 'pays': {}}; s.state = {}; s.mem = {}
    def sync(s, pg, who):
        o = pg.evaluate("__t.shOut()")
        for k in ('bills', 'spends', 'pays'):
            for r in o[k]: s.t[k][r['id']] = {'added_by': who, **s.t[k].get(r['id'], {}), **r}
            if o[k]: pg.evaluate("([k, ids]) => __t.shSent(k, ids)", [k, [r['id'] for r in o[k]]])
        for k, i in o['del']: s.t[k].pop(i, None)
        if o['del']: pg.evaluate("ids => __t.shSent('del', ids)", [i for _, i in o['del']])
        pg.evaluate("d => { __t.shIn(d); __t.render(); }", {k: list(v.values()) for k, v in s.t.items()})
def friend(g, st, day, i=0, page=None, members=None):
    """the same do on a friend's phone: member i of the guest list"""
    s = json.loads(st); ms = members or s['members']; state = {k: v for k, v in s.items() if k not in ('members', 'extraBills', 'kSp', 'sett', 'shDel', 'payDet', 'honMember', 'dos', 'going')}
    d = {'id': 'T1', 'state': state, 'members': ms, 'member': ms[i], 'pay': {'name': 'Pat Test', 'sort': '04-00-04', 'acct': '12345678', 'links': {}}}
    pg = page
    if not pg:
        pg = g.b.contexts[0].new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.add_init_script(f"window.__hurrahToday = '{day}'"); pg.goto(BASE); pg.wait_for_timeout(400); pg.errs = errs
    pg.evaluate("d => { __t.openFriend(d); __t.render(); }", d); pg.wait_for_timeout(120); return pg
txt = lambda pg, sc: pg.evaluate(f"(() => {{ __t.st.sheet = null; __t.go('{sc}'); return document.getElementById('view').innerText; }})()")
def bill(pg, amt, what, **kw):
    pg.evaluate("([amt, what, kw]) => { const t = __t; t.st.ab = Object.assign({}, t.st.ab, {who: 'all', sel: [], split: 'Equally', honour: false, parts: null, by: null, amt, typed: true, typedT: what, typing: false, t: ''}, kw); t.ACT.addBill(); }", [amt, what, kw]); pg.wait_for_timeout(60)
net = lambda pg, a, b: pg.evaluate("([a, b]) => Math.round(__t.PAYS().filter(x => __t.setl(x.id) === 'open').reduce((s, x) => s + (x.from === a && x.to === b ? x.e : x.from === b && x.to === a ? -x.e : 0), 0) * 100) / 100", [a, b])
R1 = 'RK'; D1 = 'DM'
if __name__ == '__main__':
  with sync_playwright() as p:
    if want('bills'):
        g, s = real(p); day = '2027-05-15'; S = Srv(); A = opened(g, s, day); F = friend(g, save(A), day)
        ok(F.evaluate("__t.st.screen") in ('phome',) and F.evaluate("__t.me()") == R1, f"bills: the friend opens it as themselves ({F.evaluate('[__t.st.screen, __t.me()]')})")
        bill(A, 80, 'Taxi from the station'); S.sync(A, 'org'); S.sync(F, 'm0')
        n = A.evaluate("__t.goingIds().length"); e = round(80 / n, 2)
        ok(abs(net(F, R1, 'SB') - e) < .011 and abs(net(A, R1, 'SB') - e) < .011, f"bills: £80 between {n}: the friend owes {e} on both phones ({net(F, R1, 'SB')}, {net(A, R1, 'SB')})")
        t = txt(F, 'pbills'); ok('Taxi from the station' in t, "bills: the friend sees the bill"); 
        bill(F, 40, 'Breakfast'); S.sync(F, 'm0'); S.sync(A, 'org'); t = txt(A, 'bills')
        ok('Breakfast' in t and 'Raj' in t, "bills: the organiser sees the friend's bill, and who paid"); ok(abs(net(A, R1, 'SB') - round(e - 40 / n, 2)) < .011 and abs(net(F, R1, 'SB') - net(A, R1, 'SB')) < .001, f"bills: one line for the difference, the same on both ({net(A, R1, 'SB')}, {net(F, R1, 'SB')})")
        tot = A.evaluate("(() => { const b = {}; __t.PAYS().forEach(x => { b[x.from] = (b[x.from] || 0) - x.e; b[x.to] = (b[x.to] || 0) + x.e; }); return b; })()"); ok(abs(sum(tot.values())) < .02, f"bills: what's owed adds up to nothing overall ({sum(tot.values()):.3f})")
        i = F.evaluate("__t.st.extraBills.find(x => x.t === 'Taxi from the station').id"); F.evaluate("i => { __t.sheet('xbill', i); }", i); t = F.evaluate("document.getElementById('sheet') ? document.getElementById('sheet').innerText : document.body.innerText"); ok('paid by the organiser' in t.lower() and t.split('Taxi from the station')[-1].count('You\n') == 1, f"bills: on the friend's phone it's paid by the organiser, and one person is You ({t[-260:]!r})"); ok('Take' not in t and 'Delete' not in t and 'Remove' not in t, f"bills: a friend can't take off someone else's bill ({t[:200]!r})")
        A.evaluate("i => { __t.ACT.billDel(i); }", i); S.sync(A, 'org'); S.sync(F, 'm0'); ok('Taxi from the station' not in txt(F, 'pbills') and not S.t['bills'].get(i), "bills: taken off on one phone, gone on the other")
        S.sync(F, 'm0'); ok(i not in S.t['bills'], "bills: and it doesn't come back")
        # offline: added with no signal on both, both kept
        bill(A, 30, 'Coffees'); bill(F, 21, 'Ice cream'); S.sync(A, 'org'); S.sync(F, 'm0'); S.sync(A, 'org')
        ok(all(x in txt(A, 'bills') and x in txt(F, 'pbills') for x in ('Coffees', 'Ice cream')), "bills: two bills added with no signal are both kept"); ok(net(A, R1, 'SB') == net(F, R1, 'SB') and net(A, D1, 'SB') == net(F, D1, 'SB'), "bills: both phones agree on what's owed")
        ok(not A.errs and not F.errs, f"bills: no page errors ({A.errs[:1]}, {F.errs[:1]})"); g.close()
    if want('settle'):
        g, s = real(p); day = '2027-05-17'; S = Srv(); A = opened(g, s, '2027-05-16'); base = {}
        bill(A, 100, 'Boat trip'); s = save(A); S.sync(A, 'org'); A.close(); A = opened(g, s, day); F = friend(g, save(A), day); S.sync(F, 'm0'); S.sync(A, 'org')
        owe = net(F, R1, 'SB'); ok(owe > 0, f"settle: the friend owes the organiser {owe}"); pid = F.evaluate("([a, b]) => __t.PAYS().find(x => x.from === a && x.to === b).id", [R1, 'SB'])
        F.evaluate("i => __t.ACT.pSettle(i)", pid); F.wait_for_timeout(4500); ok(F.evaluate("__t.st.sett.map(x => x.s)") == ['said'], "settle: said, and nobody confirms it for them"); S.sync(F, 'm0'); S.sync(A, 'org')
        row = A.evaluate("__t.st.sett[0]"); ok(row and row['s'] == 'said' and abs(row['g'] - owe) < .001, f"settle: the organiser sees £{owe} said ({row})"); ok(abs(net(A, R1, 'SB')) < .01, "settle: nothing more owed meanwhile")
        t = txt(A, 'settle'); ok('Confirm' in t, f"settle: with a Confirm to tap ({t[:300]!r})" if 'Confirm' not in t else "settle: with a Confirm to tap")
        A.evaluate("i => __t.ACT.settleOk(i)", row['id']); S.sync(A, 'org'); S.sync(F, 'm0'); ok(F.evaluate("__t.st.sett[0].s") == 'done', "settle: confirmed on the friend's phone too")
        bill(A, 60, 'Late minibus'); S.sync(A, 'org'); S.sync(F, 'm0'); n = A.evaluate("__t.goingIds().length"); ok(abs(net(F, R1, 'SB') - 60 / n) < .011, f"settle: a bill added later only asks for its own part ({net(F, R1, 'SB')} of {60 / n:.2f})"); ok(F.evaluate("__t.st.sett[0].g") == row['g'], "settle: what was paid stays as it was paid")
        i = A.evaluate("__t.st.extraBills.find(x => x.t === 'Boat trip').id"); A.evaluate("i => __t.ACT.billDel(i)", i); S.sync(A, 'org'); S.sync(F, 'm0'); exp = round(60 / n - 100 / n, 2)
        ok(abs(net(F, R1, 'SB') - exp) < .021, f"settle: a bill taken off after it was paid comes back to them ({net(F, R1, 'SB')}, expected {exp})")
        ok(not A.errs and not F.errs, f"settle: no page errors ({A.errs[:1]}, {F.errs[:1]})"); g.close()
    if want('parts'):
        g, s = real(p); day = '2027-05-15'; S = Srv(); A = opened(g, s, day); F = friend(g, save(A), day)
        A.evaluate("([a, b]) => { const t = __t; t.st.ab = Object.assign({}, t.st.ab, {who: 'some', sel: ['SB', a, b], split: 'Custom', honour: false, by: null, amt: 60, typed: true, typedT: 'Dinner', typing: false, t: '', parts: null}); t.go('addbill'); }", [R1, D1]); splits = A.evaluate("[...document.querySelectorAll('[data-act=\"abSplit\"]')].map(x => x.dataset.arg)"); ok('By item' not in splits, f"parts: no by-item link that doesn't exist yet ({splits})")
        g.close()
    if want('kitty'):
        g, s = real(p); day = '2027-05-14'; S = Srv(); x = json.loads(s); x['kittySet'] = True; x['kitty'] = {**(x.get('kitty') or {}), 'keeper': 'SB', 'each': 40}; s = json.dumps(x)
        A = opened(g, s, day); f0 = A.evaluate("__t.kPaid ? [__t.kittyIn().length, __t.kSpends().length] : null"); F = friend(g, save(A), day); t = txt(F, 'pkitty'); ok('undefined' not in t and 'NaN' not in t, "kitty: the friend's kitty reads right")
        F.evaluate("() => __t.ACT.pKitty()"); m = F.evaluate("(__t.render(), __t.st.myMember.answers.kitty)"); ok(m and m['first']['at'], f"kitty: 'I've put it in' goes with the friend's own answers ({m})")
        ms = json.loads(save(A))['members']; ms[0]['answers'] = F.evaluate("__t.st.myMember.answers"); A.evaluate("ms => { __t.st.members = ms; __t.render(); }", ms); ok(A.evaluate("(__t.st.kFirst || {}).RK") == 'said', "kitty: the keeper sees they've said so"); t = txt(A, 'kitty'); ok('Raj' in t, "kitty: with their name")
        A.evaluate("() => __t.ACT.kFirstOk('RK')"); ok(A.evaluate("__t.st.kFirst.RK") == 'paid', "kitty: and confirms it")
        A.evaluate("() => { __t.st.kSp = [...(__t.st.kSp || []), {id: 'aaaaaaaa-0000-4000-8000-000000000001', i: 'beer', t: 'First round', e: 24, who: null, by: 'SB', ts: new Date().toISOString(), dirty: true}]; __t.render(); }"); S.sync(A, 'org'); S.sync(F, 'm0'); F.evaluate("() => { __t.st.kSpOpen = true; }"); t = txt(F, 'pkitty'); ok('First round' in t and '24' in t, f"kitty: a spend shows on the friend's phone ({t[-500:]!r}, {F.evaluate('__t.st.kSp')})"); A.evaluate("() => __t.ACT.kDel('aaaaaaaa-0000-4000-8000-000000000001')"); S.sync(A, 'org'); S.sync(F, 'm0'); ok('First round' not in txt(F, 'pkitty'), "kitty: and goes when it's taken off")
        ok(not A.errs and not F.errs, f"kitty: no page errors ({A.errs[:1]}, {F.errs[:1]})"); g.close()
    if want('friend'):
        g, s = real(p)
        for day, stage in (('2027-01-10', 'plan'), ('2027-05-15', 'trip'), ('2027-05-18', 'after')):
            A = opened(g, s, day); F = friend(g, save(A), day); ok(F.evaluate("__t.st.stage") == stage, f"friend: it's {stage} on {day}"); bad = {}; tx = {}
            for sc in ('phome', 'pitin', 'pmoney', 'pbills', 'pkitty', 'pgroup', 'settle', 'photos', 'wmap', 'bills', 'kitty'):
                if not F.evaluate(f"!!__t.R['{sc}']"): continue
                tx[sc] = txt(F, sc)
            hit = {sc: [w for w in (r'\bSam\b', r'\bLee\b', 'undefined', 'NaN', 'mock-up', 'Bar Abaco', 'Friday tapas', 'null') if re.search(w, t)] for sc, t in tx.items()}; hit = {k: v for k, v in hit.items() if v}
            ok(not hit, f"friend: nothing made up, nobody else's name on {day} ({hit})"); ok(not F.errs, f"friend: no page errors on {day} ({F.errs[:2]})")
            F.evaluate("__t.st.stack = []; __t.go('phome'); __t.sheet('acct')"); t = F.evaluate("document.body.innerText"); ok('Raj' in t, "friend: the account is the friend's own"); F.close(); A.close()
        # their own do is safe while they look at someone else's
        A = opened(g, s, '2027-01-10'); A.evaluate("() => { __t.st.dos = []; }"); own = A.evaluate("__t.st.d.where"); F = friend(g, save(A), '2027-01-10', page=A); ok(A.evaluate("__t.st.dos.length") == 1 and A.evaluate("__t.st.dos[0].d.where") == own and not A.evaluate("__t.doReal()"), "friend: their own do is put away safely, and the friend's is never taken for theirs")
        A.evaluate("() => __t.ACT.doSwitch('0')"); ok(A.evaluate("[!!__t.st.friendOf, __t.st.dos.length, __t.st.viewAs]")[:2] == [False, 0] and A.evaluate("__t.st.screen") == 'home', f"friend: and opens again as the organiser ({A.evaluate('[__t.st.screen, __t.st.viewAs, __t.st.dos.length]')})"); g.close()
    if want('claims'):
        g, s = real(p); day = '2027-01-10'; A = opened(g, s, day); A.evaluate("(() => { __t.st.depAsked = true; __t.st.depAskD = __t.st.nowD; __t.render(); })()"); F = friend(g, save(A), day)
        F.evaluate("() => { __t.st.paidDay = 'today'; __t.ACT.paidYes('dep'); }"); c = F.evaluate("(__t.st.myMember.answers.paid || {}).dep"); amt = A.evaluate("__t.depOf()"); ok(c and abs(c['amt'] - amt) < .001 and c['on'] == 'Sun 10 Jan', f"claims: 'I've paid' goes with the amount asked and the day ({c}, {amt})")
        ms = json.loads(save(A))['members']; ms[0]['answers'] = F.evaluate("__t.st.myMember.answers"); A.evaluate("ms => { __t.st.members = ms; __t.render(); }", ms); ok(A.evaluate("__t.st.dep.RK") == 'said', "claims: the organiser is asked to confirm"); A.evaluate("() => { __t.st.dep.RK = 'paid'; __t.render(); }")
        F = friend(g, save(A), day, page=F, members=ms); ok(F.evaluate("__t.st.dep.RK") == 'paid' and 'confirmed' in txt(F, 'pmoney').lower() or 'paid' in txt(F, 'pmoney').lower(), "claims: once confirmed, the friend's phone says so")
        # undo before it's confirmed
        F2 = friend(g, s, day); F2.evaluate("(() => { __t.st.depAsked = true; __t.st.paidDay = 'today'; __t.ACT.paidYes('dep'); __t.ACT.pUndo('dep'); __t.render(); })()"); ok(not F2.evaluate("(__t.st.myMember.answers.paid || {}).dep") and F2.evaluate("__t.st.dep.RK") not in ('said', 'paid'), "claims: undone goes everywhere"); ok(not F.errs and not F2.errs, f"claims: no page errors ({F.errs[:1]}, {F2.errs[:1]})"); g.close()
  print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
  sys.exit(1 if FAILS else 0)
