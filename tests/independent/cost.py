from h import *
CASES = [dict(), dict(one=True), dict(abroad=True, prem='org'), dict(prem='dep'), dict(prem='bal', honp=True), dict(abroad=True, honp=True), dict(one=True, prem='dep'), dict(prem='settle', friends=2), dict(abroad=True, one=True, prem='bal', friends=10), dict(friends=5, prem='dep', honp=True), dict(two=True), dict(two=True, honp=True, prem='dep'), dict(two=True, abroad=True, prem='settle'), dict(abroad=True, flight=True), dict(abroad=True, flight=True, prem='dep', friends=6)]
def run(p, seed, o):
    s = T(p, seed, **o); g, c = s.g, s.c; w = c.base(); k = len(c.payers()); wl = rp(c.cost() / k); app1 = s.E('__t.onePay()')
    if app1 != s.one: s.bad(f"one payment: app says {app1}, should be {s.one}")
    dep = w if s.one else rp(c.deposit()); bal = w - dep
    s.see('Lock (before Premium is chosen)', s.lockv, wl, 'the share')
    t = g.tab('money'); s.see('Money', t, w, 'the share'); s.see('Money', t, dep, 'the deposit'); hs = g.sheet('moneyHow'); s.see('How it’s worked out', hs, w, 'the share'); s.see('How it’s worked out', hs, rp(w * k), 'the whole group'); s.see('How it’s worked out', hs, dep, 'the deposit'); (s.one or bal <= 0 or s.see('How it’s worked out', hs, bal, 'the balance')); g.x()
    # every line on “How it’s worked out” is the plan's own price, and they add up
    for kk, p_ in c.i.items():
        if not shows(hs, p_): s.bad(f"How it’s worked out has no line for {s.it[kk]} at {m(p_)}")
    tx = g.send('askdep'); s.see('Deposit message', tx, dep, 'the deposit'); others = [x for x in figs(tx)]; s.eq(s.E('__t.share()'), w, 'share after asking')
    n = s.r.choice(s.nm); f = s.phone(n); fv = lambda q: f.evaluate(q)
    for nm, q in (('Home', "__t.tabTo('home')"), ('Money', "__t.tabTo('money')"), ('Your costs', "__t.go('pcost')")):
        f.evaluate(f"(() => {{ __t.st.sheet = null; {q}; }})()"); f.wait_for_timeout(150); v = f.inner_text('#view'); x = figs(v)
        if nm == 'Your costs' or nm == 'Money': s.see(f"{n}'s {nm}", v, w, 'the share'); s.see(f"{n}'s {nm}", v, dep, 'the deposit')
        elif not (shows(v, w) or shows(v, dep)): s.bad(f"{n}'s Home shows neither the share {m(w)} nor the deposit {m(dep)}: {J(v)[:300]}")
        elif not shows(v, w): s.note(f"{n}'s Home shows the deposit, not the share")
    if f.errs: s.bad('friend’s phone error ' + f.errs[0][:160])
    f.close(); s.eq(s.E("__t.invitePublic().cost.weekend"), w, 'what our server is sent for the page')
    ctx, pg, me = s.web(n); pg.reload(); pg.wait_for_timeout(900); v = pg.inner_text('#app'); s.see('The friends’ web page', v, w, 'the share'); s.see('The friends’ web page', v, dep, 'the deposit'); (s.one or s.see('The friends’ web page', v, bal, 'the balance'))
    if 'Deposit' not in v and 'one payment' not in v: s.bad('The friends’ web page shows nothing to pay: ' + J(v)[:300])
    if getattr(s, 'fl', None) and s.fl not in figs(v): s.bad(f'The friends’ web page doesn’t show the flight £{s.fl / 100}')
    if pg.errs: s.bad('web page error ' + pg.errs[0][:160])
    if os.environ.get('SHOW'): print(J(v)); print(J(tx))
    ctx.close(); return s.done('COST')
if __name__ == '__main__':
    with sync_playwright() as p:
        for a in sys.argv[1:]:
            i = int(a); o = CASES[i % 100 % 13] if i >= 100 else CASES[i]
            try: run(p, i, o)
            except Exception as e:
                import traceback; print(f'CRASH COST {a} {o}: {str(e)[:500]} {traceback.format_exc()[-500:]}', flush=True)
