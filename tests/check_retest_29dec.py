"""The testing chat's re-test of v209 (29 Dec, "claude/Claude's re-test of v209 (29 Dec).md"): each problem reproduced with a real
group, brief to a locked list, and the figure worked out here from the prices. Run one: python3 tests/check_retest_29dec.py 3"""
import sys
from flow import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m[:900], flush=True)
    if not c: FAILS.append(m[:200])
near = lambda a, b, t=0.011: a is not None and b is not None and abs(a - b) <= t
ONLY = set(sys.argv[1:])
def want(n): return not ONLY or n in ONLY
W = lambda g, pre: ok(not g.errs, f"{pre}: no page errors ({g.errs[:2]})")

with sync_playwright() as p:
    if want('1'):
        for how in ('own', 'find', 'price'):
            g = G(p); g.send('askdep'); g.dep(*g.fr()); g.book('tapas', 300); s0 = g.share(); pg = g.page
            if how == 'find':
                g.E("(() => { const it = __t.allItems().find(([k]) => k === 'tapas')[1]; __t.st.sheet = 'pedit'; __t.st.arg = 'tapas'; __t.st.ps = {k: 'tapas', q: 'x', res: [{...it, n: it.n0 || it.n, sup: 'Testville Kitchen', p: 25, found: true}]}; __t.ACT.pickPs('0'); })()"); pg.wait_for_timeout(300)
            else:
                g.sheet('pedit', 'tapas'); g.tapS('[data-act="peView"][data-arg="own"]')
                pg.fill('#ownN', 'Pieminister'); pg.fill('#ownP', '15'); g.tapS('[data-act="ownSave"]', 400)
            w = g.S(); ok('already paid £300' in w and 'stays in everyone’s share' in w, f"1 {how}: it asks first, and says the £300 stays in ({J(w)[:230]})")
            if how == 'price':
                g.tapS('[data-act="impactNo"]'); ok(near(g.share(), s0) and g.E("__t.outLostL().length") == 0 and g.E("__t.bkOf('tapas', __t.allItems().find(([k]) => k === 'tapas')[1]).s") == 'paid', "1: Cancel leaves the booking and the share as they were"); g.close(); continue
            if 'impactGo' in pg.inner_html('div.sheet'): g.tapS('[data-act="impactGo"]', 400)
            it = g.E("(() => { const i = __t.allItems().find(([k]) => k === 'tapas')[1]; return {n: i.n, sup: i.sup, p: i.p}; })()"); n, pay = g.E("__t.C().going"), g.E("__t.C().pay")
            new = it['p'] * n; exp = round(s0 + new / pay, 2)
            ok(near(g.share(), exp, .02), f"1 {how}: £300 stays, plus the new one at £{it['p']} each: £{exp} (app £{g.share()})")
            t = g.sheet('supPaid'); ok('£300' in t and 'taken out of the plan' in t, f"1 {how}: £300 still under Paid to suppliers ({J(t)[:160]})")
            ok(any('£300 back' in x[0] for x in g.todos()), f"1 {how}: To do asks what came back")
            g.x(); ok(g.E("(() => { const x = __t.allItems().find(([k]) => k === 'tapas')[1]; return !__t.bkOf('tapas', x) || __t.bkOf('tapas', x).s !== 'paid'; })()"), f"1 {how}: the new place isn't marked as booked")
            g.book('tapas', 200); ok(near(g.E("__t.outLostSum()"), 300), f"1 {how}: booking the new place too keeps the £300 ({g.E('__t.outLostSum()')})"); W(g, '1'); g.close()

    if want('1b'):
        # something added to a day: taking out the one before it keeps the next one's booking
        g = G(p); g.send('askdep'); g.dep(*g.fr())
        g.E("(() => { __t.st.added[1] = [{n:'Darts', s:'x', p:10, i:'star', own:true}, {n:'Bowling', s:'y', p:12, i:'star', own:true}]; __t.render(); })()"); g.book('a1_1', 160); s0 = g.share()
        g.E("__t.ACT.removeItem('a1_0')"); g.page.wait_for_timeout(200); g.tapS('[data-act="impactGo"]')
        ok(g.E("__t.outLostSum()") == 0 and any(x[1] == 'Bowling' for x in g.items()) and '£160' in g.sheet('supPaid') and 'taken out' not in g.sheet('supPaid'), f"1b: Bowling is still booked for £160 after Darts is taken out ({J(g.sheet('supPaid'))[:140]})"); g.close()

    if want('2'):
        g = G(p); g.send('askdep'); g.dep(*g.fr()); by = g.fr()[1]; nm = g.E(f"__t.PN('{by}')"); g.book('tapas', 300, by=by)
        owe = lambda: round(sum((h[1] if z['from'] == 'SB' else -h[1]) for z in g.pays(by) for h in z['how']), 2); o0 = owe()
        g.sheet('pedit', 'tapas'); g.page.locator('div.sheet [data-act="removeItem"]').first.click(); w = g.S(); ok(f'{nm} has already paid £300' in w and 'You’ve already paid' not in w, f"2: the warning names {nm} ({J(w)[:260]})")
        g.tapS('[data-act="impactGo"]', 300); ok(near(owe(), o0) and any(near(h[1], 300) and 'they paid it' in h[0] for z in g.pays(by) for h in z['how']), f"2: you still owe {nm} £{o0} ({owe()})")
        td = [x for x in g.todos() if '£300' in x[0]]; ok(td and nm in td[0][0] + td[0][1] and 'your £300' not in td[0][0], f"2: To do names {nm} ({td})")
        o = g.sheet('outBack', 'o1'); ok(f'{nm} paid £300' in o, f"2: so does 'How much came back?' ({J(o)[:120]})"); g.x()
        g.send('balance'); g.bal(*g.fr()); g.after(); ok(near(owe(), o0, .02), f"2: after the trip too ({owe()})")
        g.E("__t.ACT.outBack('o1|all')"); g.page.wait_for_timeout(100); r = [h for z in g.pays(by) for h in z['how'] if 'First night' in h[0] or 'dinner' in h[0].lower()]
        ok(not r, f"2: once the restaurant has given {nm} it all back, you don't owe them for it ({r})"); W(g, '2'); g.close()

    if want('3'):
        g = G(p); n, pay = g.E("__t.C().going"), g.E("__t.C().pay"); b = g.items(); s0 = g.share(); g.send('askdep'); a, c = g.fr()[2], g.fr()[3]
        oth = g.E("__t.ppl().map(p => p[0]).filter(i => !__t.goingIds().includes(i) && !__t.isHon(i))")
        g.sheet('dropQ', a); q = g.S(); ok('The bookings stay as they are' not in q, f"3: with nothing booked it doesn't say the bookings stay ({J(q)[:200]})"); g.tapS('[data-act="dropDo"]')
        s1 = g.share(); per = [x for x in b if x[0] != 'stay']; ok('taken off' not in g.sheet('moneyHow'), "3: nothing booked, so nothing is charged for the person taken off"); g.x()
        g.sheet('addQ', oth[0]); g.tapS('[data-act="addDo"]'); ok(near(g.share(), s0, .02), f"3: one off, another on, nothing booked: back to £{s0} (£{s1}, then £{g.share()})")
        g.sheet('dropQ', a if False else c); g.tapS('[data-act="dropDo"]')
        tot = 0
        for k, nm, px in b:
            v = round(px * n if k == 'stay' else px * (n - 1), 2); tot += v; g.book(k, v)
        other = (g.E("Math.round(__t.allItems().filter(([,i]) => !i.kitty).reduce((a,[,i]) => a + (i.p||0), 0) * 100) / 100") - sum(x[2] for x in g.items())) * (n - 1)
        exp = round((tot + other) / (pay - 1), 2); ok(near(g.share(), exp, .02), f"3: everything booked for the {n-1} going at £{tot:g}: £{exp} each (app £{g.share()})"); W(g, '3'); g.close()
        # booked before they dropped out: their part stays, and someone taking the empty place uses it up
        g = G(p); b = g.items(); s0 = g.share(); g.send('askdep'); a = g.fr()[2]
        g.E("(() => { __t.bkItems().filter(([k]) => k !== 'stay').forEach(([k, it]) => __t.setBk(k, 'paid', {e: it.p / __t.FXr()})); __t.render(); })()"); s0 = g.share()
        booked = sum(x[2] for x in g.items() if x[0] != 'stay'); g.sheet('dropQ', a); g.tapS('[data-act="dropDo"]')
        ok(near(g.E("Object.values(__t.st.dropped)[0].lost || __t.lostSum()"), booked, .05), f"3: booked per person: their £{booked:.2f} stays ({g.E('__t.lostSum()')})")
        g.sheet('addQ', oth[0]); g.tapS('[data-act="addDo"]'); ok(near(g.share(), s0, .03) and near(g.E("__t.lostSum()"), 0), f"3: {oth[0]} takes the empty place: £{s0} again (app £{g.share()})"); g.close()

    if want('4'):
        for keep, sent in (('keep', 0), ('back', 0), ('back', 1)):
            g = G(p); g.send('askdep'); a = g.fr()[2]; g.dep(*g.fr()[:3]); d = g.E("__t.depOf ? __t.depOf() : 0") or g.E(f"__t.paidOf('{a}')"); c0 = g.E("__t.collected()"); s0 = g.share(); nm = g.E(f"__t.PN('{a}')")
            g.sheet('dropQ', a); g.tapS(f'[data-act="dropKeep"][data-arg="{keep}"]'); g.tapS('[data-act="dropDo"]')
            if sent: g.E(f"(() => {{ __t.st.settle = {{...__t.st.settle, 'q{a}': 'done'}}; __t.render(); }})()")
            q = g.sheet('addQ', a); g.tapS('[data-act="addDo"]'); pd = g.E(f"__t.paidOf('{a}')")
            if sent: ok(pd == 0 and near(g.E("__t.collected()"), c0 - d), f"4: given back and sent: {nm} is asked again ({pd})")
            else: ok(near(pd, d) and near(g.E("__t.collected()"), c0) and near(g.share(), s0, .02) and f'{nm}’s £{d:g} counts' in q.replace('.00', ''), f"4 {keep}: {nm}'s £{d} counts when they come back: collected £{c0} (app {pd}, £{g.E('__t.collected()')}; {J(q)[:200]})")
            ok(not [h for z in g.pays(a) for h in z['how'] if 'taken off' in h[0]], "4: nothing left to give back"); W(g, '4'); g.close()

    if want('5'):
        g = G(p); me = g.last(); g.send('askdep'); g.dep(*g.fr()); g.send('balance'); bal = g.E("__t.balOf ? __t.balOf() : null"); g.bal(*[i for i in g.fr() if i != me]); g.trip()
        ok('Pay the balance' in g.friend(me, 'home'), "5: on the trip the balance is still asked for"); g.org(); g.after()
        h = g.friend(me, 'home'); m = g.tab('money'); ok('Pay the balance' not in h and re.search(r'Trip money not paid yet', h), f"5: after the trip, Home asks once, in Settle up ({J(h)[:330]})")
        ok('TO PAY NOW' not in m.upper(), f"5: the Money tab doesn't ask again ({J(m)[:250]})"); g.org(); W(g, '5'); g.close()

    if want('6'):
        for br in (SMALL, "Stag do for Owen in Nottingham, 5 of us, May 2027, 2 nights, £450 each."):
            g = G(p, br); g.send('askdep'); g.dep(*g.fr()); g.send('balance'); g.bal(*g.fr()); g.sheet('kittyset'); g.tapS('[data-act="kittySave"]'); amt = g.E("__t.st.kitty.amt"); g.trip(); g.after()
            ok(g.pays() == [] and near(g.E("__t.kIn()"), amt), f"6: nobody else put in, so nothing is given back (kitty £{g.E('__t.kIn()')}, {[(z['to'], z['g']) for z in g.pays()]})")
            f = g.fr()[0]; g.E(f"(() => {{ __t.st.kFirst = {{'{f}': 'said'}}; __t.render(); }})()"); ok(any('kitty money' in x[0] and 'Confirm' in x[0] for x in g.todos()) and g.pays() == [], f"6: someone who said they'd put in is still to confirm after the trip ({g.todos()[:3]})")
            g.E(f"__t.ACT.kFirstOk('{f}')"); g.page.wait_for_timeout(100); ok([(z['to'], z['g']) for z in g.pays()] == [(f, amt)], f"6: once confirmed they get their £{amt} back"); W(g, '6'); g.close()

    if want('7'):
        for one in (False, True):
            for prem in ('dep', 'bal'):
                g = G(p, HEN.replace('May', 'January') if one else HEN, date='2027-01-22' if one else '2027-05-14', prem=prem); g.send('askdep'); g.dep(*g.fr()); n = len(g.ids()); per = g.E(f"__t.paidOf('{g.fr()[0]}')")
                m = re.search(r'(Paid to you so far) \|? ?£([\d,.]+)', J(g.tab('money'))); ok(m and near(money(m.group(2)), (n - 1) * per, .02) and near(g.E("__t.paidOf('SB')"), per), f"7 {prem}{' one payment' if one else ''}: {n} × £{per} = £{n * per:.2f} ({m and m.group(0)}, you £{g.E('__t.paidOf(\'SB\')')})")
                if one and prem == 'dep':
                    k, nm, px = g.items()[0]; g.book(k, round(px * g.E("__t.C().going") - 150, 2)); g.E("(__t.st.credit = 'kitty', __t.st.creditSeen = true, __t.render())"); t = g.E("__t.payIds().reduce((a, i) => a + __t.kCredit(i), 0)"); ok(near(t, 0, .06), f"7, B330.1: the one payment was already asked for, so nothing is moved into the kitty ({t})")
                W(g, '7'); g.close()

    if want('8'):
        g = G(p); me = g.last(); g.send('askdep'); g.dep(*g.fr()); g.send('balance'); g.bal(*g.fr()); g.sheet('kittyset'); g.tapS(f'[data-act="kIn"][data-arg="{me}"]'); g.tapS('[data-act="kittySave"]'); g.trip()
        m = g.friend(me, 'money'); k = g.go('pkitty'); ok('put mine in' not in k and 'Pay ' not in k and 'aren’t in the kitty' in k, f"8: out of the kitty, not asked on the Kitty page ({J(k)[:260]})"); ok('each to start' not in m, f"8: nor on the Money tab's row ({J(m)[-160:]})"); g.org(); W(g, '8'); g.close()

    if want('9'):
        for br, d0, days in (("Stag do for Jack in Birmingham, 10 of us, June 2027, 2 nights, £250 each. Active, sporty, outdoors.", '2027-06-12', 'gone'), ("Stag do for Jack in Birmingham, 10 of us, June 2027, 2 nights, £250 each. Active, sporty, outdoors.", '2027-06-10', 'gone or Sat'), ("Stag do for Jack in Birmingham, 10 of us, June 2027, 3 nights, £250 each. Active, sporty, outdoors.", '2027-06-10', 'Sat'), ("Stag do for Jack in Birmingham, 10 of us, June 2027, 2 nights, £250 each. Must do: parkrun and go-karting.", '2027-06-12', 'Sat'), ("Stag do for Jack in Birmingham, 10 of us, June 2027, 2 nights, £250 each. Must do: parkrun and go-karting.", '2027-06-13', 'gone')):
            g = G(p, br, date=d0, lock=False); D = g.E("__t.DAYS().map((d, i) => [String(d[0]), __t.dayItems(i).map(([k, it]) => [__t.daySched(i)[k] || '', it.n])])"); pr = [(d[0], x[0]) for d in D for x in d[1] if 'parkrun' in x[1].lower()]
            ok(all(d == 'Saturday' and t == '09:00' for d, t in pr) and (days != 'Sat' or len(pr) == 1) and (days != 'gone' or not pr), f"9: {br[60:100]} from {d0}: parkrun {pr or 'taken out'} (want {days})"); W(g, '9'); g.close()

    if want('10'):
        LUM = """(() => { const L = c => { const v = c.match(/[\\d.]+/g).slice(0, 3).map(x => { x = x / 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; }; const b = document.querySelector('div.sheet .chip.on'); const s = b.querySelector('.s'), bg = L(getComputedStyle(b).backgroundColor), fg = L(getComputedStyle(s).color); const r = b.getBoundingClientRect(), t = b.querySelector('b').getBoundingClientRect(), u = document.createRange(); u.selectNodeContents(s); const sr = u.getBoundingClientRect(); return {c: (Math.max(bg, fg) + .05) / (Math.min(bg, fg) + .05), l: Math.min(t.left, sr.left) - r.left, rad: parseFloat(getComputedStyle(b).borderRadius)}; })()"""
        for w, h in ((320, 640), (360, 800), (390, 844)):
            g = G(p, w=w, h=h); g.send('askdep'); a = g.fr()[1]; g.dep(a); g.sheet('dropQ', a)
            for v in ('keep', 'back'):
                g.tapS(f'[data-act="dropKeep"][data-arg="{v}"]'); r = g.E(LUM); ok(r['c'] >= 4.5 and r['l'] >= 14 and r['rad'] <= 20, f"10 ({w}, {v}): the chosen answer's second line is {r['c']:.1f} to 1, {r['l']:.0f} px from a {r['rad']:.0f} px corner")
            g.close()

    if want('11'):
        g = G(p, "Stag do for Leo in Nottingham, 2 of us, May 2027, 2 nights, £400 each. Go-karting.", prem=None)
        for l, t in (('Home', g.tab('home')), ('Group', g.tab('group')), ("How it's worked out", g.sheet('moneyHow')), ('Money', g.tab('money')), ('To do', str(g.todos())), ('Bookings', g.go('bookings'))):
            hit = [x for x in t.split('\n') if re.search(r'everyone for|their deposit|£[\d.]+ deposit|two parts|ask for the balance|Balance, by|Deposit, by', x, re.I)]; ok(not hit, f"11: two people, {l} doesn't talk about collecting deposits ({hit[:3]})")
        g.sheet('payDet'); g.page.fill('#pdName', 'S Baker'); g.page.fill('#pdSort', '112233'); g.page.fill('#pdAcct', '12345678'); g.tapS('[data-act="pdSave"]'); ok(g.S() == '', f"11: saving payment details doesn't open the deposit message ({J(g.S())[:80]})")
        W(g, '11'); g.close()

    if want('12'):
        g = G(p); me = g.last(); g.send('askdep'); g.dep(*g.fr()); g.send('balance'); g.bal(*g.fr()); k = next(x for x in g.items() if x[0] not in ('stay', 'tapas')); s0 = g.share(); g.sheet('pedit', k[0]); g.page.locator('div.sheet [data-act="removeItem"]').first.click(); g.page.wait_for_timeout(200); g.tapS('[data-act="impactGo"]'); bk = round(s0 - g.share(), 2)
        bad = re.compile(r'came in (lower|under)', re.I)
        for l, t in (('friend Money', g.friend(me, 'money')), ('friend Home', g.tab('home'))): ok(not bad.search(t), f"12: {l} doesn't call it costs coming in lower ({[x for x in t.split(chr(10)) if bad.search(x)]})")
        g.org(); g.after(); s = g.go('settle'); ok(not bad.search(s) and f'£{bk:.2f}' in s, f"12: Settle up: £{bk} back each, not 'costs came in' ({J(s)[:200]})"); z = g.pays(me)[0]; ok(not bad.search(str(z['how'])), f"12: nor in how it's worked out ({z['how']})"); h = g.friend(me, 'home'); ok(not bad.search(h), "12: nor the friend's Home after the trip"); g.org()
        # a real saving on top keeps its own name, and the two add up
        k2 = g.items()[0]; g.book(k2[0], round(k2[2] * g.E("__t.C().going") - 70, 2)); z = [h for x in g.pays(me) for h in x['how']]; ok(any(bad.search(h[0]) and near(h[1], 10, .02) for h in z) and any(not bad.search(h[0]) and near(h[1], bk, .02) for h in z), f"12: £10 from a cheaper booking and £{bk} from the plan changing, each named ({z})"); W(g, '12'); g.close()

    if want('13'):
        g = G(p); me = g.last(); g.send('askdep'); g.dep(*g.fr()); g.send('balance'); g.bal(*g.fr()); k = g.items()[0]; g.book(k[0], round(k[2] * g.E("__t.C().going") - 70, 2)); g.trip(); b = g.go('bills'); g.after()
        t = [x for x in g.todos() if x[0].startswith('Pay ')]; only = [z for z in g.pays() if z['from'] == 'SB' and all('money back' in h[0].lower() for h in z['how'])]
        for z in only: nm = g.E(f"__t.PN('{z['to']}')"); x = [y for y in t if y[0].startswith(f'Pay {nm} ')]; ok(x and 'bill' not in x[0][1].lower() and 'money back' in x[0][1].lower(), f"13: only money back to {nm}: To do says so ({x})")
        ok(only, "13: there's someone who only gets money back"); g.close()
        g = G(p, SMALL); g.send('askdep'); g.dep(*g.fr()); g.send('balance'); g.bal(*g.fr()); g.sheet('kittyset'); g.tapS('[data-act="kittySave"]'); f = g.fr()[0]; amt = g.E("__t.st.kitty.amt"); g.E(f"(() => {{ __t.st.kFirst = {{'{f}': 'ok'}}; __t.st.kSp = [{{id:'a', i:'moon', t:'Round', when:'Sat', e:{amt * 3}, who:['{f}']}}]; __t.render(); }})()"); g.trip(); g.after()
        x = [y for y in g.todos() if 'still owes you' in y[0]]; ok(x and 'Bills' not in x[0][1] and 'kitty' in x[0][1].lower(), f"13: owes only the kitty: To do says the kitty ({x})"); W(g, '13'); g.close()

    if want('14'):
        g = G(p, HEN.replace('May', 'January'), date='2027-01-22', prem='dep'); ok('deposit' not in g.gpay and 'with their payment' in g.gpay, f"14: a one-payment trip's Google Play sheet says 'with their payment' ({J(g.gpay)[-220:]})"); g.close()
        g = G(p, prem='dep'); ok('with their deposit' in g.gpay, "14: two parts still says 'with their deposit'"); g.close()

    if want('15'):
        for paid in (True, False):
            g = G(p); me = g.last(); g.send('askdep'); g.dep(*g.fr()); g.send('balance'); g.bal(*g.fr()); L = g.items(); n = g.E("__t.C().going")
            for j, (k, nm, px) in enumerate(L if paid else L[:1]): g.book(k, round(px * n + (300 if j == 0 else 0), 2))
            tx = {'message': g.E("__t.remindMsg('extra')"), 'Money': g.tab('money'), 'To do': str(g.todos()), 'friend': g.friend(me, 'money')}; g.org(); r = re.compile(r'before (you|I) pay the suppliers|pays the suppliers after', re.I)
            for l, t in tx.items(): ok(bool(r.search(t)) == (not paid), f"15: suppliers {'all paid' if paid else 'still to pay'}, {l}: {[x for x in t.split(chr(10)) if 'supplier' in x][:2]}")
            W(g, '15'); g.close()

    if want('16'):
        g = G(p, SMALL); f = g.fr(); g.send('askdep'); g.dep(*f); g.send('balance'); g.bal(*f); g.sheet('kittyset'); g.tapS('[data-act="kittySave"]'); g.E(f"(() => {{ __t.st.kFirst = {{'{f[0]}': 'ok', '{f[1]}': 'ok', '{f[2]}': 'said'}}; __t.render(); }})()"); g.trip()
        g.go('kitty'); ok('−£0' not in g.V(), f"16: an empty kitty doesn't say −£0 ({[x for x in g.V().split(chr(10)) if '£0' in x]})")
        g.E("__t.ACT.kNew()"); g.page.wait_for_timeout(150); g.page.fill('#kAmt', '40'); g.page.wait_for_timeout(200); t = g.S(); m = re.search(r'£([\d.]+) each from (\d+)', t); g.tapS('[data-act="kSave"]'); sh = g.E(f"__t.kShare('{f[0]}')"); ok(m and near(float(m.group(1)), sh) and int(m.group(2)) == 4, f"16: Log a spend says what it logs: £{sh} each from 4 ({m and m.group(0)})"); g.close()
        g = G(p); me = g.last(); g.send('askdep'); v = g.friend(me, 'money'); ok('Or pay by bank transfer' not in v and 'Pay by bank transfer' in v, f"16: only bank details: 'Pay by bank transfer', no 'Or' ({[x for x in v.split(chr(10)) if 'bank transfer' in x]})"); g.org()
        g.dep(*g.fr()); g.book('tapas', 300); g.sheet('pedit', 'tapas'); g.page.locator('div.sheet [data-act="removeItem"]').first.click(); g.page.wait_for_timeout(200); g.tapS('[data-act="impactGo"]'); ok('until it comes back' in g.sheet('moneyHow'), "16: before the organiser says, 'until it comes back'"); g.sheet('outBack', 'o1'); g.page.fill('#outAmt', '100'); g.tapS('[data-act="outBack"][data-arg$="|amt"]'); t = g.sheet('moneyHow'); ok('until it comes back' not in t and '£200' in t, f"16: after part comes back, the rest is just what wasn't given back ({[x for x in t.split(chr(10)) if '£200' in x]})"); g.x()
        g.send('balance'); g.bal(*g.fr()[:2]); g.E("(() => { __t.st.nowD = __t.dueOff() + 3; __t.render(); })()"); x = [y for y in g.todos() if re.search('balance', y[0], re.I)]; ok(x and 'Was due' in x[0][1], f"16: late balances are on To do ({x})"); W(g, '16'); g.close()

    if want('web'):
        g = G(p); me = g.last(); g.send('askdep'); g.dep(*g.fr()); k = g.items()[0]; g.book(k[0], round(k[2] * g.E("__t.C().going") - 100, 2)); g.E("(__t.st.credit = 'kitty', __t.st.creditSeen = true, __t.render())"); g.page.wait_for_timeout(150); c = g.E("__t.invitePublic().cost"); d, b = g.E("__t.depAmtOf('" + me + "')"), g.E("__t.balOf ? __t.balOf() : null"); m = g.E("__t.moneyPublic ? __t.moneyPublic() : null")
        ok(b and near(c['deposit'] + c['rest'], d + b, .02) and near(c['rest'], b, .02) and near(c.get('kitty') or 0, round(d + b - g.share(), 2), .02), f"web: the friends' page is sent £{b} as the rest, with the kitty part named ({c}; share £{g.share()})"); g.close()

print('\nALL PASSED' if not FAILS else f"\n{len(FAILS)} FAILED:\n" + '\n'.join(FAILS)); sys.exit(1 if FAILS else 0)
