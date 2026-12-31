from people import *
def later(s, when):
    s.g.x(); s.E("__t.go('premium')"); s.pg.wait_for_timeout(250); s.prem = when; s.buy(when); s.c.prem = when if when != 'org' else None; s.g.x(); s.L(f"Premium bought after locking, {when}"); s.check('Premium bought later')
def dates(s, n2, start=None):
    a = start or s.date; b = str(datetime.date.fromisoformat(a) + datetime.timedelta(days=n2)); s.g.tab('group'); tap(s.pg, '#view [data-act="invite"], #view [data-go="invite"]', wait=300); s.pg.locator('#view [data-go="datesQ"]').first.click(); s.pg.wait_for_timeout(300)
    s.pg.fill('#fixDate', a); s.pg.fill('#fixDep', b); s.pg.wait_for_timeout(200); before = dict(s.c.i); tap(s.pg, '#view [data-act="datesSet"]', wait=700); s.g.x(); s.date = a; s.nights = n2; s.L(f"dates changed to {a}, {n2} nights")
    now = {k for k, _, _ in s.plan()}; s.stash = getattr(s, 'stash', {})
    for k in list(s.stash):  # a booked thing whose day is back
        if k in now and k not in s.c.i and s.E("k => { const it = __t.item(k); return !!it && (!!(__t.st.bkInfo || {})[k] || ['paid', 'accepted'].includes(__t.bkState(k, it))); }", k): t, pp = s.stash.pop(k); s.c.tot[k] = t; s.c.i[k] = pp; s.c.out.pop(k, None); s.L(f"{s.it[k]}, booked, is back")
    for k in list(s.c.i):
        if k not in now and k in s.c.tot: s.stash[k] = (s.c.tot[k], s.c.i[k])
        if k not in now and k in s.c.tot: # booked, and no longer on the plan: money already paid is still spent (N1)
            by, pd, t = s.D[k]; s.note(f"{s.it[k]}, booked for {m(t)}, is no longer in the plan"); s.c.tot.pop(k); s.c.i.pop(k)
            if pd: s.c.out[k] = t
    s.check('dates changed')
def two(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s); s.check('booked'); s.drop(s.nm[0], True); s.add('Gus', True); s.balance(); [s.mark(n, 'bal') for n in s.nm if n in s.c.going]
def two2(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s, 1.05, 1.2); s.balance(); [s.mark(n, 'bal') for n in s.nm]; s.drop(s.nm[1], False); s.extras(1)
def pl(when):
    def f(s): s.ask(); [s.mark(n, 'dep') for n in s.nm[:-1]]; bookall(s); later(s, when); s.mark(s.nm[-1], 'dep'); s.push(); s.extras(.5); s.balance(); [s.mark(n, 'bal') for n in s.nm]
    return f
def pl2(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s); s.balance(); [s.mark(n, 'bal') for n in s.nm]; later(s, 'bal'); s.push(); s.extras(.5); s.drop(s.nm[0], True)
def big(s, n=0): return sorted([k for k in s.c.book if k in s.c.i and k != 'stay'], key=lambda x: -s.c.i[x])[n]
def out1(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s); s.balance(); [s.mark(n, 'bal') for n in s.nm]; s.takeout(big(s))
def out2(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s); k = big(s); s.takeout(k, back=rp(s.D[k][2] / 3)); s.balance(); [s.mark(n, 'bal') for n in s.nm]; s.drop(s.nm[0], True)
def out3(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; k = big(s); s.book(k, pence(s.r, s.c.i[k] * len(s.c.going), .9, 1.1), by=s.nm[1]); bookall(s); s.balance(); [s.mark(n, 'bal') for n in s.nm]; s.takeout(k, back=rp(s.D[k][2] / 2))
def out4(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s); k = big(s); s.drop(s.nm[0], False); s.takeout(k, back=s.D[k][2]); s.balance(); [s.mark(n, 'bal') for n in s.nm if n in s.c.going]
def out5(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; k = big(s); s.book(k, pence(s.r, s.c.i[k] * len(s.c.going), .9, 1.1), paid=False); s.takeout(k); bookall(s); s.balance(); [s.mark(n, 'bal') for n in s.nm]
def d1(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; dates(s, 3); bookall(s); s.balance(); [s.mark(n, 'bal') for n in s.nm]
def d2(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s); s.balance(); [s.mark(n, 'bal') for n in s.nm]; dates(s, 1)
def d3(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; s.balance(); [s.mark(n, 'bal') for n in s.nm]; dates(s, 1); bookall(s)
def d4(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s); dates(s, 2, '2027-10-01'); s.balance(); [s.mark(n, 'bal') for n in s.nm]
def gs(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; k = sorted(s.c.book, key=lambda x: -s.c.i[x]); s.book(k[0], pence(s.r, s.c.i[k[0]] * len(s.c.going), .9, 1.1)); s.add('Gus', True); s.add('Hal', True); s.mark('Gus', 'dep'); bookall(s); s.balance(); [s.mark(n, 'bal') for n in s.nm if n != 'Hal']; s.drop(s.nm[0], True); s.drop(s.nm[1], False)
def mix(s): s.ask(); [s.webpay(n) for n in s.nm[:2]]; [s.mark(n, 'dep') for n in s.nm[2:]]; bookall(s); later(s, 'dep'); s.drop(s.nm[0], True); k = big(s); s.takeout(k, back=rp(s.D[k][2] / 4)); s.add('Gus', True); s.webpay('Gus'); s.balance(); [s.webpay(n) for n in s.nm if n in s.c.going]; s.push(); s.extras(1)
def notot(s):  # booked, but the cost was never typed in: it stays at the plan's price for everyone going then
    s.ask(); [s.mark(n, 'dep') for n in s.nm]
    for k in sorted(s.c.book, key=lambda x: -s.c.i[x])[:3]: s.g.x(); s.E(f"__t.ACT.bkMark('{k}')"); s.pg.wait_for_timeout(200); s.g.tapS('[data-act="bkSave"]', 400); s.g.x(); s.head[k] = [s.c.i[k], len(s.c.going)]; s.c.tot[k] = s.c.i[k] * len(s.c.going); s.D[k] = (None, None, s.c.tot[k]); s.L(f"{s.it[k]} booked, no cost typed")
    s.check('booked with no cost typed'); s.drop(s.nm[0], True); s.drop(s.nm[1], False); s.add('Gus', True); s.balance(); [s.mark(n, 'bal') for n in s.nm if n in s.c.going]
def kit(s):  # a saving into the kitty, no kitty ever set up, and someone leaves
    s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s, .6, .8); s.g.tab('money'); s.E("__t.ACT.credit('kitty')"); s.L('the saving goes into the kitty'); s.balance(); [s.mark(n, 'bal') for n in s.nm]; s.drop(s.nm[0], False); s.drop(s.nm[1], True)
def kit2(s):  # the same with a kitty everyone put into
    s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s, .6, .8); s.g.tab('money'); s.E("__t.ACT.credit('kitty')"); s.balance(); [s.mark(n, 'bal') for n in s.nm]; s.g.sheet('kittyset'); s.g.tapS('[data-act="kittySave"]'); amt = Fr(str(s.E('__t.st.kitty.amt')))
    for n in s.nm:
        if s.slot(n) in s.E('__t.kMem()'): s.E("i => __t.ACT.kFirstOk(i)", s.slot(n)); s.cash[n] += amt
    s.drop(s.nm[0], False); s.cash[s.nm[0]] -= amt
def kit3(s):  # a saving into the kitty, everyone paid, then a bill turns out dearer
    s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s, .6, .8); s.g.tab('money'); s.E("__t.ACT.credit('kitty')"); s.balance(); [s.mark(n, 'bal') for n in s.nm]; k = big(s); old = s.D[k][2]; s.orgout -= old; s.book(k, rp(old * Fr(5, 4))); s.check('dearer')
def d5(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s); dates(s, 2); s.balance(); [s.mark(n, 'bal') for n in s.nm]
def d6(s):  # a friend paid for something, the dates get shorter, part of it comes back, then someone leaves
    s.ask(); [s.mark(n, 'dep') for n in s.nm]; k = 'tapas' if 'tapas' in s.c.book else big(s); s.book(k, pence(s.r, s.c.i[k] * len(s.c.going), .9, 1.1), by=s.nm[1]); bookall(s); s.balance(); [s.mark(n, 'bal') for n in s.nm]; dates(s, 1)
    x = s.E("(__t.st.outLost || []).map(x => [x.id, x.n, x.amt, x.by])"); s.note(f"taken out by the dates: {x}")
    if len(x) != len(s.c.out): s.bad(f"{len(s.c.out)} paid things left the plan, the app keeps {len(x)}")
    for i, nme, amt, by in x[:1]:
        k0 = next(q for q in s.c.out if abs(float(s.c.out[q]) - amt) < .01); bk = rp(Fr(str(amt)).limit_denominator(100) / 2); s.g.sheet('outBack', i); s.pg.fill('#outAmt', str(float(bk))); s.g.tapS(f'[data-act="outBack"][data-arg="{i}|amt"]'); by2 = s.D[k0][0]; s.c.out[k0] -= bk; (s.cash.__setitem__(by2, s.cash[by2] - bk) if by2 else setattr(s, 'orgout', s.orgout - bk)); s.D.pop(k0); s.outs = [(by2, s.c.out[k0])]; s.check(f"{m(bk)} came back")
    s.drop(s.nm[0], True)
def d7(s):  # shorter, then back to what they were: the booking is back and nothing is counted twice
    s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s); t0, i0, D0 = dict(s.c.tot), dict(s.c.i), dict(s.D); dates(s, 1); a = s.date; b = str(datetime.date.fromisoformat(a) + datetime.timedelta(days=3)); s.g.tab('group'); tap(s.pg, '#view [data-act="invite"], #view [data-go="invite"]', wait=300); s.pg.locator('#view [data-go="datesQ"]').first.click(); s.pg.wait_for_timeout(300); s.pg.fill('#fixDate', a); s.pg.fill('#fixDep', b); s.pg.wait_for_timeout(200); tap(s.pg, '#view [data-act="datesSet"]', wait=700); s.g.x(); s.nights = 3
    now = {k for k, _, _ in s.plan()}; back = [k for k in s.c.out if k in now and s.E("k => __t.bkState(k, __t.item(k))", k) == 'paid']; s.note(f"back in the plan and still booked: {back}, not: {[k for k in s.c.out if k not in back]}")
    for k in back: s.c.out.pop(k); s.c.tot[k] = t0[k]; s.c.i[k] = i0[k]
    s.check('dates back as they were'); s.balance(); [s.mark(n, 'bal') for n in s.nm]
def xm(s):  # an extra that arrives without “I've paid”: you mark it
    s.ask(); [s.mark(n, 'dep') for n in s.nm]; s.balance(); [s.mark(n, 'bal') for n in s.nm]; bookall(s, 1.1, 1.3)
    for n in s.nm[:2]:
        i = s.slot(n); v = Fr(str(s.E("i => __t.extraOf(i)", i))).limit_denominator(100); s.g.sheet('person', i); q = s.pg.locator('div.sheet [data-act="markX"]')
        if not q.count(): s.bad('no way to mark the extra as paid'); s.g.x(); continue
        q.first.click(); s.pg.wait_for_timeout(200); s.cash[n] += v; s.L(f"{n} sent the extra {m(v)}, marked"); s.eq(s.E("i => __t.extraOf(i)", i), 0, f"{n} is asked for nothing more")
    k = big(s); old = s.D[k][2]; s.orgout -= old; s.book(k, rp(old * Fr(11, 10))); s.check('dearer again')
def kit4(s):  # the same as kit, with one friend who only says they've paid, and one who hasn't
    s.ask(); [s.mark(n, 'dep') for n in s.nm]; bookall(s, .6, .8); s.g.tab('money'); s.E("__t.ACT.credit('kitty')"); s.balance(); [s.mark(n, 'bal') for n in s.nm[:-2]]; s.webpay(s.nm[-2]); s.drop(s.nm[0], False); s.drop(s.nm[1], True)
def up(s): s.ask(); [s.mark(n, 'dep') for n in s.nm]; s.balance(); [s.mark(n, 'bal') for n in s.nm]; bookall(s, 1.1, 1.3); s.push(); s.extras(1)
ST = [(two, dict(two=True, friends=5)), (two2, dict(two=True, friends=5, honp=True, prem='dep')), (pl('org'), dict(friends=5)), (pl('dep'), dict(friends=5)), (pl('bal'), dict(friends=6)), (pl('settle'), dict(friends=6)), (pl2, dict(friends=5)), (out1, dict(friends=5)), (out2, dict(friends=6)), (out3, dict(friends=5)), (out4, dict(friends=6)), (out5, dict(friends=5)), (d1, dict(friends=5, nights=2)), (d2, dict(friends=5, nights=3)), (d3, dict(friends=5, nights=3)), (d4, dict(friends=5, nights=2)), (gs, dict(friends=5)), (mix, dict(friends=5)), (two, dict(two=True, friends=4, prem='settle', abroad=True)), (pl('dep'), dict(friends=5, one=True)), (notot, dict(friends=6)), (kit, dict(friends=6)), (d5, dict(friends=5, nights=3)), (up, dict(friends=4)), (kit2, dict(friends=6)), (kit3, dict(friends=5)), (d6, dict(friends=6, nights=3)), (d7, dict(friends=5, nights=3)), (xm, dict(friends=5)), (kit4, dict(friends=6))]
if __name__ == '__main__': main(ST, 'EXTRA')
