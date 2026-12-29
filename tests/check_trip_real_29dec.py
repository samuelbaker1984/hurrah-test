"""The trip for real (29 Dec): on a real do (real guest list), days are counted from the calendar. A due date stays put as days pass and
goes late, the trip starts on its first day and ends after its last, and nothing on it is made up. Sections: python3 tests/check_trip_real_29dec.py [names]"""
import sys, re, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
from flow import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
want = lambda k: len(sys.argv) < 2 or k in sys.argv[1:]
NAMES = ['Raj', 'Dan', 'Mia', 'Jo', 'Kit', 'Lea', 'Bo']
def real(p, day='2026-12-04', n=8, brief="Hen do for Nadia in Leeds, {n} of us, May 2027, 2 nights, £450 each. Go-karting."):
    """a locked do on Fri 14 May 2027 with a real guest list, as the phone app holds it; returns its saved state"""
    g = G(p, brief.format(n=n)); E = g.E
    s = E("""(names) => { const {stack, sheet, ...o} = __t.st; const d = o.date; o.nowD = 0; o.depAsked = false; delete o.depAskD; o.members = names.map((x, i) => ({id: 'm' + i, name: x, rsvp: 'yes', answers: {weeks: {[d]: 'yes'}}})); o.lockedGoing = ['TS', 'SB', 'RK', 'DM', 'JW', 'LH', 'MC', 'AP', 'KO', 'BN'].slice(0, names.length + 2); return JSON.stringify(o); }""", NAMES[:n - 2])
    return g, s
def opened(g, s, day):
    pg = g.b.contexts[0].new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.add_init_script(f"window.__hurrahToday = '{day}'"); pg.goto(BASE); pg.wait_for_timeout(500)
    pg.evaluate("s => { __t.st = Object.assign(__t.st, JSON.parse(s)); __t.go(__t.homeScreen()); }", s); pg.wait_for_timeout(200); pg.errs = errs; return pg
save = lambda pg: pg.evaluate("(() => { const {stack, sheet, ...o} = __t.st; return JSON.stringify(o); })()")
if __name__ == '__main__':
  with sync_playwright() as p:
      if want('days'):
          g, s = real(p); pg = opened(g, s, '2026-12-29'); pg.evaluate("(() => { __t.st.depAsked = true; __t.st.depAskD = __t.st.nowD; __t.render(); })()"); due0, off0 = pg.evaluate("[__t.fmtOff(__t.depDueOff()), __t.fmtOff(__t.st.depAskD)]"); s = save(pg); pg.close()
          for day, stage, sc, cd in [('2027-01-05', 'plan', 'home', '129 days to go'), ('2027-03-20', 'plan', 'home', '55 days to go'), ('2027-05-13', 'plan', 'home', '1 day to go'), ('2027-05-14', 'trip', 'trip', 'Day 1 of 3'), ('2027-05-15', 'trip', 'trip', 'Day 2 of 3'), ('2027-05-16', 'trip', 'trip', 'Day 3 of 3'), ('2027-05-17', 'after', 'after', None)]:
              pg = opened(g, s, day); r = pg.evaluate("[__t.fmtOff(__t.depDueOff()), __t.fmtOff(__t.st.depAskD), __t.st.stage, __t.st.screen, __t.countdown()]")
              ok(r[0] == due0 and r[1] == off0, f"days: on {day} the deposit is still due {due0}, asked {off0} ({r[:2]})"); ok(r[2] == stage and r[3] == sc and (cd is None or r[4] == cd), f"days: on {day} it's {stage} ({r[2:]})")
              if day == '2027-03-20': t = pg.evaluate("(() => { __t.tabTo('money'); return document.getElementById('view').innerText; })()"); ok('was due' in t.lower(), f"days: the day after, unpaid deposits are late ({[l for l in t.split(chr(10)) if 'due' in l.lower()][:3]})")
              ok(not pg.errs, f"days: no page errors on {day} ({pg.errs[:1]})"); s = save(pg); pg.close()
          # back to planning if the dates move on
          g.close()
      if want('today'):
          g, s = real(p); pg = opened(g, s, '2027-05-15'); t = pg.evaluate("(() => { __t.tabTo('itin'); return document.getElementById('view').innerText; })()")
          ok(pg.evaluate("[...document.querySelectorAll('#view [data-act=\"itDay\"]')].findIndex(x => x.getAttribute('aria-pressed') === 'true')") == 1 and 'Saturday 15' in t, "today: the Plan opens on today"); ok('was 20:00' not in t and 'Changed:' not in t, "today: no made-up change"); pg.close()
          pg = opened(g, s, '2027-05-14'); ok(pg.evaluate("[...document.querySelectorAll('#view [data-act=\"itDay\"]')].length >= 0 && (() => { __t.tabTo('itin'); return [...document.querySelectorAll('#view [data-act=\"itDay\"]')].findIndex(x => x.getAttribute('aria-pressed') === 'true'); })()") == 0, "today: on day 1, day 1"); pg.close(); g.close()
      if want('real'):
          g, s = real(p)
          for day in ('2027-05-15', '2027-05-18'):
              for n in (8,):
                  pg = opened(g, s, day); bad = []; txts = {}
                  for sc in ('home', 'itin', 'group', 'money', 'bills', 'kitty', 'photos'): txts[sc] = pg.evaluate(f"(() => {{ __t.st.sheet = null; __t.tabTo('{sc}'); return document.getElementById('view').innerText; }})()")
                  for sc in ('settle', 'todo', 'bookings', 'money', 'wmap'): txts['r:' + sc] = pg.evaluate(f"(() => {{ __t.st.sheet = null; __t.go('{sc}'); return document.getElementById('view').innerText; }})()")
                  allt = '\n'.join(txts.values()); hit = [w for w in ('Friday tapas', 'Airport taxis', 'Bar Abaco', 'Round at', 'Afternoon drinks', 'undefined', 'NaN', 'mock-up') if w in allt]
                  ok(not hit, f"real: nothing made up on {day} ({hit}, {[k for k, v in txts.items() if any(h in v for h in hit)]})"); ok(not pg.errs, f"real: no page errors on {day} ({pg.errs[:2]})"); pg.close()
          g.close()
  print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
  sys.exit(1 if FAILS else 0)
