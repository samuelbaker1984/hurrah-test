from h import *
from check_trip_real_29dec import opened
class P(T):
    """keeps every pound: paid[n] = money each friend has really handed over (to you, or to a supplier), sup = what you've really paid out"""
    def start(s): s.cash = {n: Fr(0) for n in s.nm}; s.orgout = Fr(0); s.log = []; s.head = {}; s.gone = {}; s.unc = {}; s.D = {}; s.c.kept = Fr(0); s.keptby = {}
    def L(s, x): s.log.append(x)
    def reprice(s):  # the plan's own price each for what isn't fixed yet (an input), never a sum
        new = {k: p_ for k, _, p_ in s.plan()}
        for k, p_ in new.items():
            if k in s.c.i and k not in s.c.tot and abs(p_ - s.c.i[k]) > Fr(1, 1000): s.note(f"{s.it.get(k)}: plan price each {m(s.c.i[k])} → {m(p_)}"); s.c.i[k] = p_
            if k not in s.c.i and k not in s.c.out: s.c.i[k] = p_; s.it[k] = k; s.note(f"new in the plan: {k} {m(p_)}")
        for k in list(s.c.i):
            if k not in new: s.note(f"left the plan: {s.it.get(k)}"); s.c.i.pop(k)
    def check(s, w):
        s.reprice(); s.eq(s.E('__t.share()'), s.c.base(), f"{w}: each person's share"); t = s.g.tab('money'); s.see(f"{w}: Money", t, s.c.base(), 'the share'); h_ = s.g.sheet('moneyHow'); s.see(f"{w}: How it’s worked out", h_, s.c.base(), 'the share'); s.g.x()
    def mark(s, n, which):  # you tick a payment that's in your bank
        i = s.slot(n); s.g.sheet('person', i); q = s.pg.locator('div.sheet [data-act="' + ('markDep' if which == 'dep' else 'markBal') + '"]')
        if not q.count(): s.g.x(); return False
        amt = Fr(str(s.E(f"__t.{'depOf' if which == 'dep' else 'balOf'}()"))).limit_denominator(100); q.first.click(); s.pg.wait_for_timeout(150); s.cash[n] += amt; s.L(f"{n} paid {which} {m(amt)}"); return True
    def webpay(s, n):  # the friend pays from the live friends' page, taps “I've paid this”, and you confirm it
        ctx, pg, me = s.web(n); pg.reload(); pg.wait_for_timeout(900); v = pg.inner_text('#app'); q = pg.locator('[data-act="paidQ"]')
        if not q.count(): ctx.close(); return None
        amt = Fr(figs(v)[0], 100); k = q.first.get_attribute('data-k'); (s.see('The web page, “everyone’s share is now”', ' '.join(re.findall(r'share is now £[\d,.]+\d', v)), s.c.base(), 'the new share') if k == 'x' else None); q.first.click(); pg.wait_for_timeout(200); pg.locator('[data-act="paidDay"]').first.click(); pg.wait_for_timeout(100); pg.click('[data-act="paidYes"]'); pg.wait_for_timeout(700)
        if pg.errs: s.bad('web page error ' + pg.errs[0][:150])
        ctx.close(); s.pull(); i = s.slot(n); s.g.sheet('person', i); b = s.pg.locator('div.sheet [data-act="okPay"]')
        if not b.count(): s.bad(f"{n} said they paid {m(amt)} ({k}) on the web page; nothing to confirm: {J(s.g.S())[:300]}"); s.g.x(); return None
        b.first.click(); s.pg.wait_for_timeout(200); s.cash[n] += amt; s.L(f"{n} paid {k} {m(amt)} on the web page, confirmed"); s.push(); return k
    def book(s, k, tot, by=None, paid=True):
        s.g.x(); s.E(f"__t.ACT.bkMark('{k}')"); s.pg.wait_for_timeout(150); s.g.tapS(f'[data-act="bkPaidTog"][data-arg="{k}|{1 if paid else 0}"]', 200); s.pg.fill('#bkTot', str(float(tot))); s.pg.wait_for_timeout(80)
        if by: s.pg.select_option('#bkBy', s.slot(by))
        s.g.tapS('[data-act="bkSave"]', 400); s.g.x(); was = s.c.tot.get(k); s.c.tot[k] = Fr(str(tot))
        if paid: 
            if by: s.cash[by] += Fr(str(tot))
            else: s.orgout += Fr(str(tot))
        s.L(f"{s.it[k]} booked for {m(tot)}{' (not paid yet)' if not paid else f', {by} paid' if by else ''}"); s.D[k] = (by, paid, Fr(str(tot)))
    def accept(s, k, e):  # a supplier's reply, accepted: that price each for everyone going then
        s.E("([k, e]) => { const it = __t.item(k); __t.st.bk[k] = {n: it.n0 || it.n, s: 'reply', e, askD: 0, repD: 0}; __t.go('reply', k); }", [k, float(e)]); s.pg.wait_for_timeout(250)
        s.eq(s.E('__t.share()'), s.c.base(), f"{s.it[k]}: a reply not accepted yet changes nothing"); s.E("k => __t.ACT.accept(k)", k); s.pg.wait_for_timeout(300); s.g.tab('home'); s.g.x(); s.head[k] = [Fr(str(e)), len(s.c.going)]; s.c.tot[k] = Fr(str(e)) * len(s.c.going); s.D[k] = (None, None, s.c.tot[k]); s.L(f"{s.it[k]}: reply accepted at {m(e)} each, {m(s.c.tot[k])} in all")
    def drop(s, n, keep=None):
        i = s.slot(n); s.g.sheet('person', i); s.g.tapS('[data-sheet="dropQ"]'); has = s.paidtoorg(n)
        if has > 0:
            if s.pg.locator('div.sheet [data-act="dropKeep"]').count() < 2: s.bad(f"{n} had paid {m(has)}: no kept or given back choice")
            else: s.g.tapS(f'[data-act="dropKeep"][data-arg="{"keep" if keep else "back"}"]')
        q = J(s.g.S()); s.g.tapS('[data-act="dropDo"]'); s.pg.wait_for_timeout(100)
        # what isn't fixed shrinks with the group; what's booked or agreed stays, shared by the rest
        s.c.going.remove(n); s.gone[n] = (keep if has > 0 else None, has)
        if has > 0 and keep: s.c.kept += has; s.keptby[n] = has
        s.L(f"{n} drops out{f', {m(has)} ' + ('kept' if keep else 'given back') if has > 0 else ', had paid nothing'}"); s.check(f"{n} off"); s.see(f"the question when {n} leaves", q, s.c.base(), 'the new share')
    def paidtoorg(s, n): return s.cash[n] - sum((t for by, pd, t in s.D.values() if by == n and pd), Fr(0))
    def add(s, n, new=False):
        if new: s.nm.append(n); s.cash[n] = Fr(0); s.join(n); s.pull()
        s.g.tab('group'); q = s.pg.locator('#view [data-act="gSeg2"][data-arg="out"]'); (q.first.click(), s.pg.wait_for_timeout(150)) if q.count() else None
        b = s.pg.locator('#view [data-sheet="addQ"]', has_text=n)
        if not b.count(): s.bad(f"{n} can't be added from Group: {J(s.g.V())[:300]}"); return False
        b.first.click(); s.pg.wait_for_timeout(200); q = J(s.g.S()); s.g.tapS('[data-act="addDo"]'); s.pg.wait_for_timeout(100); s.c.going.append(n)
        for k, h_ in s.head.items():
            if k in s.c.tot and s.D[k][0:2] == (None, None): h_[1] = max(h_[1], len(s.c.going)); s.c.tot[k] = h_[0] * h_[1]; s.D[k] = (None, None, s.c.tot[k])
        if n in s.gone: s.c.kept -= s.keptby.pop(n, Fr(0)); s.gone.pop(n)
        s.L(f"{n} {'joins' if new else 'comes back'}"); s.check(f"{n} added"); s.see(f"the question when {n} is added", q, s.c.base(), 'the new share'); return True
    def takeout(s, k, back=None):
        by, pd, t = s.D.get(k, (None, None, Fr(0))); s.g.x(); s.E(f"__t.ACT.removeItem('{k}')"); s.pg.wait_for_timeout(250)
        b = s.pg.locator('div.sheet [data-act="impactGo"]'); (b.first.click(), s.pg.wait_for_timeout(300)) if b.count() else None
        s.c.i.pop(k); s.c.tot.pop(k, None)
        if pd: s.c.out[k] = t
        s.L(f"{s.it[k]} taken out{f', {m(t)} already paid' if pd else ''}"); s.check(f"{s.it[k]} taken out")
        if pd and back is not None:
            x = s.E("(__t.st.outLost || []).slice(-1)[0]"); 
            if not x: s.bad('nothing to say what came back'); return
            s.g.sheet('outBack', x['id']); s.pg.fill('#outAmt', str(float(back))); s.g.tapS(f'[data-act="outBack"][data-arg="{x["id"]}|amt"]'); s.c.out[k] = t - Fr(str(back)); (s.cash.__setitem__(by, s.cash[by] - Fr(str(back))) if by else setattr(s, 'orgout', s.orgout - Fr(str(back)))); s.D.pop(k); s.outs = getattr(s, 'outs', []) + [(by, t - Fr(str(back)))]; s.L(f"{m(back)} of it came back"); s.check(f"{m(back)} came back")
    def ask(s): s.g.send('askdep'); s.push()
    def balance(s): s.g.send('balance'); s.push()
    def extras(s, some=1.0):  # anyone asked for more pays it, on the live page
        for n in list(s.nm):
            if n in s.c.going and s.r.random() < some:
                x = s.E("i => __t.extraOf(i)", s.slot(n))
                if x >= .01: s.webpay(n)
    def end(s, part):
        # after the trip: what Settle up says, on a phone opened that day. Everyone must have paid exactly their share
        day = str(datetime.date.fromisoformat(s.date) + datetime.timedelta(days=s.E('__t.nights ? __t.nights() : 0') or s.nights) + datetime.timedelta(days=1)); st = s.E("(() => { const {stack, sheet, ...o} = __t.st; return JSON.stringify(o); })()"); slot = {n: s.slot(n) for n in s.nm}
        pg = opened(s.g, st, day); s.g.page = s.pg = pg; s.E = s.g.E = pg.evaluate; stg = s.E('__t.st.stage'); (stg == 'after' or s.bad(f"on {day} the app is at {stg}"))
        net = {}; rows = s.E("__t.PAYS().filter(z => __t.setl(z.id) !== 'done').map(z => [z.from, z.to, z.g])"); t = s.g.go('settle')
        for a, b, v in rows:
            v = Fr(str(v)).limit_denominator(100); net[a] = net.get(a, Fr(0)) - v; net[b] = net.get(b, Fr(0)) + v
            if 'SB' in (a, b) and not shows(t, v): s.bad(f"Settle up doesn't show {a} → {b} {m(v)}: {J(t)[:400]}")
        F = s.c.final()
        if os.environ.get('HOW'): print(json.dumps(s.E("({k: __t.PAYS().map(z => [z.id, z.from, z.to, z.g, z.how]), s: __t.saving(), sh: __t.share(), kc: __t.payIds().map(i => [i, __t.kCredit(i), __t.backOf(i), __t.paidOf(i)]), lb: __t.lockBase(), dr: __t.st.dropped})"))[:2500])
        for n in s.nm:
            own = s.cash[n] - net.get(slot[n], Fr(0))
            if n in s.c.going:
                if abs(own - F) > Fr(1, 100): s.bad(f"{n} ends up having paid {m(own)}, their share is {m(F)} (handed over {m(s.cash[n])}, Settle up {'gives' if net.get(slot[n], 0) > 0 else 'takes'} {m(abs(net.get(slot[n], Fr(0))))})")
            else:
                w = s.keptby.get(n, Fr(0))
                if abs(own - w) > Fr(1, 100): s.bad(f"{n}, who left, ends up having paid {m(own)}, should be {m(w)}")
        if s.honp:
            for j in range(2 if s.two else 1): pass
        # and you: out of pocket by exactly your own share, once every bill is what it cost
        if all(k in s.c.tot for k in s.c.i) and not s.honp:
            inn = sum((s.paidtoorg2(n) for n in s.nm), Fr(0)); unpaid = sum((t_ for k, (by, pd, t_) in s.D.items() if not pd and k in s.c.i), Fr(0)); prem = Fr(999, 100) if s.prem else 0; you = s.orgout + unpaid + prem - inn - net.get('SB', Fr(0)); want = F if s.prem != 'org' else F + prem; k = len(s.c.payers())
            if abs(you - want) > Fr(k + 1, 100): s.bad(f"you end up having paid {m(you)}, your share is {m(want)}")
        f = s.r.choice([n for n in s.nm if n in s.c.going]); ph = s.phone2(f, day, st); fr = ph.evaluate("me => __t.PAYS().filter(z => __t.setl(z.id) !== 'done' && (z.from === me || z.to === me)).map(z => [z.from, z.to, z.g])", slot[f]); mine = [x for x in rows if slot[f] in x[:2]]
        if sorted(map(str, fr)) != sorted(map(str, mine)): s.bad(f"{f}'s phone says {fr}, yours says {mine}")
        if pg.errs or ph.errs: s.bad('page error after the trip: ' + (pg.errs + ph.errs)[0][:160])
        s.note(' / '.join(s.log)); s.note(f"at the end: {({n: f'{float(s.cash[n]):.2f}{float(-net.get(slot[n], Fr(0))):+.2f}' for n in s.nm})}"); return s.done(part)
    def paidtoorg2(s, n): return s.cash[n] - sum((t for by, pd, t in s.D.values() if by == n and pd), Fr(0)) - sum((x for by, x in getattr(s, 'outs', []) if by == n), Fr(0))
    def phone2(s, n, day, st):
        o = json.loads(st); [o.pop(k, None) for k in ('members', 'extraBills', 'kSp', 'sett', 'shDel', 'payDet', 'honMember', 'dos', 'going')]; me = next(x for x in s.mem if x['name'] == n); d = {'id': s.trip['id'], 'state': o, 'members': s.mem, 'member': me, 'pay': {'name': 'S Baker', 'sort': '11-22-33', 'acct': '12345678', 'links': {}}}
        pg = s.g.b.contexts[0].new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e))); pg.add_init_script(f"window.__hurrahToday = '{day}'"); pg.goto(BASE); pg.wait_for_timeout(400); pg.evaluate("d => { __t.openFriend(d); __t.render(); }", d); pg.wait_for_timeout(200); return pg
def pence(r, x, a, b): return Fr(round(float(x) * r.uniform(a, b) * 100), 100)
def bookall(s, a=.8, b=1.2, only=None):
    for k in [k for k in s.c.book if k in s.c.i and k not in s.c.tot]:
        if only is None or k in only: s.book(k, pence(s.r, s.c.i[k] * len(s.c.going), a, b))
# ten trips, each a different story
def s1(s): s.ask(); [s.mark(n, 'dep') for n in s.nm[:-1]]; bookall(s); s.check('booked'); s.drop(s.nm[0], True); s.balance(); [s.mark(n, 'bal') for n in s.nm[1:-1]]
def s2(s): s.ask(); s.webpay(s.nm[0]); s.mark(s.nm[1], 'dep'); s.drop(s.nm[1], False); s.drop(s.nm[2]); bookall(s); s.balance(); s.webpay(s.nm[0])
def s3(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s, 1, 1.3); s.drop(s.nm[0], True); s.add(s.nm[0]); s.balance(); [s.mark(n, 'bal') for n in s.nm]
def s4(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; k = sorted(s.c.book); [s.accept(x, pence(s.r, s.c.i[x], .8, 1.2)) for x in k[:2]]; bookall(s, only=k[2:]); s.check('two replies accepted'); s.drop(s.nm[1], False); s.add('Gus', True); s.mark('Gus', 'dep'); s.balance(); [s.mark(n, 'bal') for n in s.nm if n in s.c.going]
def s5(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; k = sorted(s.c.book, key=lambda x: -s.c.i[x]); s.book(k[0], pence(s.r, s.c.i[k[0]] * len(s.c.going), .9, 1.1), paid=False); [s.book(x, pence(s.r, s.c.i[x] * len(s.c.going), .9, 1.1), by=s.nm[2]) for x in k[1:2]]; s.drop(s.nm[2], True); s.balance(); [s.mark(n, 'bal') for n in s.nm if n in s.c.going]; bookall(s)
def s6(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; s.balance(); [s.mark(n, 'bal') for n in s.nm]; bookall(s, 1.05, 1.3); s.check('dearer after everyone paid'); s.push(); s.extras(.6); s.drop(s.nm[0], True); s.extras(.5)
def s7(s): s.ask(); [s.mark(n, 'dep') for n in s.nm[1:]]; k = sorted(s.c.book, key=lambda x: -s.c.i[x]); s.book(k[0], pence(s.r, s.c.i[k[0]] * len(s.c.going), .9, 1.1)); s.book(k[1], pence(s.r, s.c.i[k[1]] * len(s.c.going), .9, 1.1), by=s.nm[1]); s.drop(s.nm[0]); s.add('Gus', True); s.webpay('Gus'); bookall(s); s.drop(s.nm[2], True); s.balance(); [s.mark(n, 'bal') for n in s.nm if n in s.c.going]
def s8(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s); s.drop(s.nm[0], True); s.drop(s.nm[1], False); s.add('Gus', True); s.add(s.nm[1]); s.balance(); [s.mark(n, 'bal') for n in s.nm if n in s.c.going]
def s9(s): s.ask(); [s.mark(n, 'dep') for n in s.nm[:3]]; bookall(s); s.webpay(s.nm[3]); s.drop(s.nm[3], True); s.add('Gus', True); s.drop('Gus'); s.check('back to where it was')
def s10(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; s.balance(); [s.mark(n, 'bal') for n in s.nm[:-1]]; s.drop(s.nm[0], False); s.drop(s.nm[-1], True); bookall(s, .9, 1.15); s.extras(1); s.add(s.nm[0]); s.push(); s.extras(1)
ST = [(s1, dict(friends=5)), (s2, dict(friends=6, one=False, prem='dep')), (s3, dict(friends=4, prem='bal')), (s4, dict(friends=5)), (s5, dict(friends=7, prem='org')), (s6, dict(friends=6)), (s7, dict(friends=5, prem='settle')), (s8, dict(friends=8, honp=True)), (s9, dict(friends=6, one=True)), (s10, dict(friends=5, abroad=True))]
def go(p, i, f, o, part):
    s = P(p, i, **o); s.start(); s.check('locked'); f(s); s.check('before the trip'); return s.end(part)
def main(ST, part):
    with sync_playwright() as p:
        for a in sys.argv[1:]:
            i = int(a); f, o = ST[i % 100 - 1]
            try: go(p, i, f, o, part)
            except Exception as e:
                import traceback; print(f'CRASH {part} {a}: {str(e)[:500]} {traceback.format_exc()[-900:]}', flush=True)
if __name__ == '__main__': main(ST, 'PEOPLE')
