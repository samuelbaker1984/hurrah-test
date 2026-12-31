"""Independent money check (build chat, 31 Dec). Own calculator: whole pence and fractions, from the agreed rules, never the app's own sums."""
import sys, os, re, json, random, datetime, math
from fractions import Fraction as Fr
APP = os.environ.get('APPDIR', '/tmp/audit/app'); sys.path.insert(0, APP + '/tests')
from common import *
import flow
from flow import G, J
from playwright.sync_api import sync_playwright
def rp(x):  # to the penny, half up
    x = Fr(x) * 100; f = math.floor(x + Fr(1, 2)); return Fr(f, 100)
m = lambda x: f"£{float(x):,.2f}"
def figs(t):  # every £ figure on a screen, in pence
    return [int(round(float(a.replace(',', '')) * 100)) for a in re.findall(r'£\s?(\d[\d,]*(?:\.\d+)?)', t)]
def shows(t, x): return int(rp(x) * 100) in figs(t)
NAMES = ['Raj', 'Dan', 'Mia', 'Jo', 'Kit', 'Lea', 'Bo', 'Alf', 'Kai', 'Ben', 'Olu']; SLOT = ['RK', 'DM', 'JW', 'LH', 'MC', 'AP', 'KO', 'BN', 'OS', 'FT', 'GW']
class Calc:
    """What each person should pay. items: {key: price each in the plan}; tot: {key: what it really costs in all, once it's fixed}"""
    def __init__(c, items, going, hons, honpay, prem=None): c.i = dict(items); c.going = list(going); c.hons = hons; c.honpay = honpay; c.prem = prem; c.tot = {}; c.kept = Fr(0); c.out = {}; c.paid = {}; c.back = {}; c.hist = []; c.held = {}
    def payers(c): return [x for x in c.going if c.honpay or x not in c.hons]
    def cost(c):
        n = len(c.going); return sum((c.tot[k] if k in c.tot else p * n for k, p in c.i.items()), Fr(0)) - c.kept + sum(c.out.values(), Fr(0))
    def fee(c): return Fr(math.ceil(Fr(999) / len(c.payers())), 100) if len(c.payers()) > 1 else Fr(0)
    def base(c): return rp(c.cost() / len(c.payers()) + (c.fee() if c.prem in ('dep', 'bal') else 0))
    def final(c): return c.base() + (c.fee() if c.prem == 'settle' else 0)
    def deposit(c):
        f = Fr(len(c.going), len(c.payers())); return sum((Fr(math.ceil(Fr(3, 10) * p * f)) for k, p in c.i.items() if k in c.book), Fr(0)) + (c.fee() if c.prem == 'dep' else 0)
import urllib.request
SRV = 'http://127.0.0.1:' + os.environ.get('SRVPORT', '9911')
def api(path, body=None, tok=None, method=None):
    r = urllib.request.Request(SRV + path, data=json.dumps(body or {}).encode(), method=method or 'POST', headers={'content-type': 'application/json', 'accept': 'application/vnd.pgrst.object+json', **({'authorization': 'Bearer ' + tok} if tok else {})})
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try: return json.loads(op.open(r, timeout=60).read())
    except urllib.error.HTTPError as e: return {'ERR': e.read().decode()[:300]}
STG = {'plan': 'inviting', 'trip': 'trip', 'after': 'after'}
class T:
    """one trip built and locked by taps, with real people who joined through our server's rules"""
    def __init__(s, p, seed, **o):
        r = s.r = random.Random(f'indep-{seed}'); s.seed = seed; s.fails = []; s.notes = []; s.p = p
        s.nf = o.get('friends') or r.randint(3, 9); s.two = o.get('two', False); s.honp = o.get('honp', False); s.ab = o.get('abroad', False); s.one = o.get('one', False); s.prem = o.get('prem')
        s.hn = 'Ellie and Marcus' if s.two else r.choice(['Tom', 'Nadia', 'Priya', 'Owen']); hen = s.hn in ('Nadia', 'Priya'); s.nights = o.get('nights') or r.choice([1, 2, 3])
        s.where = r.choice(['Krakow', 'Lisbon', 'Prague', 'Dublin'] if s.ab else ['Leeds', 'York', 'Cardiff', 'Glasgow', 'Bristol', 'Nottingham', 'Brighton', 'Newcastle'])
        s.date = '2027-01-08' if s.one else r.choice(['2027-04-16', '2027-05-14', '2027-06-11', '2027-09-03']); mo = datetime.date.fromisoformat(s.date).strftime('%B %Y'); N = s.nf + 1 + (2 if s.two else 1); s.N = N
        pays = f" {s.hn} pay{'' if s.two else 's'} {'their' if s.two else 'her' if hen else 'his'} own share." if s.honp else ''
        s.brief = f"{'Joint stag and hen do' if s.two else 'Hen do' if hen else 'Stag do'} for {s.hn} in {s.where}, {N} of us, {mo}, {s.nights} night{'s' if s.nights > 1 else ''}, £{r.choice(range(250, 700, 25))} each{', not including flights, flying from Manchester' if s.ab else ''}. {r.choice(['Bowling', 'Curry night', 'Cocktails', 'Karaoke'])} and {r.choice(['darts', 'a walk', 'brunch'])}.{pays}"
        g = s.g = G(p, s.brief, date=s.date, lock=False, travel='Fly' if s.ab else 'Train'); s.pg = g.page; s.E = g.E
        if s.honp and not s.E('__t.st.honPays'): s.E('__t.st.honPays = true; __t.render()'); s.note('set “pays own share” by hand')
        # real people, through our server
        s.trip = api('/admin/save', {'kind': 'hen' if hen else 'stag', 'honoree_name': s.hn, 'stage': 'inviting', 'state': {}, 'invite': s.E('__t.invitePublic()'), 'invite_hon': {}, 'money': {}}); s.code = s.trip['invite_code']; s.tok = {}; s.nm = NAMES[:s.nf]
        for i, n in enumerate(s.nm): s.join(n)
        s.pull(); s.E("(() => { __t.st.depAsked = false; __t.render(); })()")
        if o.get('flight'):
            g.go('flights'); s.pg.wait_for_timeout(1500); q = s.pg.locator('#view [data-act="fsel"]'); s.fl = None
            if q.count():
                j = r.randrange(min(3, q.count())); s.fl = figs(q.nth(j).inner_text())[0]; q.nth(j).click(); s.pg.wait_for_timeout(300)
                for a in ('flUse', 'useFlight', 'flAdd', 'flPick', 'flBuild'):
                    z = s.pg.locator(f'#view [data-act="{a}"]')
                    if z.count(): z.first.click(); s.pg.wait_for_timeout(800); break
            g.x(); s.note(f"flight £{(s.fl or 0) / 100}, app has {s.E('__t.flPart ? __t.flPart() : null')}")
        if o.get('lock', True): s.lock()
    def join(s, n, rsvp='yes'):
        t = api('/auth/v1/signup')['access_token']; m_ = api('/rest/v1/rpc/join_trip', {'code': s.code, 'friend_name': n, 'member_id': None}, t); s.tok[n] = (t, m_['id'])
        x = api(f"/rest/v1/trip_members?id=eq.{m_['id']}", {'rsvp': rsvp, 'answers': {'weeks': {s.E('__t.st.date'): rsvp}}}, t, 'PATCH')
        if 'ERR' in x: s.bad('server: could not answer ' + str(x))
    def pull(s):  # the guest list as our server holds it
        L = [x for x in api('/admin/members', {'id': s.trip['id']}) if x['role'] == 'friend']; s.mem = L
        s.E("L => { __t.st.members = L; try { __t.memPaidSync && __t.memPaidSync(); } catch (e) {} __t.render(); }", L)
    def push(s): return api('/admin/save', {'id': s.trip['id'], 'stage': 'locked' if s.E('__t.st.locked') and s.E('__t.st.stage') == 'plan' else STG[s.E('__t.st.stage')], 'invite': s.E('__t.invitePublic()'), 'money': s.E('__t.moneyPublic()')})
    def lock(s):
        g = s.g; s.E("__t.go('lock')"); s.pg.wait_for_timeout(300); g.x(); s.lockv = g.V(); tap(s.pg, '#view [data-act="lock"]', wait=500)
        if s.E('__t.st.locked') is not True: raise Exception('could not lock: ' + J(g.V())[:300] + J(g.S())[:300])
        if s.prem is None: s.pg.locator('#view [data-act="premNo"]').count() and tap(s.pg, '#view [data-act="premNo"]', wait=400)
        else: s.buy(s.prem)
        s.details(); s.calc()
    def details(s): s.g.sheet('payDet'); s.pg.fill('#pdName', 'S Baker'); s.pg.fill('#pdSort', '112233'); s.pg.fill('#pdAcct', '12345678'); s.g.tapS('[data-act="pdSave"]'); s.g.x()
    def buy(s, when):
        if when != 'org': s.E(f"(() => {{ __t.ACT.split(); __t.ACT.feeWhen('{when}'); }})()")
        s.pg.wait_for_timeout(150); tap(s.pg, '#view [data-sheet="gpay"]', wait=300); s.g.tapS('[data-act="premYes"]', 400)
    def slot(s, n): return s.E("n => { const m = (__t.st.members || []).find(x => x.name === n); return m ? __t.goingIds().concat(__t.payIds()).concat(['RK','DM','JW','LH','MC','AP','KO','BN','OS','FT','GW','HP','CB']).find(i => __t.PN(i) === n) : null; }", n)
    def plan(s): return [(k, n, Fr(p_).limit_denominator(10 ** 9)) for k, n, p_, kit in s.E("__t.allItems().map(([k, i]) => [k, i.n, i.p || 0, !!i.kitty])") if not kit and p_ > 0]
    def calc(s):
        s.hon = ['H1', 'H2'] if s.two else ['H1']; s.it = {k: n for k, n, _ in s.plan()}; c = s.c = Calc({k: p_ for k, _, p_ in s.plan()}, s.hon + ['ORG'] + s.nm, s.hon, s.honp, s.prem if s.prem != 'org' else None); c.book = set(s.booklist()); s.dep0 = c.base() if s.one else c.deposit()
    def booklist(s):  # what the Bookings page says there is to book: a deposit is each person's part of what the suppliers need
        s.g.go('bookings'); return s.E("[...document.querySelectorAll('#view [data-act=\"bkRow\"]')].map(e => e.dataset.arg)")
    def bad(s, x): s.fails.append(x)
    def note(s, x): s.notes.append(x)
    def half(s, x): c = s.c; e = (c.cost() / len(c.payers()) + (c.fee() if c.prem in ('dep', 'bal') else 0)) * 100; return e - math.floor(e) == Fr(1, 2) and rp(x) == c.base()  # an exact half penny can go either way
    def eq(s, app, want, what, tol=0):
        if s.half(want): tol = max(tol, 1)
        if app is None or abs(round(float(app) * 100) - int(rp(want) * 100)) > tol: s.bad(f"{what}: app says {app if app is None else m(app)}, should be {m(want)}")
    def see(s, name, t, x, what):
        if not shows(t, x) and not (s.half(x) and shows(t, Fr(str(x)) - Fr(1, 100) if False else rp(x) - Fr(1, 100))): s.bad(f"{name} doesn't show {what} {m(rp(x))}: {J(t)[:330]}")
    def phone(s, n, day=None):  # the same do on a friend's own phone
        L = s.mem; st = s.E("(() => { const {stack, sheet, members, extraBills, kSp, sett, shDel, payDet, honMember, dos, going, ...o} = __t.st; return o; })()"); me = next(x for x in L if x['name'] == n)
        d = {'id': s.trip['id'], 'state': st, 'members': L, 'member': me, 'pay': {'name': 'S Baker', 'sort': '11-22-33', 'acct': '12345678', 'links': {}}}
        pg = s.g.b.contexts[0].new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e))); day = day or s.E("(() => { const t = new Date(2026, 11, 4 + (__t.st.nowD || 0)); return [t.getFullYear(), String(t.getMonth() + 1).padStart(2, '0'), String(t.getDate()).padStart(2, '0')].join('-'); })()"); pg.add_init_script(f"window.__hurrahToday = '{day}'"); pg.goto(BASE); pg.wait_for_timeout(400); pg.evaluate("d => { __t.openFriend(d); __t.render(); }", d); pg.wait_for_timeout(200); return pg
    def web(s, n):  # the live friends' page, in its own browser, reading from our server's rules
        s.push(); ctx = s.g.b.new_context(viewport={'width': 360, 'height': 800}); t, mid = s.tok[n]
        def h(route):
            q = route.request; u = q.url.replace('https://ohzkwlrkrwikgozgfizu.supabase.co', SRV); H = {k: v for k, v in q.headers.items() if k.lower() in ('accept', 'content-type', 'prefer')}; H['authorization'] = 'Bearer ' + t
            if q.method == 'OPTIONS': return route.fulfill(status=200, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*'}, body='')
            rq = urllib.request.Request(u, data=q.post_data_buffer, method=q.method, headers=H)
            try: z = urllib.request.build_opener(urllib.request.ProxyHandler({})).open(rq, timeout=60); b, c = z.read(), z.status
            except urllib.error.HTTPError as e: b, c = e.read(), e.code
            route.fulfill(status=c, headers={'content-type': 'application/json', 'Access-Control-Allow-Origin': '*'}, body=b)
        ctx.route('**://ohzkwlrkrwikgozgfizu.supabase.co/**', h); pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:9912/join/?code={s.code}'); pg.wait_for_timeout(500); me = next(x for x in s.mem if x['name'] == n)
        pg.evaluate("([k, v]) => localStorage.setItem(k, JSON.stringify(v))", ['hurrah-member-' + s.code, {'id': mid, 'name': n, 'trip': s.trip['id'], 'weeks': {s.E('__t.st.date'): 'yes'}, 'email': True}]); return ctx, pg, me
    def done(s, part):
        for e in s.g.errs[:2]: s.bad('page error: ' + e[:200])
        print(('OK  ' if not s.fails else 'BAD ') + f"{part} {s.seed}: {s.brief} | {len(s.c.going)} going, {len(s.c.payers())} pay, premium {s.prem}, {'one payment' if s.one else 'two payments'}, share {m(s.c.base())}", flush=True)
        for x in s.fails: print('    x ' + x[:600], flush=True)
        for x in s.notes: print('    . ' + x[:400], flush=True)
        s.g.close(); return not s.fails
