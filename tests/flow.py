"""A whole group through the real screens, brief to a locked guest list (adapted from the testing chat's helpers, 29 Dec), so money
checks don't rest on the sample. G(p, brief, date=...) then book, dep, bal, send, friend, trip, after."""
import re, datetime
from common import *
J = lambda t: ' | '.join(l.strip() for l in t.split('\n') if l.strip())
money = lambda x: float(re.sub(r'[£,+]', '', str(x)).replace('−', '-'))
HEN = "Hen do for Nadia in Cardiff, 10 of us, May 2027, 2 nights, £450 each. Afternoon tea."
SMALL = "Hen do for Nadia in Cardiff, 6 of us, May 2027, 2 nights, £450 each. Afternoon tea."
class G:
    def __init__(s, p, brief=HEN, date='2027-05-14', prem=None, w=360, h=800, lock=True, travel='Train'):
        s.b, s.page, s.errs = new_page(p, w, h); s.E = E = s.page.evaluate; page = s.page
        page.click('[data-go="brief"]'); page.fill('#notes', brief); page.wait_for_timeout(300); tap(page, '#buildBtn', wait=900)
        for _ in range(60):
            if screen(page) == 'playback': break
            page.wait_for_timeout(250)
        for sel in ['[data-act="whereOk"]', '[data-act="budNone"]']:
            if page.locator(sel).count(): page.locator(sel).first.click(); page.wait_for_timeout(250)
        for _ in range(4):
            q = page.locator('[data-act="mustSel"]')
            if not q.count(): break
            q.first.click(); page.wait_for_timeout(200)
        page.click('[data-act="toPlan"]'); page.wait_for_timeout(600)
        if page.locator('.sheet [data-act="travelPick"]').count(): page.locator('.sheet [data-act="travelPick"]', has_text=travel).first.click(); page.wait_for_timeout(600)
        if screen(page) == 'flights': page.locator('[data-act="flLater"], [data-act="flBuild"]').first.click(); page.wait_for_timeout(500)
        for _ in range(80):
            if screen(page) == 'plan': break
            page.wait_for_timeout(400)
        page.wait_for_timeout(1200)
        n = int(re.search(r'(\d+) night', brief).group(1)); end = str(datetime.date.fromisoformat(date) + datetime.timedelta(days=n))
        E("__t.ACT.save()"); page.wait_for_timeout(300); E("__t.ACT.signin()"); page.wait_for_timeout(400)
        tap(page, '[data-act="datesYes"]', wait=300); page.fill('#fixDate', date); page.fill('#fixDep', end); page.wait_for_timeout(200); tap(page, '[data-act="datesSet"]', wait=500)
        E("__t.ACT.share()"); page.wait_for_timeout(300); s.x(); E("__t.ACT.ff('answers')"); page.wait_for_timeout(200); E("__t.ACT.ffGo()"); page.wait_for_timeout(500)
        if not lock: return
        E("__t.go('lock')"); page.wait_for_timeout(300); s.x(); tap(page, '#view [data-act="lock"]', wait=500)
        if prem is None: tap(page, '#view [data-act="premNo"]', wait=400)
        else:
            if prem != 'org': E(f"(() => {{ __t.ACT.split(); __t.ACT.feeWhen('{prem}'); }})()")
            tap(page, '#view [data-sheet="gpay"]', wait=300); s.gpay = s.S(); s.tapS('[data-act="premYes"]', 400)
        s.sheet('payDet'); page.fill('#pdName', 'S Baker'); page.fill('#pdSort', '112233'); page.fill('#pdAcct', '12345678'); s.tapS('[data-act="pdSave"]'); s.x()
    def x(s): s.E("(() => { __t.st.sheet = null; __t.render(); })()")
    def V(s): s.page.wait_for_timeout(150); return s.page.inner_text('#view')
    def S(s): s.page.wait_for_timeout(150); return s.page.inner_text('div.sheet') if s.page.locator('div.sheet').count() else ''
    def tab(s, t): s.E(f"(() => {{ __t.st.sheet = null; __t.tabTo('{t}'); }})()"); return s.V()
    def go(s, t): s.E(f"(() => {{ __t.st.sheet = null; __t.go('{t}'); }})()"); return s.V()
    def sheet(s, k, a=''): s.E(f"(() => {{ __t.st.sheet = null; __t.sheet('{k}', '{a}'); }})()"); return s.S()
    def tapS(s, sel, wait=300): s.page.locator('div.sheet ' + sel).first.click(); s.page.wait_for_timeout(wait)
    def ids(s): return s.E("__t.payIds()")
    def fr(s): return [i for i in s.ids() if i != 'SB']
    def share(s): return s.E("__t.share()")
    def items(s): return s.E("__t.bkItems().map(([k, i]) => [k, i.n, i.p])")
    def book(s, k, tot, by='SB'):
        s.x(); s.E(f"__t.ACT.bkMark('{k}')"); s.page.wait_for_timeout(150); s.tapS(f'[data-act="bkPaidTog"][data-arg="{k}|1"]', 200); s.page.fill('#bkTot', str(tot)); s.page.wait_for_timeout(80)
        if by != 'SB': s.page.select_option('#bkBy', by)
        s.tapS('[data-act="bkSave"]', 400); s.x()
    def send(s, what): s.sheet('remindFree', what); t = s.S(); s.E("__t.ACT.copyRemind()"); s.page.wait_for_timeout(200); s.x(); return t
    def dep(s, *ids):
        for i in ids: s.sheet('person', i); s.tapS('[data-act="markDep"]', 150)
    def bal(s, *ids):
        for i in ids: s.sheet('person', i); s.tapS('[data-act="markBal"]', 150)
    def friend(s, i, tab='money'):
        s.E(f"(() => {{ window.__own = JSON.stringify(__t.st); __t.st.sheet = null; __t.st.viewAs = 'friend'; __t.st.guest = {{name: __t.PN('{i}'), slot: '{i}', going: true, contact: '', ans: {{}}}}; }})()"); return s.tab(tab)
    def last(s): s.friend('RK'); m = s.E("__t.me()"); s.org(); return m
    def org(s): s.E("(() => { __t.st = JSON.parse(window.__own); __t.render(); })()"); s.page.wait_for_timeout(120)
    def trip(s): s.E("(() => { __t.st.nowD = __t.tripOff() + 1; __t.st.stage = 'trip'; __t.st.balReq = true; __t.st.itDay = null; __t.st.sheet = null; __t.render(); })()"); s.page.wait_for_timeout(250)
    def after(s): s.E("(() => { __t.st.nowD = __t.tripOff() + 4; __t.st.stage = 'after'; __t.st.sheet = null; __t.render(); })()"); s.page.wait_for_timeout(250)
    def pays(s, me=None): return [z for z in s.E("__t.PAYS().map(z => ({id: z.id, from: z.from, to: z.to, g: z.g, how: z.how}))") if me is None or me in (z['from'], z['to'])]
    def todos(s): return s.E("__t.todos().map(t => [t[1], t[2]])")
    def close(s): s.b.close()
