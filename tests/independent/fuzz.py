from extra import *
def fuzz(p, seed):
    r = random.Random(f'fuzz-{seed}'); o = dict(friends=r.randint(4, 9), abroad=r.random() < .25, one=r.random() < .2, honp=r.random() < .2, two=r.random() < .2, prem=r.choice([None, None, 'org', 'dep', 'bal', 'settle']))
    s = P(p, seed, **o); s.start(); s.ask(); extra = ['Gus', 'Hal']; bal = False; nd = 0
    try:
        for _ in range(r.randint(10, 17)):
            inn = [n for n in s.nm if n in s.c.going]; todo = [k for k in s.c.book if k in s.c.i and k not in s.c.tot]; n = r.choice(inn)
            op = r.choice(['dep', 'dep', 'dep', 'web', 'book', 'book', 'book', 'bookby', 'unpaid', 'accept', 'drop', 'drop', 'back', 'new', 'bal', 'out', 'prem', 'change', 'date', 'extras', 'confirmbal', 'credit', 'credit', 'days', 'days', 'markx'])
            if op == 'dep': [s.mark(x, 'dep') for x in r.sample(inn, max(1, len(inn) // 2)) if s.E("i => __t.st.dep[i]", s.slot(x)) != 'paid']
            elif op == 'web': s.webpay(n)
            elif op == 'extras': s.push(); s.extras(.6)
            elif op in ('book', 'bookby', 'unpaid') and todo: k = r.choice(todo); s.book(k, pence(r, s.c.i[k] * len(s.c.going), .75, 1.3), by=n if op == 'bookby' else None, paid=op != 'unpaid'); s.check('booked')
            elif op == 'accept' and todo and not s.ab: k = r.choice(todo); s.accept(k, pence(r, s.c.i[k], .8, 1.2)); s.check('accepted')
            elif op == 'drop' and len(inn) > 3 and nd < 3: s.drop(n, r.random() < .5); nd += 1
            elif op == 'back' and s.gone: s.add(r.choice(list(s.gone)))
            elif op == 'new' and extra: s.add(extra.pop(0), True)
            elif op == 'bal' and not s.one and not bal: s.balance(); bal = True
            elif op == 'confirmbal' and bal: [s.mark(x, 'bal') for x in r.sample(inn, max(1, len(inn) // 2)) if s.E("i => __t.st.dep[i]", s.slot(x)) == 'paid' and s.E("i => __t.st.bal[i]", s.slot(x)) != 'paid']
            elif op == 'out' and [k for k in s.D if k in s.c.tot and k != 'stay' and s.D[k][1] is not None]: k = r.choice([k for k in s.D if k in s.c.tot and k != 'stay' and s.D[k][1] is not None]); t = s.D[k][2]; s.takeout(k, back=None if r.random() < .3 else rp(t * Fr(r.choice([0, 1, 1, 2, 3]), 3)))
            elif op == 'prem' and s.prem is None: later(s, r.choice(['org', 'dep', 'bal', 'settle']))
            elif op == 'date' and not s.one: dates(s, s.nights, r.choice(['2027-07-02', '2027-08-06', '2027-10-01']))
            elif op == 'days': dates(s, r.choice([1, 2, 3, 4]))
            elif op == 'credit' and s.E("__t.creditOpen ? __t.creditOpen() : true") and s.E("__t.saving()") >= .5 and not bal and not s.one: s.g.tab('money'); s.E("__t.ACT.credit('kitty')"); s.L('the saving goes into the kitty'); s.check('saving into the kitty')
            elif op == 'markx':
                for x in inn:
                    v = Fr(str(s.E("i => __t.extraOf(i)", s.slot(x)))).limit_denominator(100)
                    if v > 0:
                        s.g.sheet('person', s.slot(x)); q = s.pg.locator('div.sheet [data-act="markX"]')
                        if q.count(): q.first.click(); s.pg.wait_for_timeout(150); s.cash[x] += v; s.L(f"{x} sent the extra {m(v)}, marked")
                        else: s.g.x()
            elif op == 'change' and [k for k in s.D if k in s.c.tot and s.D[k][1] and not s.D[k][0]]:  # a bill turns out different: the booking is edited
                k = r.choice([k for k in s.D if k in s.c.tot and s.D[k][1] and not s.D[k][0]]); old = s.D[k][2]; s.orgout -= old; s.book(k, pence(r, old, .85, 1.2)); s.check('booking changed')
    except Exception as e: s.bad(f"stopped: {str(e)[:300]} after {s.log[-2:]}")
    return s.end('FUZZ')
if __name__ == '__main__':
    with sync_playwright() as p:
        for a in sys.argv[1:]:
            try: fuzz(p, int(a))
            except Exception as e:
                import traceback; print(f'CRASH FUZZ {a}: {str(e)[:500]} {traceback.format_exc()[-700:]}', flush=True)
