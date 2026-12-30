"""The money review of 28 Dec ("claude/Money review - 28 Dec, checked.md"): each confirmed fault, reproduced, with the expected
figure worked out here from the prices going in (Samuel, 29 Dec 08:10: "Reproduce each one before fixing it, and add a test that
would have caught it"). His answers: (a) costs go up after people have paid: each is asked for the extra before the trip, on their
Money tab and in reminders, due before the organiser pays the suppliers; (b) someone drops out after paying a deposit: the organiser
chooses each time whether it's kept towards the booked costs or given back, and friends are told before they pay that the organiser decides."""
import re, sys
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
money = lambda x: float(str(x).replace('£', '').replace(',', '').replace('−', '-'))
near = lambda a, b, t=0.011: abs(a - b) <= t
ONLY = set(sys.argv[1:])
def want(n): return not ONLY or n in ONLY

def cost(E, delta):
    """Change the first booking by delta pounds in all (booked and paid at that price)."""
    E(f"(() => {{ const [k, it] = __t.bkItems()[0]; __t.setBk(k, 'paid', {{e: (it.p + {delta} / __t.C().going) / __t.FXr()}}); __t.render(); }})()")

def locked(E, one=False):
    E("__t.ACT.timeTo(4)")
    if one:
        E("(() => { __t.st.nowD = __t.tripOff() - 30; __t.st.depAskD = __t.st.nowD; __t.st.oneP = true; __t.st.depAsked = true; __t.st.dep = {}; __t.st.depAmt = {}; __t.render(); })()")
    else:
        E("(() => { __t.st.dep = {}; __t.st.depAmt = {}; __t.render(); })()")


CARD = """(t => { const c = [...document.querySelectorAll('.rsc')].find(x => (x.querySelector('.rsk') || {}).textContent === t); if (!c) return null;
 const v = el => { const s = el.textContent.replace(/[£,]/g, '').replace('−', '-').replace('+', ''); return parseFloat(s); };
 const rows = [...c.querySelectorAll('.rsr')]; const tots = rows.filter(r => r.classList.contains('tot')).map(r => [r.children[0].textContent, v(r.querySelector('.v'))]);
 let sum = 0; const out = []; for (const r of rows) { if (r.classList.contains('tot')) break; const x = v(r.querySelector('.v')); sum += x; out.push([r.children[0].textContent, x]); }
 return {sum: Math.round(sum * 100) / 100, tots, rows: out}; })"""
def card(E, t): return E(CARD + f"({t!r})")

with sync_playwright() as p:
    b, page, errs = new_page(p, w=360, h=800); E = page.evaluate
    V = lambda: page.inner_text('#view')

    if want('1'):
        # ---- fault 1: costs go up after people have paid in full
        locked(E)
        E("(() => { __t.st.depAsked = true; __t.st.balReq = true; __t.payIds().forEach(i => { __t.st.dep[i] = 'paid'; __t.setBal(i, 'paid'); }); __t.render(); })()")
        old = E("__t.share()"); pay = E("__t.payIds().length")
        cost(E, 300)
        new = E("__t.share()"); exp = round(new - old, 2)
        ok(near(new - old, 300 / pay, 0.02), f"1: the share rose by £300 ÷ {pay} paying ({old} → {new})")
        ids = E("__t.payIds().filter(i => i !== 'SB')")
        xs = [E(f"__t.extraOf('{i}')") for i in ids]
        ok(all(near(x, exp) for x in xs), f"1: each person who paid in full owes the difference, £{exp} ({set(xs)})")
        E("__t.tabTo('money')"); page.wait_for_timeout(200); v = V()
        m = re.search(r'Extra: costs went up\s+£([\d,]+(?:\.\d\d)?)\s+(\d+) people · due ([^,]+), before you pay the suppliers', v)
        ok(m and near(money(m.group(1)), round(exp * len(ids), 2), 0.02) and int(m.group(2)) == len(ids), f"1: Collect the money has 'Extra: costs went up', £{round(exp * len(ids), 2)} from {len(ids)} people ({m and m.groups()})")
        due = m and m.group(3)
        ok(any('Costs went up: ask for the extra' in t[1] for t in E("__t.todos()")), "1: To do: 'Costs went up: ask for the extra'")
        E("__t.sheet('remindFree', 'extra')"); page.wait_for_timeout(150); t = page.inner_text('div.sheet')
        ok(f'everyone’s share is now £{new:,.2f}' in t and f'£{exp:.2f} more each' in t and 'before I pay the suppliers' in t and 'EXTRA' in t, f"1: the message asks for £{exp} more each, before the suppliers are paid ({t[60:260]!r})")
        E("__t.ACT.copyRemind && 0"); E("__t.st.sheet = null; __t.render()")
        # the friend's side
        E("__t.ACT.pTimeTo(3)"); me = E("__t.me()")
        E("(() => { __t.st.depAsked = true; __t.st.balReq = true; __t.payIds().forEach(i => { __t.st.dep[i] = 'paid'; __t.setBal(i, 'paid'); }); __t.render(); })()")
        o2 = E("__t.share()"); cost(E, 300); n2 = E("__t.share()"); x2 = round(n2 - o2, 2)
        E("__t.tabTo('home')"); page.wait_for_timeout(200); h = V()
        ok(f'Pay the extra: £{x2:.2f}' in h and 'Nothing to do right now' not in h, f"1: the friend's Home says 'Pay the extra: £{x2:.2f}'")
        E("__t.tabTo('money')"); page.wait_for_timeout(200); mv = V()
        ok('EXTRA: COSTS WENT UP' in mv and f'£{x2:.2f}' in mv and 'Pay with Monzo' in mv, "1: the friend's Money tab has the extra with Pay buttons")
        page.click('#pDue [data-sheet="paidQ"]'); page.wait_for_timeout(150); page.click('[data-act="paidDay"][data-arg="today"]'); page.wait_for_timeout(80); page.click('[data-act="paidYes"]'); page.wait_for_timeout(200)
        ok('Waiting for' in page.inner_text('#pDue') and near(E(f"__t.xSaidOf('{me}')"), x2), "1: 'I've paid this' on the extra waits for the organiser")
        E(f"__t.ACT.okPay('{me}')")
        ok(near(E(f"__t.paidOf('{me}')"), n2) and E(f"__t.extraOf('{me}')") == 0, f"1: once confirmed, they've paid the new share, £{n2}")
        # one payment, under 6 weeks away
        locked(E, one=True); ok(E("__t.onePay()"), "1: the trip is under 6 weeks away (one payment)")
        ids = E("__t.payIds()"); four = ids[:4]
        E(f"(() => {{ {four!r}.forEach(i => {{ __t.st.dep[i] = 'paid'; }}); __t.render(); }})()")
        o3 = E("__t.share()"); cost(E, 300); n3 = E("__t.share()")
        E("__t.tabTo('money')"); page.wait_for_timeout(200); v = V()
        pm = re.search(r'Paid to you so far\s+£([\d,]+(?:\.\d\d)?)', v)
        ok(pm and near(money(pm.group(1)), round(3 * o3, 2), 0.02), f"1: '4 paid' counts what they paid, £{round(3 * o3, 2)}, not today's share ({pm and pm.group(1)})")
        ok(all(near(E(f"__t.extraOf('{i}')"), round(n3 - o3, 2)) for i in four[1:]), f"1: one payment: each who paid owes £{round(n3 - o3, 2)} more")

    if want('2'):
        # ---- fault 2: one payment, costs come in lower, people who paid get the difference back
        locked(E, one=True); ids = E("__t.payIds()"); four = ids[:4]
        E(f"(() => {{ {four!r}.forEach(i => {{ __t.st.dep[i] = 'paid'; }}); __t.render(); }})()")
        o = E("__t.share()"); cost(E, -150); n = E("__t.share()"); bk = round(o - n, 2)
        ok(n < o, f"2: costs came in lower ({o} → {n})")
        E("__t.tabTo('money')"); page.wait_for_timeout(200); v = V()
        pm = re.search(r'Paid to you so far\s+£([\d,]+(?:\.\d\d)?)', v)
        ok(pm and near(money(pm.group(1)), round(3 * o, 2), 0.02), f"2: '4 paid' is what they paid, £{round(3 * o, 2)} ({pm and pm.group(1)})")
        backs = {i: E(f"__t.backOf('{i}')") for i in four[1:]}
        lines = {i: [h for z in E("__t.PAYS()") for h in z['how'] if z['from'] == 'SB' and z['to'] == i and 'money back' in h[0]] for i in four[1:]}
        ok(all(near(v, bk) for v in backs.values()) and all(len(l) == 1 and near(l[0][1], bk) for l in lines.values()), f"2: each of the 3 friends who paid gets £{bk} back in Settle up ({backs}, {lines})")

    if want('5'):
        # ---- fault 5: Premium split: the saving is the same with or without Premium
        for split in (False, True):
            locked(E); E(f"(() => {{ __t.st.split = {str(split).lower()}; __t.st.feeWhen = 'dep'; __t.render(); }})()")
            pay = E("__t.payIds().length"); ls = E("__t.lockedShare()"); fee = E("__t.fee()")
            cost(E, -150)
            sv = E("__t.saving()")
            ok(near(sv, 150 / pay, 0.011), f"5: Premium split {split}: the saving is £150 ÷ {pay} = £{150 / pay:.2f} ({sv}, fee {fee})")
            E("__t.tabTo('money')"); page.wait_for_timeout(200); v = V()
            m = re.search(r'£([\d.]+) less each than the £([\d,.]+) when you locked', v)
            ok(m and near(money(m.group(1)), sv) and near(money(m.group(2)) - money(m.group(1)), E("__t.share()")), f"5: Premium split {split}: '£{sv} less each than the £{ls}', which less the saving is the share now ({m and m.groups()})")
            k0 = E("__t.kIn()"); E("(__t.st.credit = 'kitty', __t.st.creditSeen = true, __t.render())"); ki = round(E("__t.kIn()") - k0, 2)
            ok(near(ki, sv * pay, 0.05), f"5: Premium split {split}: into the kitty: £{sv * pay:.2f} goes in ({ki})")

    if want('6'):
        # ---- fault 6: one payment, into the kitty: the one payment is the share plus the kitty part, so the kitty holds only what was collected
        locked(E, one=True); cost(E, -150); k0 = E("__t.kIn()"); E("(__t.st.credit = 'kitty', __t.st.creditSeen = true, __t.render())")
        sv = E("__t.saving()"); n = E("__t.share()"); one_ = E("__t.depOf()")
        ok(near(one_, n + sv), f"6: into the kitty, the one payment asked is the share £{n} plus £{sv} for the kitty ({one_})")
        E("(() => { __t.payIds().forEach(i => { __t.st.dep[i] = 'paid'; }); __t.render(); })()")
        pay = E("__t.payIds().length")
        ki = round(E("__t.kIn()") - k0, 2); ok(near(ki, sv * pay, 0.05), f"6: the kitty holds what was collected for it, £{sv * pay:.2f} ({ki})")
        E("__t.tabTo('money')"); page.wait_for_timeout(200); v6 = V()
        ok('still to pay' not in v6 and 'paid over the share' in v6, f"6, 16: once all have paid, the kitty line doesn't say 'still to pay' ({[l for l in v6.split(chr(10)) if 'Into the kitty' in l][:1]})")
        E("__t.tabTo('money')"); page.wait_for_timeout(200); v = V()
        ok('still to pay the balance' not in v and not any('Request the balance' in t[1] for t in E("__t.todos()")), "6: no 'balance' wording on a one-payment trip")

    if want('3'):
        # ---- fault 3: someone who never paid the deposit is asked for the deposit and the balance
        locked(E); ids = E("__t.payIds()"); matt = ids[5]
        E(f"(() => {{ __t.st.depAsked = true; __t.payIds().forEach(i => {{ if (i !== '{matt}') __t.st.dep[i] = 'paid'; }}); __t.st.balReq = true; __t.st.mSeg = 'bal'; __t.render(); }})()")
        d, bl = E("__t.depOf()"), E("__t.balOf()"); nm = E(f"__t.PN('{matt}')")
        E("__t.tabTo('money')"); page.wait_for_timeout(200); v = V()
        E(f"__t.sheet('person', '{matt}')"); page.wait_for_timeout(150); t = page.inner_text('.sheet'); ok(f'({E("__t.G2(__t.depOf())")})' in t and f'({E("__t.G2(__t.balOf())")})' in t and 'Paid' not in t, f"3: {nm}'s page has the deposit and the balance to pay"); E("__t.st.sheet = null; __t.render()")
        tot = re.search(r'Still to come in\s+£([\d,]+(?:\.\d\d)?)', v); others = len(ids) - 2  # everyone but SB and Matt still owes the balance
        ok(tot and near(money(tot.group(1)), others * bl + d + bl, 0.02), f"3: Still to come in counts his deposit: £{others * bl + d + bl:.2f} ({tot and tot.group(1)})")
        E(f"__t.sheet('remindFree', 'p:{matt}')"); page.wait_for_timeout(150); t = page.inner_text('div.sheet')
        ok(f'deposit (£{d:g}) and balance (£{bl:.2f}), £{d + bl:.2f} in all' in t.replace(',', '') or f'£{d + bl:,.2f} in all' in t, f"3: his reminder asks for the deposit and the balance ({t[60:230]!r})")
        E("__t.st.sheet = null; __t.render()")

    if want('4'):
        # ---- fault 4 (Samuel, 29 Dec, b): take someone off after locking (kept or given back), or add someone
        for keep in (True, False):
            locked(E); ids = E("__t.payIds()"); dan = ids[2]; nm = E(f"__t.PN('{dan}')")
            E("(() => { __t.bkItems().forEach(([k, it]) => __t.setBk(k, 'paid', {e: it.p / __t.FXr()})); __t.render(); })()")  # only what's booked stays in the price (29 Dec re-test, 3)
            E(f"(() => {{ __t.st.depAsked = true; __t.st.dep['{dan}'] = 'paid'; __t.render(); }})()")
            s0, P, G, d = E("__t.share()"), E("__t.C().pay"), E("__t.C().going"), E(f"__t.claimOf('{dan}')")
            E("__t.tabTo('group')"); page.wait_for_timeout(150)
            E(f"__t.sheet('person', '{dan}')"); page.wait_for_timeout(150)
            ok(f'Take {nm} off the trip' in page.inner_text('div.sheet'), f"4: {nm}'s sheet has 'Take {nm} off the trip'")
            page.click('div.sheet [data-sheet="dropQ"]'); page.wait_for_timeout(150); q = page.inner_text('div.sheet')
            ok(f'{nm} has paid £{d:g}' in q.replace('.00', '') and 'Keep it towards the bookings' in q and f'Give it back to {nm}' in q, f"4: it asks what happens to the £{d:g} he paid ({q[:160]!r})")
            ok(page.locator('div.sheet [data-act="dropDo"][disabled]').count() == 1, "4: nothing happens until the organiser chooses")
            page.click(f'div.sheet [data-act="dropKeep"][data-arg="{"keep" if keep else "back"}"]'); page.wait_for_timeout(100); page.click('div.sheet [data-act="dropDo"]'); page.wait_for_timeout(200)
            exp = round((s0 * P - (d if keep else 0)) / (P - 1), 2)
            ok(E("__t.C().pay") == P - 1 and E("__t.C().going") == G - 1 and near(E("__t.share()"), exp, 0.02), f"4: {'kept' if keep else 'given back'}: {G - 1} going, {P - 1} paying, share £{exp} ({E('__t.share()')})")
            rows = [h for z in E("__t.PAYS()") if z['to'] == dan for h in z['how'] if 'taken off the trip' in h[0]]
            ok((not rows) if keep else (len(rows) == 1 and near(rows[0][1], d)), f"4: {'nothing to give back' if keep else f'£{d:g} back to {nm} in Settle up'} ({rows})")
            if not keep: ok(any(f'Give {nm} back £{d:g}' in t[1] for t in E("__t.todos()")), f"4: To do: 'Give {nm} back £{d:g}'")
        # add someone not on the list
        out = E("__t.ppl().map(p => p[0]).filter(i => !__t.goingIds().includes(i) && !__t.isHon(i))")
        if out:
            alf = out[0]; an = E(f"__t.PN('{alf}')"); s1, P1, G1 = E("__t.share()"), E("__t.C().pay"), E("__t.C().going")
            E("__t.tabTo('group')"); page.wait_for_timeout(150)
            page.click('#view [data-act="gSeg2"][data-arg="out"]'); page.wait_for_timeout(150)
            ok(page.locator(f'#view [data-sheet="addQ"][data-arg="{alf}"]').count() == 1, f"4: {an}, not on the list, can be added from Group")
            page.click(f'#view [data-sheet="addQ"][data-arg="{alf}"]'); page.wait_for_timeout(150); page.click('div.sheet [data-act="addDo"]'); page.wait_for_timeout(200)
            ok(E("__t.C().going") == G1 + 1 and E("__t.C().pay") == P1 + 1 and E(f"__t.payIds().includes('{alf}')"), f"4: {an} is going and paying")
            E("__t.st.mSeg = 'dep'; __t.tabTo('money')"); page.wait_for_timeout(150)
            E("(() => { __t.st.gSeg = 'in'; __t.tabTo('group'); })()"); page.wait_for_timeout(150); ok(an in page.inner_text('[data-paytable]'), f"4: {an} is in Group's table of who's paid")
        else:
            ok(False, "4: the sample has someone not on the list")
        # friends are told before paying that the organiser decides
        E("__t.ACT.pTimeTo(2)"); E("__t.st.depAsked = true; __t.tabTo('money')"); page.wait_for_timeout(200)
        ok('If you drop out after paying' in V() and 'decides whether it stays towards what’s booked or comes back to you' in V(), "4 (b): the friend's deposit card says the organiser decides if they drop out")
        locked(E); E("__t.sheet('remindFree', 'askdep')"); page.wait_for_timeout(150)
        ok('If you drop out after paying, I decide' in page.inner_text('div.sheet'), "4 (b): so does the deposit message")
        E("__t.st.sheet = null; __t.render()")

    if want('8'):
        # ---- fault 8: a second bill keeps the first
        E("__t.ACT.timeTo(6)"); ids = E("__t.goingIds()"); four = ['SB'] + [i for i in ids if i != 'SB' and not E(f"__t.isHon('{i}')")][:3]
        E(f"(() => {{ __t.st.ab = {{amt:80, dup:false, dupOk:false, typed:true, t:'Breakfast rolls', who:'choose', sel:{four!r}, split:'Equally', honour:false}}; __t.go('addbill'); }})()"); page.wait_for_timeout(300)
        tap(page, '#abAdd', wait=400)
        E(f"(() => {{ __t.st.ab = {{amt:120, dup:false, dupOk:false, typed:true, t:'Curry', who:'choose', sel:{four!r}, split:'Equally', honour:false}}; __t.go('addbill'); }})()"); page.wait_for_timeout(300)
        tap(page, '#view [data-act="abSplit"][data-arg="Shares"]', wait=300); tap(page, '#abAdd', wait=400)
        bills = E("(__t.st.extraBills || []).map(x => x.t)")
        ok(bills == ['Breakfast rolls', 'Curry'], f"8: both bills are kept ({bills})")
        rolls = sum(h[1] for z in E("__t.PAYS()") for h in z['how'] if h[0].startswith('Breakfast rolls'))
        ok(near(rolls, 60), f"8: £60 is still owed for the rolls ({rolls})")
        E("__t.tabTo('bills')"); page.wait_for_timeout(200); v = V()
        ok('Breakfast rolls' in v and 'Curry' in v, "8: Bills lists both")

    if want('7'):
        # ---- fault 7: trip money never paid is owed in Settle up after the trip
        E("__t.ACT.timeTo(7)"); ids = E("__t.payIds()"); m7 = ids[5]; nm7 = E(f"__t.PN('{m7}')")
        E(f"(() => {{ delete __t.st.dep['{m7}']; __t.setBal('{m7}', undefined); __t.render(); }})()")
        t7 = E(f"__t.targetOf('{m7}')")
        lines = [h for z in E("__t.PAYS()") if z['from'] == m7 and z['to'] == 'SB' for h in z['how'] if h[0] == 'Trip money not paid yet']
        ok(len(lines) == 1 and near(lines[0][1], t7), f"7: {nm7}, who never paid, owes his £{t7} share in Settle up ({lines})")
        ok(any(f'{nm7} still owes £{t7:,.2f} for the trip' in t[1] for t in E("__t.todos()")), f"7: To do: '{nm7} still owes £{t7:,.2f} for the trip'")
        E("__t.go('settle')"); page.wait_for_timeout(200)
        ok(re.search(nm7 + r' owes you', V()), f"7: Settle up shows {nm7} owes you")

    if want('9'):
        # ---- fault 9: small groups (5 going): bills settle, the kitty works, no sample bills or spends
        E("__t.ACT.timeTo(6)"); E("(() => { const g = __t.goingIds(); const h = g.filter(i => __t.isHon(i)); const f = g.filter(i => i !== 'SB' && !__t.isHon(i)).slice(0, 3); __t.st.lockedGoing = ['SB', ...h, ...f]; __t.render(); })()")
        ok(E("__t.ROLES()") is None and E("__t.C().going") == 5, f"9: 5 going, so no sample roles ({E('__t.C().going')})")
        pays4 = E("__t.payIds()")
        E(f"(() => {{ __t.st.ab = {{amt:90, dup:false, dupOk:false, typed:true, t:'Dinner', who:'choose', sel:{pays4!r}, split:'Equally', honour:false}}; __t.go('addbill'); }})()"); page.wait_for_timeout(300)
        tap(page, '#abAdd', wait=400)
        owed = round(sum(z['g'] for z in E("__t.PAYS()") if z['to'] == 'SB'), 2)
        ok(near(owed, 67.5), f"9: £90 split 4 ways: £67.50 owed to the organiser ({owed})")
        E("__t.tabTo('kitty')"); page.wait_for_timeout(200)
        ok(page.locator('#view [data-act="kNew"]').count() >= 1, "9: the organiser's kitty has Log a spend")
        ok(E("__t.kSpends().length") == 0, "9: no sample spends in a small group's kitty")
        E("__t.ACT.timeTo && 0"); E("__t.st.stage = 'after'; __t.st.nowD += 4; __t.render()"); E("__t.go('settle')"); page.wait_for_timeout(200)
        ok('All settled' not in V() and 'owes you' in V(), f"9: Settle up isn't 'All settled' ({V()[:120]!r})")
        E("(() => { __t.st.viewAs = 'friend'; __t.st.guest = __t.st.guest || {name:'Raj', slot: __t.payIds()[1], ans:{}, going:true}; __t.render(); })()")

    if want('10'):
        # ---- fault 10: costs came in lower, into the kitty: someone left out of the kitty gets theirs back
        E("__t.ACT.timeTo(6)"); ids = E("__t.payIds()"); kai = ids[6]; kn = E(f"__t.PN('{kai}')")
        E(f"(() => {{ __t.payIds().forEach(i => {{ if (i !== 'SB') __t.setBal(i, undefined); }}); (__t.st.credit = 'kitty', __t.st.creditSeen = true, __t.render()); __t.payIds().forEach(i => {{ if (i !== 'SB') __t.setBal(i, 'paid'); }}); __t.st.kitty.pick = __t.kittyIn().filter(i => i !== '{kai}'); __t.render(); }})()")
        sv = E("__t.saving()"); ok(sv >= 0.5, f"10: costs came in £{sv} lower each, into the kitty")
        ok(E(f"__t.kCredit('{kai}')") == 0 and near(E(f"__t.backOf('{kai}')"), sv), f"10: {kn}, out of the kitty, has nothing in it and £{sv} to come back ({E(f'__t.backOf(\'{kai}\')')})")
        E("__t.st.stage = 'after'; __t.st.nowD += 4; __t.render()")
        lines = [h for z in E("__t.PAYS()") for h in z['how'] if (z['to'] == kai or z['from'] == kai) and 'money back' in h[0]]
        ok(len(lines) == 1 and near(lines[0][1], sv), f"10: after the trip {kn} gets £{sv} back in Settle up ({lines})")

    if want('11'):
        # ---- fault 11: someone taken out of the kitty isn't asked to put in, and spends split without them
        E("__t.ACT.timeTo(6)"); r = E("__t.ROLES()"); ol = r['ollie']; on = E(f"__t.PN('{ol}')")
        E(f"(() => {{ __t.st.kitty.pick = __t.kittyIn().concat(__t.kittyPending()).filter(i => i !== '{ol}'); __t.st.kSp = [...(__t.st.kSp || []), {{id:'t70', i:'moon', t:'Round', when:'Sat 22:00', e:70, who:null}}]; __t.render(); }})()")
        ok(E("__t.kittyPending()") == [] and not E(f"__t.kittyIn().includes('{ol}')"), f"11: {on}, taken out, isn't in the kitty or waiting to be confirmed")
        n = len(E("__t.kittyIn()")); share70 = E(f"__t.kShare(__t.kittyIn()[0])") - E(f"(() => {{ const sv = __t.st.kSp; __t.st.kSp = sv.filter(x => x.id !== 't70'); const v = __t.kShare(__t.kittyIn()[0]); __t.st.kSp = sv; return v; }})()")
        ok(near(share70, 70 / n), f"11: the £70 round splits {n} ways, £{70 / n:.2f} each ({share70:.2f})")
        tot = round(sum(E(f"__t.kBal('{i}')") for i in E("__t.kittyIn()")), 2); left = round(E("__t.kIn()") - E("__t.kSpent()"), 2)
        ok(near(tot, left, 0.05), f"11: the balances add up to what's left in the kitty (£{tot} and £{left})")
        E("__t.ACT.pTimeTo(4)"); me = E("__t.me()")
        E(f"(() => {{ __t.st.kitty.pick = __t.kittyIn().concat(__t.kittyPending()).filter(i => i !== '{me}'); __t.st.pKitty = false; __t.render(); }})()")
        ok(not any('in the kitty' in t[1] for t in E("__t.pTodos()")), f"11: the friend taken out isn't asked to put in ({[t[1] for t in E('__t.pTodos()')]})")


    if want('12'):
        # ---- fault 12: the friend's Your share card adds up, whatever happened to costs
        def chk(lbl):
            E("__t.tabTo('money')"); page.wait_for_timeout(200); c = card(E, 'Your share'); sh = E("__t.share()")
            ok(c and near(c['sum'], sh, 0.02) and near(c['tots'][0][1], sh, 0.02), f"12 ({lbl}): the rows add up to the share £{sh} ({c and c['rows']}, {c and c['tots']})")
        E("__t.ACT.pTimeTo(3)"); me = E("__t.me()")
        E(f"(() => {{ __t.st.dep['{me}'] = 'paid'; __t.render(); }})()"); chk('deposit paid')
        E(f"(() => {{ __t.st.balReq = true; __t.setBal('{me}', 'paid'); __t.render(); }})()"); cost(E, 300); chk('paid in full, then costs up')
        E("__t.ACT.pTimeTo(3)"); E(f"(() => {{ __t.st.dep['{me}'] = 'paid'; __t.st.balReq = true; __t.setBal('{me}', 'paid'); __t.render(); }})()"); cost(E, -300); chk('paid in full, then costs down, back to them')
        E("__t.ACT.pTimeTo(3)"); E(f"(() => {{ __t.st.dep['{me}'] = 'paid'; __t.ACT.credit && (__t.st.credit = 'kitty', __t.st.creditSeen = true, __t.render()); __t.render(); }})()"); cost(E, -300); chk('deposit paid, costs down, into the kitty')
        E("__t.ACT.pTimeTo(3)"); E(f"(() => {{ __t.st.dep['{me}'] = 'said'; __t.render(); }})()"); chk('deposit said paid')

    if want('13'):
        # ---- fault 13: How it's worked out compares the budget with flights in, so the flights are in the sum
        E("__t.ACT.timeTo(3)"); E("(() => { __t.st.flights = 180; __t.st.flFor = __t.flTrip(); __t.st.flPicked = true; __t.render(); })()")
        fa = E("__t.flAdded()"); ok(fa, "13: flights are added (a trip abroad)")
        for sh in ['share', 'lockHow', 'moneyHow']:
            E(f"__t.sheet('{sh}')"); page.wait_for_timeout(150); t = page.inner_text('div.sheet')
            c = card(E, '1 · What each person pays'); s0 = E("__t.share()") if sh != 'lockHow' else E("(() => { const sv = __t.st.lockedGoing; __t.st.lockedGoing = __t.goingFor(__t.st.date); const v = __t.share(); __t.st.lockedGoing = sv; return v; })()"); fl = E("__t.flPart()")
            wf = c and [x for x in c['tots'] if x[0] == 'With flights']
            if sh == 'lockHow': J1 = re.search(r'Each pays\s+£([\d,.]+)', t); ok(J1 and near(money(J1.group(1)), s0, 0.02) and re.search(r'Flights, each books their own\s+(?:about )?£180', t), f"13 (lockHow): what each pays, with the flights as their own line ({t[-260:]!r})"); continue
            ok(wf and near(wf[0][1], round(s0 + fl, 2), 0.02) and 'Flights, each person books their own' in t, f"13 ({sh}): a flights line and 'With flights' £{s0 + fl:.2f} under the share ({c and c['tots']})")
            E("__t.st.sheet = null; __t.render()")
        E("__t.st.flights = 0; __t.render()"); E("__t.sheet('share')"); page.wait_for_timeout(150)
        ok('With flights' not in page.inner_text('div.sheet'), "13: no flights line without flights")
        E("__t.st.sheet = null; __t.render()")

    if want('14'):
        # ---- fault 14: Home's price says when it includes flights
        E("__t.ACT.timeTo(3)"); E("(() => { __t.st.flights = 180; __t.st.flFor = __t.flTrip(); __t.st.flPicked = true; __t.render(); })()")
        hp = E("__t.homePx()"); ok('plus flights, about £' in hp, f"14 (B330.3): before locking, Home's price has flights beside it ({hp!r})")
        E("__t.ACT.timeTo(4)"); E("(() => { __t.st.flights = 180; __t.st.flFor = __t.flTrip(); __t.st.flPicked = true; __t.render(); })()")
        hp = E("__t.homePx()"); al = E("__t.share() + __t.flPart()")
        ok('plus flights, about £' in hp and f'£{al:,.2f}' not in hp, f"14 (B330.3): after locking too, never £{al:,.2f} in one ({hp!r})")
        E("__t.st.flights = 0; __t.render()"); hp = E("__t.homePx()"); ok('plus flights' in hp and 'about £' not in hp.split('plus flights')[1], f"14 (B330.3): no price yet: plus flights ({hp!r})")

    if want('15'):
        # ---- fault 15: outside the sample, the kitty counts only money that's in, names nobody wrongly, and top-ups only when there are any
        E("__t.ACT.timeTo(6)"); E("(() => { const g = __t.goingIds(); const h = g.filter(i => __t.isHon(i)); const f = g.filter(i => i !== 'SB' && !__t.isHon(i)).slice(0, 3); __t.st.lockedGoing = ['SB', ...h, ...f]; __t.st.kittySet = true; __t.st.kitty = {keeper:'SB', amt:40, pick: __t.payIds().slice()}; __t.st.kFirst = {}; __t.st.credit = 'bal'; __t.st.kTop = null; __t.render(); })()")
        noR = E("!__t.ROLES()")
        if noR:
            ids = E("__t.payIds()"); a = ids[1]; kp0 = E("__t.kIn()")
            ok(E("__t.kittyIn()") == ['SB'] and near(kp0, 40), f"15: only the keeper's £40 is in before anyone pays ({E('__t.kittyIn()')}, £{kp0})")
            ok(set(E("__t.kittyNotIn()")) == set(ids) - {'SB'}, "15: everyone else is named as not having put in yet")
            E(f"__t.st.kFirst = {{'{a}': 'said'}}; __t.render()")
            ok(E("__t.kittyPending()") == [a] and a not in E("__t.kittyIn()") and a not in E("__t.kittyNotIn()"), f"15: someone who says they've put in waits to be confirmed, and isn't named as not having put in")
            td = E("__t.todos()"); ok(any(f'act:kFirstOk:{a}' in str(t) for t in td), f"15: To do: confirm their kitty money ({[t for t in td if 'kitty' in str(t)][:2]})")
            E(f"__t.ACT.kFirstOk('{a}')"); ok(a in E("__t.kittyIn()") and near(E("__t.kIn()"), 80), f"15: confirmed, it counts (£{E('__t.kIn()')})")
            E("__t.tabTo('kitty')"); page.wait_for_timeout(200); v = V()
            ok('Top-ups' not in v and 'with top-ups' not in v and re.search(r'Put in \(2 × .40\)', v), f"15: 'Put in (2 × £40)' and no 'top-ups' when nobody has topped up ({v[:300]!r})")
        else:
            ok(False, "15: could not set up a group without sample roles")
        # the sample: Ollie's money waits to be confirmed and isn't counted
        E("__t.ACT.timeTo(6)"); r = E("__t.ROLES()"); E("__t.st.okOllie = false; __t.render()")
        ok(r['ollie'] not in E("__t.kittyIn()") and r['ollie'] in E("__t.kittyPending()"), "15: the sample's money to confirm isn't counted yet")
        E("__t.tabTo('kitty')"); page.wait_for_timeout(200); v = V()
        ok('with top-ups' not in v, "15: the sample kitty doesn't say 'with top-ups' unless someone topped up")

    if want('21'):
        # ---- fault 21: Lock's two sheets price the people who said yes, as Lock does
        E("__t.ACT.timeTo(3)"); E("(() => { const d = __t.st.date || (__t.st.dates || [])[0]; __t.st.screen = 'home'; __t.render(); })()")
        le = E("__t.lockEach()"); all_ = E("Math.round(__t.share() + __t.flPart())"); ok(True, f"21: Lock's price £{le}, if everyone comes £{all_}")
        E("__t.sheet('lockHow')"); page.wait_for_timeout(150); t = page.inner_text('div.sheet'); c = re.search(r'Each pays\s+£([\d,.]+)', t); E("__t.st.sheet = null; __t.render()")
        yes = E("(() => { const sv = __t.st.lockedGoing; __t.st.lockedGoing = __t.goingFor(__t.st.date); const v = __t.share(); __t.st.lockedGoing = sv; return v; })()")
        ok(c and near(money(c.group(1)), yes, 0.02), f"21: Lock's How it's worked out shows £{yes:.2f}, the price for those who said yes ({c and c.group(1)})")
        E("__t.sheet('lockMeans')"); page.wait_for_timeout(150); t = page.inner_text('div.sheet'); E("__t.st.sheet = null; __t.render()")
        dep = E("(() => { const sv = __t.st.lockedGoing; __t.st.lockedGoing = __t.goingFor(__t.st.date); const v = __t.DEPT(); __t.st.lockedGoing = sv; return v; })()")
        ok(f'about {dep} each' in t, f"21: What locking means gives the deposit for those who said yes, {dep} ({t[200:400]!r})")

    if want('17'):
        # ---- fault 17: someone who owes the kitty isn't told it's "kitty money left over"; the friend isn't told it's what they get back
        E("__t.ACT.timeTo(6)"); E("(() => { __t.st.kSp = [...(__t.st.kSp || []), {id:'t9', i:'moon', t:'Big night', when:'Sat 23:00', e:2500, who:null}]; __t.st.kittyEnd = 'back'; __t.st.stage = 'after'; __t.st.nowD += 4; __t.render(); })()")
        rows = [z for z in E("__t.PAYS()") if any('more than' in h[0] for h in z['how'])]
        fors = [E(f"__t.payFor(__t.PAYS().find(z => z.id === {z['id']!r}))") for z in rows]
        ok(rows and all('more spent from the kitty' in x and 'left over' not in x for x in fors), f"17: owing the kitty says 'more spent from the kitty than was put in' ({fors[:2]})")
        E("__t.ACT.pTimeTo(5)"); E("(() => { __t.st.kSp = [...(__t.st.kSp || []), {id:'t9', i:'moon', t:'Big night', when:'Sat 23:00', e:2500, who:null}]; __t.st.kittyEnd = 'back'; __t.render(); })()")
        kb = E("__t.kBal(__t.me())"); E("__t.tabTo('kitty')"); page.wait_for_timeout(200); v = V()
        ok(kb < 0 and 'what you owe the kitty' in v and 'This is what you get back' not in v, f"17: the friend whose kitty balance is £{kb} is told it's what they owe")

    if want('18'):
        # ---- fault 18: money back and Premium aren't called bills
        E("__t.ACT.timeTo(6)"); E("(() => { __t.st.depAsked = true; __t.st.balReq = true; __t.payIds().forEach(i => { __t.st.dep[i] = 'paid'; __t.setBal(i, 'paid'); }); __t.render(); })()")
        cost(E, -300); E("__t.st.stage = 'after'; __t.st.nowD += 4; __t.render()")
        w = E("__t.owedWhy()"); ok('for Costs came in' not in w, f"18: the organiser's 'owed' line doesn't call money back a bill ({w!r})")
        E("__t.ACT.pTimeTo(5)"); E("(() => { __t.st.depAsked = true; __t.st.balReq = true; __t.payIds().forEach(i => { __t.st.dep[i] = 'paid'; __t.setBal(i, 'paid'); }); __t.render(); })()")
        cost(E, -60); E("__t.st.screen = 'phome'; __t.render()"); page.wait_for_timeout(200)
        nx = E("(() => { const c = document.querySelector('[data-settlenext]'); return c ? c.innerText : ''; })()")
        bills = E("(() => __t.PAYS().filter(p => p.from === __t.me() && __t.setl(p.id) === 'open').flatMap(p => p.how.map(h => [h[0], p.from === __t.me() ? h[1] : -h[1]])).filter(h => __t.howKind(h[0]) === 'bills').reduce((a, h) => a + h[1], 0))()")
        m = re.search(r'Your bills on the trip\s+£([\d,.]+)', nx)
        ok(nx and (m and near(money(m.group(1)), round(bills, 2), 0.02)) or (not m and abs(bills) < 0.01), f"18: the friend's 'Your bills on the trip' is only bills, £{bills:.2f} ({nx[:220]!r})")
        ok('Money back: costs came in lower' in nx, "18: money back has its own line")

    if want('20'):
        # ---- fault 20: a one-payment trip never says deposit or balance to anyone
        locked(E, one=True); ids = E("__t.payIds()"); a, b2, c2 = ids[1], ids[2], ids[3]
        E(f"(() => {{ __t.st.dep['{a}'] = 'paid'; __t.st.dep['{b2}'] = 'said'; __t.render(); }})()")
        ok(E("__t.onePay()"), "20: one payment")
        W = re.compile(r'deposit|balance', re.I); seen = {}
        def see(k, t): 
            hits = [l for l in t.split('\n') if W.search(l)]
            if hits: seen[k] = hits[:2]
        for t in ('home', 'group', 'money'): E(f"__t.tabTo('{t}')"); page.wait_for_timeout(150); see(t, V())
        for i in (a, b2, c2): E(f"__t.sheet('person', '{i}')"); page.wait_for_timeout(80); see('person ' + i, page.inner_text('div.sheet'))
        for sh in ('depOrg', 'balWhy', 'depWhy', 'moneyHow', 'lockHow', 'lockMeans', 'share'): E(f"__t.sheet('{sh}')"); page.wait_for_timeout(80); see(sh, page.inner_text('div.sheet'))
        E("__t.st.sheet = null; __t.render()")
        for m in ('askdep', 'deposit', 'balrem', 'p:' + c2): see('message ' + m, E(f"__t.remindMsg('{m}')"))
        see('to do', '\n'.join(t[1] + ' ' + str(t[2]) for t in E("__t.todos()") if t[0] == 'money' or t[0] == 'bell'))
        for state in ('', 'said', 'paid'):
            E("__t.ACT.pTimeTo(2)"); E(f"(() => {{ __t.st.nowD = __t.tripOff() - 30; __t.st.depAskD = __t.st.nowD; __t.st.oneP = true; __t.st.depAsked = true; __t.st.depAmt = {{}}; if ('{state}') __t.st.dep[__t.me()] = '{state}'; else delete __t.st.dep[__t.me()]; __t.render(); }})()")
            for t in ('home', 'money'): E(f"__t.tabTo('{t}')"); page.wait_for_timeout(120); see(f'friend {state} {t}', V())
            E("__t.go('pcost')"); page.wait_for_timeout(120); see(f'friend {state} costs', V())
        ok(not seen, f"20: no 'deposit' or 'balance' on any screen, sheet or message ({seen})")

    if want('22'):
        E("__t.ACT.timeTo(4)"); E("(() => { __t.st.pass = false; __t.go('premium'); __t.sheet('gpay'); })()"); page.wait_for_timeout(120)
        page.click('div.sheet [data-act="premYes"]'); page.wait_for_timeout(200)
        ok(page.locator('div.sheet [data-act="premYes"]').count() == 0 and E("__t.st.pass") is True, "22: buying Premium closes the payment sheet")

    if want('23'):
        for w, uk in (('Leeds', True), ('Majorca', False)):
            E("__t.ACT.pTimeTo(3)"); E(f"(() => {{ __t.st.d.where = '{w}'; __t.st.d.uk = {str(uk).lower()}; __t.st.flights = 0; __t.st.noFl = false; __t.go('pcost'); }})()"); page.wait_for_timeout(150); v = V()
            ok(('Skyscanner' in v) == (not uk) and ('Plus your travel' in v) == uk, f"23: {w}: {'no flights card' if uk else 'the flights card'} on Your costs")

    if want('26'):
        locked(E); i = E("__t.payIds()[2]"); sh = E("__t.share()"); E(f"__t.sheet('person', '{i}')"); page.wait_for_timeout(100); t = page.inner_text('div.sheet')
        ok(f'£{sh:.2f}'.replace('.00', '') in t and 'About' not in t, f"26: the person's sheet has the exact £{sh} once locked"); E("__t.st.sheet = null; __t.render()")
        E("__t.ACT.pTimeTo(2)"); sh = E("__t.share()"); E("__t.go('pcost')"); page.wait_for_timeout(120); v = V().split('Plus your')[0]
        ok(f'£{sh:.2f}'.replace('.00', '') in v and 'About' not in v, f"26: so does the friend's Your costs (£{sh})")

    if want('27'):
        locked(E); E("(() => { __t.st.depAsked = true; __t.st.depAskD = __t.st.nowD; __t.st.nowD = __t.depDueOff() + 3; __t.render(); })()"); due = E("__t.fmtOff ? __t.fmtOff(__t.depDueOff()) : ''"); ids = E("__t.payIds()")
        E("__t.tabTo('money')"); page.wait_for_timeout(150); v = V()
        ok('· WAS DUE' in v and E("(() => { __t.tabTo('group'); return [...document.querySelectorAll('[data-paytable] .pill')].filter(x => getComputedStyle(x).color === 'rgb(180, 35, 24)').length; })()") == len(ids) - 1, f"27: each of the {len(ids) - 1} who haven't paid is marked late, in red")
        for m in ('deposit', 'p:' + ids[3]): t = E(f"__t.remindMsg('{m}')"); ok(' was due ' in t and ' is due ' not in t, f"27: the reminder three days after says 'was due' ({t[:150]!r})")
        E("__t.st.nowD = __t.depDueOff(); __t.render()"); ok('Late ·' not in V() and ' is due ' in E("__t.remindMsg('deposit')"), "27: on the day itself nobody is late")

    if want('28'):
        locked(E); cost(E, -150); E("__t.tabTo('money')"); page.wait_for_timeout(120); ok('Where should it go?' in V(), "28: it asks where the saving goes")
        for k, w in (('bal', 'You took it off everyone’s balance'), ('kitty', 'You put it in the kitty')):
            E(f"__t.ACT.credit('{k}')"); page.wait_for_timeout(100); ok('Where should it go?' not in V() and w in V(), f"28: once chosen it says so ({w})")

    if want('29'):
        for k in (4, 5):
            E(f"__t.ACT.timeTo({k})"); bad = []
            for i in E("__t.payIds()"): 
                E(f"__t.sheet('person', '{i}')"); page.wait_for_timeout(40); t = page.inner_text('div.sheet'); bad += [t] if re.search(r'(Bills|Settle up): pays', t) else []
            ok(not bad, f"29: no bills on anyone's sheet before the trip (stage {k})")
        E("__t.st.sheet = null; __t.render()"); E("__t.ACT.timeTo(6)")
        n = 0
        for i in E("__t.payIds()"): E(f"__t.sheet('person', '{i}')"); page.wait_for_timeout(40); n += bool(re.search(r'(Bills|Settle up): pays', page.inner_text('div.sheet')))
        ok(n > 0, "29: they show once the trip starts"); E("__t.st.sheet = null; __t.render()")

    if want('30'):
        E("__t.ACT.pTimeTo(3)"); me = E("__t.me()"); E(f"(() => {{ __t.st.dep['{me}'] = 'said'; __t.setBal('{me}', undefined); __t.st.balReq = true; __t.render(); }})()"); bl = E("__t.balOf()")
        E("__t.tabTo('home')"); page.wait_for_timeout(120); h = V(); E("__t.tabTo('money')"); page.wait_for_timeout(120); v = V()
        ok(f'Pay the balance: £{bl:.2f}' in h and 'REMAINING BALANCE' in v and 'Pay with Monzo' in page.inner_text('#pDue') and f'£{bl:.2f}' in page.inner_text('#pDue'), f"30: with the deposit waiting to be confirmed, the £{bl} balance can be paid on the Money tab")
        ok('Waiting for' in page.inner_text('#pDueW'), "30: the deposit still shows as waiting")
        page.click('#pDue [data-sheet="paidQ"]'); page.wait_for_timeout(120); page.click('[data-act="paidDay"][data-arg="today"]'); page.wait_for_timeout(80); page.click('[data-act="paidYes"]'); page.wait_for_timeout(150)
        ok(E(f"__t.st.bal['{me}']") == 'said' and E(f"__t.st.dep['{me}']") == 'said' and page.locator('#view .paybtn').count() == 0, "30: then both wait, with nothing left to pay")

    if want('31'):
        locked(E, one=True); E("(() => { __t.payIds().forEach(i => { __t.st.dep[i] = 'paid'; }); __t.render(); })()"); old = E("__t.share()"); n = len(E("__t.payIds()")); cost(E, -150); new = E("__t.share()")
        E("__t.tabTo('money')"); page.wait_for_timeout(120); v = V()
        ok(f'£{old:.2f} each · {n} of {n} paid' in v and f'£{new:.2f} each · {n} of {n}' not in v, f"31: '£{old} each · {n} of {n} paid' is what they paid, not today's £{new}")
        E(f"(() => {{ __t.st.depAmt = {{}}; delete __t.st.dep[__t.payIds()[3]]; __t.st.depAmt = Object.fromEntries(__t.payIds().filter(i => __t.st.dep[i]).map(i => [i, {old}])); __t.render(); }})()"); page.wait_for_timeout(100)
        ok(f'£{new:.2f} for anyone still to pay · {n - 1} of {n} paid' in V(), f"31: when amounts differ, £{new} is only for anyone still to pay")

    if want('32'):
        locked(E); E("__t.st.d.name = 'Ellie and Marcus'")
        for what in ('DEP', 'BAL', 'SHARE', 'EXTRA', 'KITTY', 'BILLS'):
            tail = E(f"__t.refMk('{what}', 'X')")[2:]; refs = {w: E(f"__t.refMk('{what}', '{w}')") for w in ('George', 'Al', 'Christopher', 'Bartholomew')}
            ok(all(len(r) <= 18 and r.endswith(' ' + tail) and r.count(' ') == 2 for r in refs.values()), f"32: {what}: every reference ends the same and fits 18 characters ({refs})")
        t = E("__t.remindMsg('askdep')"); ok(re.search(r'your first name[^,]*, then DEP ELLIE\b', t), f"32: the group message's reference matches each friend's own ({t[-170:]!r})")

    # ======== part 2 of the review (29 Dec): N1 to N6. Samuel, 29 Dec 09:06: N1 keep it until refunded; N2 fixed at locking
    if want('n1'):
        for back in ('none', 'part', 'all'):
            locked(E); pay = E("__t.payIds().length"); k, nm = E("(() => { const [k, it] = __t.bkItems().find(([k, it]) => k !== 'stay' && it.i === 'fork') || __t.bkItems()[1]; return [k, it.n]; })()")
            E(f"(() => {{ const it = __t.item('{k}'); __t.st.bkInfo = {{['{k}']: {{n: it.n0 || it.n, tot: 200, paid: true, by: 'SB'}}}}; __t.setBk('{k}', 'paid', {{e: 1, paidD: __t.st.nowD}}); __t.render(); }})()")
            s0 = E("__t.share()"); sv0 = E("__t.saving()"); po = sum(o[1] for o in E("__t.outs()"))
            E(f"__t.ACT.removeItem('{k}')"); page.wait_for_timeout(150); t = page.inner_text('div.sheet')
            ok('You’ve already paid £200 for' in t and 'with a deposit paid' not in t, f"N1: the warning says £200 is already paid ({t[:60]!r})")
            page.click('div.sheet [data-act="impactGo"]'); page.wait_for_timeout(200)
            ok(near(E("__t.share()"), s0, 0.02) and near(sum(o[1] for o in E("__t.outs()")), po), f"N1: taken out of the plan, the £200 stays in the share (£{s0} → £{E('__t.share()')}) and in Paid to suppliers")
            ok(not any(x[1]['n'] == nm for x in E("__t.bkItems()")) and any('Get your £200 back from' in t[1] for t in E("__t.todos()")), "N1: it's off the plan, with a to-do to get the money back")
            c = card(E, 'x'); E("__t.sheet('moneyHow')"); page.wait_for_timeout(100); c = card(E, '1 · What each person pays')
            ok(c and any('taken out of the plan' in r[0] for r in c['rows']) and near(c['sum'], E("__t.share()"), 0.02), f"N1: How it's worked out has the line and adds up ({c and c['rows'][-3:]})")
            oid = E("__t.outLostL()[0].id"); E(f"__t.sheet('outBack', '{oid}')"); page.wait_for_timeout(100)
            if back == 'part': page.fill('#outAmt', '140')
            page.click(f'div.sheet [data-act="outBack"][data-arg="{oid}|{dict(none="none", part="amt", all="all")[back]}"]'); page.wait_for_timeout(150)
            got = dict(none=0, part=140, all=200)[back]
            ok(near(E("__t.share()"), s0 - got / pay, 0.02) and near(sum(o[1] for o in E("__t.outs()")), po - got), f"N1: £{got} came back: the share is £{s0} less £{got} ÷ {pay} ({E('__t.share()')})")
            ok(near(E("__t.saving()"), sv0, 0.02) and not any('Get your £200' in t[1] for t in E("__t.todos()")), f"N1: money back isn't added to 'costs came in lower' (£{sv0} before, £{E('__t.saving()')} now), and the to-do is done")

    if want('n2'):
        E("__t.ACT.timeTo(3)"); E("(() => { __t.st.nowD = __t.tripOff() - 45; __t.render(); })()"); E("__t.ACT.lock('free')"); d0, b0 = E("__t.depOf()"), E("__t.balOf()")
        ok(not E("__t.onePay()") and d0 < E("__t.share()"), f"N2: locked 45 days before: a £{d0} deposit, then £{b0}")
        for wait in (5, 20, 35):
            E(f"(() => {{ __t.st.nowD = __t.tripOff() - 45 + {wait}; __t.render(); }})()"); t = E("__t.remindMsg('askdep')")
            ok(not E("__t.onePay()") and near(E("__t.depOf()"), d0) and f'Your deposit is £{d0:g}' in t.replace('.00', '') and 'one payment' not in t, f"N2: asked {wait} days later, it's still the £{d0} deposit")
            now, dd, bd, tr = E("[__t.st.nowD, __t.depDueOff(), __t.dueOff(), __t.tripOff()]"); ok(now < dd < bd < tr, f"N2: the deposit, then the balance, both before the trip ({dd - now} and {bd - now} days on, trip in {tr - now})")
        E("__t.ACT.timeTo(3)"); E("(() => { __t.st.nowD = __t.tripOff() - 30; __t.render(); })()"); E("__t.ACT.lock('free')"); ok(E("__t.onePay()") and near(E("__t.depOf()"), E("__t.share()")), "N2: locked 30 days before: one payment")

    if want('n3'):
        E("__t.ACT.timeTo(4)"); E("(() => { const h = __t.goingIds().filter(i => __t.isHon(i)); __t.st.lockedGoing = ['SB', ...h]; __t.st.split = false; __t.st.pass = false; __t.st.depAsked = false; __t.st.dep = {}; __t.render(); })()")
        ok(E("__t.payIds()") == ['SB'], "N3: two going, the organiser paying")
        td = [t[1] for t in E("__t.todos()")]; ok(not any(re.search('deposit|balance|How people pay|how people pay', x) for x in td if 'pay the deposit' not in x), f"N3: To do asks nobody for money ({td})")
        s0 = E("__t.share()"); E("__t.ACT.split()"); ok(not E("__t.st.split") and near(E("__t.share()"), s0), "N3: Premium can't be split with nobody")
        E("__t.st.split = true; __t.render()"); ok(near(E("__t.share()"), s0), "N3: an old save with the split on doesn't add £9.99 to the cost"); E("__t.st.split = false")

    if want('n4'):
        for case, w in (('none asked', 'dep'), ('deposits in', 'bal'), ('balances asked', 'settle')):
            locked(E); E("(() => { __t.st.pass = false; __t.st.split = false; __t.st.depAsked = false; __t.st.balReq = false; __t.render(); })()"); ids = E("__t.payIds()")
            if case != 'none asked': E(f"(() => {{ __t.st.depAsked = true; {ids[1:5]!r}.forEach(i => {{ __t.st.dep[i] = 'paid'; }}); __t.st.balReq = {str(case == 'balances asked').lower()}; __t.render(); }})()")
            s0, d0 = E("__t.share()"), E("__t.depOf()"); f = E("Math.ceil(999 / __t.payIds().length) / 100"); paid0 = [E(f"__t.paidOf('{i}')") for i in ids[1:5]]
            E("__t.sheet('upgrade')"); page.wait_for_timeout(100); page.click('div.sheet [data-act="upSplit"]'); page.wait_for_timeout(100)
            ok(f'Everyone pays you back £{f:.2f}' in page.inner_text('div.sheet'), f"N4 ({case}): the upgrade sheet offers the split, £{f} each")
            page.click('div.sheet [data-act="upgrade"]'); page.wait_for_timeout(150)
            ok(E("__t.st.pass && __t.st.split") and E("__t.st.feeWhen") == w, f"N4 ({case}): bought and split, paid back with {w}")
            ok(near(E("__t.share()"), s0 + (0 if w == 'settle' else f)) and near(E("__t.depOf()"), d0 + (f if w == 'dep' else 0)) and [E(f"__t.paidOf('{i}')") for i in ids[1:5]] == paid0 and not any(E(f"__t.extraOf('{i}')") for i in ids), f"N4 ({case}): share and deposit right, nobody's payments change and nobody owes an extra")
        locked(E); E("(() => { __t.st.pass = false; __t.st.split = false; __t.render(); })()"); s0 = E("__t.share()"); E("__t.sheet('upgrade')"); page.wait_for_timeout(80); page.click('div.sheet [data-act="upgrade"]'); page.wait_for_timeout(100); ok(E("__t.st.pass") and not E("__t.st.split") and near(E("__t.share()"), s0), "N4: without the switch, only the organiser pays")

    if want('n5'):
        locked(E); ids = E("__t.payIds()"); three = ids[1:4]; k, nm, p = E("(() => { const [k, it] = __t.bkItems().find(([k, it]) => k !== 'stay' && ['bolt','sun','star','spark'].includes(it.i)); return [k, it.n, it.p]; })()")
        E(f"(() => {{ __t.st.depAsked = true; __t.st.balReq = true; {three!r}.forEach(i => {{ __t.st.dep[i] = 'paid'; __t.setBal(i, 'paid'); }}); __t.st.dep['{ids[4]}'] = 'paid'; __t.render(); }})()"); s0 = E("__t.share()"); b0 = E("__t.balOf()")
        E(f"__t.ACT.removeItem('{k}')"); page.wait_for_timeout(120); page.click('div.sheet [data-act="impactGo"]'); page.wait_for_timeout(200); s1 = E("__t.share()"); cut = round(s0 - s1, 2)
        ok(cut > 1, f"N5: {nm} is out: £{s0} → £{s1}"); E("__t.tabTo('money')"); page.wait_for_timeout(150); v = V()
        ok(E("__t.saving()") < 0.02 and 'Costs came in under the plan' not in v, "N5: taking something out isn't called costs coming in lower")
        ok(all(near(E(f"__t.backOf('{i}')"), cut) for i in three) and near(E("__t.balOf()"), b0 - cut), f"N5: the three who paid get £{cut} back and the balance drops by it")
        E("__t.sheet('depOrg')"); page.wait_for_timeout(100); ok(f'{nm} (taken out since)' in page.inner_text('div.sheet'), "N5: the deposit's workings say it was taken out since"); E("__t.st.sheet = null; __t.render()")
        cost(E, -80); ok(near(E("__t.saving()"), 80 / len(ids), 0.02), f"N5: a cheaper booking after that is still a saving, £80 ÷ {len(ids)} ({E('__t.saving()')})")
        E("(__t.st.credit = 'kitty', __t.st.creditSeen = true, __t.render())"); ok(all(near(E(f"__t.kCredit('{i}')"), E("__t.saving()"), 0.02) and near(E(f"__t.backOf('{i}')"), cut, 0.02) for i in three), "N5: into the kitty takes only the saving; the rest still comes back")

    if want('n6'):
        for sp in (False, True):
            locked(E); E(f"(() => {{ __t.st.split = {str(sp).lower()}; __t.st.feeWhen = 'dep'; __t.render(); }})()")
            for d in (0, -137):
                if d: cost(E, d)
                c = E("__t.invitePublic().cost"); ok(near(c['deposit'], E("__t.depOf()")) and near(c['weekend'], E("__t.share()")) and near(c['deposit'] + c['rest'], c['weekend']) and c['exact'], f"N6 (split {sp}, {d}): the friends' page gets £{c['deposit']} + £{c['rest']} = £{c['weekend']}")
        E("__t.ACT.timeTo(3)"); c = E("__t.invitePublic().cost"); ok(not c['exact'] and all(float(c[k]).is_integer() for k in ('each', 'weekend', 'deposit', 'rest')), "N6: before locking, whole pounds")

    if want('b311'):
        for br, w, full in (("Sten do for Ellie and Marcus in San Antonio, Ibiza, 12 of us, September", 'San Antonio', 'San Antonio, Ibiza'), ("Stag for Tom in San Antonio in Ibiza, 9 of us, June", 'San Antonio', 'San Antonio, Ibiza'), ("Stag for Tom in Magaluf, 10 of us, June", 'Magaluf', 'Magaluf, Majorca'), ("Hen in Ibiza, 9 of us, July", 'Ibiza', 'Ibiza'), ("Stag in San Antonio, Texas, 10 of us in June", 'San Antonio', 'San Antonio'), ("Stag for Tom in Leeds, 8 of us, May", 'Leeds', 'Leeds')):
            o = E("b => { const o = __t.parse(b); __t.st.d = Object.assign({}, __t.st.d, {country: null, whereIn: null, whereInFor: null, whereFound: null}, o); return [o.where, __t.whereNm(), __t.doPoster(), __t.chipVals('where')[0]]; }", br)
            ok(o[0] == w and o[1] == full and full.lower() in o[2].lower() and o[3].startswith(full), f"B311: {br[:44]!r}: Where and the poster say {full!r} ({o[1]}, {o[3]})")
        ok(E("(() => { __t.st.d = Object.assign({}, __t.st.d, {where: 'San Antonio', country: 'Spain', whereIn: null}); return __t.whereNm(); })()") == 'San Antonio, Ibiza', "B311: San Antonio, Spain is in Ibiza")

    if want('srv'):
        # ---- the real friends' page: the amount asked travels with the claim, and extras and money back reach each person
        E("__t.ACT.timeTo(5)"); R1 = '11111111-1111-1111-1111-111111111111'
        E("""(() => { const st = __t.st; st.members = [{id: '11111111-1111-1111-1111-111111111111', name: 'Raj', rsvp: 'yes', answers: {}}]; st.payDet = {SB: {name: 'S Baker', sort: '00-00-00', acct: '00000000', links: {}}};
          delete st.dep.RK; __t.setBal('RK', undefined); st.depAsked = true; st.balReq = true; st.payNo = {}; st.memClaim = {}; st.credit = 'bal'; __t.render(); })()""")
        d, bl, s0 = E("__t.depOf()"), E("__t.balOf()"), E("__t.share()")
        cost(E, 300)  # costs go up between paying and the organiser's phone hearing about it
        E(f"(() => {{ __t.st.members[0].answers = {{paid: {{dep: {{on: 'Mon', at: 'a1', amt: {d}}}, bal: {{on: 'Mon', at: 'a2', amt: {bl}}}}}}}; __t.render(); }})()")
        ok(near(E("__t.claimOf('RK')"), d + bl), f"srv: his claim is what he was asked for, £{d + bl:.2f}, not today's figure ({E('__t.claimOf(\'RK\')')})")
        E("__t.ACT.okPay('RK')"); E("__t.ACT.okPay('RK')"); x = round(E("__t.share()") - d - bl, 2); m = E("__t.moneyPublic()")
        ok(x > 1 and near(m['mine'][R1]['x'], x) and near(m['mine'][R1]['dep'], d) and near(m['mine'][R1]['bal'], bl) and m['x']['due'], f"srv: his page gets what he paid and the £{x} extra ({m['mine']})")
        E(f"(() => {{ __t.st.members[0].answers.paid.x = {{on: 'Tue', at: 'a3', amt: {x}}}; __t.render(); }})()"); ok(near(E("__t.xSaidOf('RK')"), x), "srv: 'I've paid' for the extra waits for the organiser")
        E("__t.ACT.okPay('RK')"); E("__t.render()"); m = E("__t.moneyPublic()")
        ok(E("__t.xSaidOf('RK')") == 0 and near(E("__t.paidOf('RK')"), E("__t.share()")) and m['conf'][R1]['x'] == 'ok:a3' and near(m['mine'][R1]['xPaid'], x), f"srv: confirmed once, and the same claim doesn't come back ({m['conf']})")
        cost(E, -200); m = E("__t.moneyPublic()"); ok(near(m['mine'][R1].get('back', 0), E("__t.backOf('RK')")) and m['mine'][R1]['back'] > 1, f"srv: costs down again: what's coming back shows on his page ({m['mine']})")
        E("__t.st.members = []; __t.render()")

    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
