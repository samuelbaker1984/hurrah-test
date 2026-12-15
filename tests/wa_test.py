"""B97 (15 Dec): the 26 WhatsApp chats (tests/wa_chats.py) through the app's own upload (ACT.chatLoad), then page 2.
  python3 tests/wa_test.py word            the word reader alone (AI off), scored
  python3 tests/wa_test.py capture OUT     also saves the exact request the app sends the AI reader, per chat, to OUT (JSON)
  python3 tests/wa_test.py ai RESP         the AI's answers from RESP (JSON {id: understanding}, from the live function) are
                                           given to the app as its server's reply, then page 2 is scored
Scores 11 points per chat: type, name, people, place, month, nights, budget each, flights in, flying from, must-dos, must bring."""
import sys, json, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import new_page, sync_playwright, tap
from wa_chats import CHATS

mode = sys.argv[1] if len(sys.argv) > 1 else 'word'
arg = sys.argv[2] if len(sys.argv) > 2 else None
only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
RESP = json.load(open(arg)) if mode == 'ai' else {}
KEYS = ['type', 'name', 'n', 'where', 'month', 'nights', 'budget', 'incl', 'from', 'musts', 'bring']


def low(x):
    return str(x or '').lower()


def score(d, e):
    out = {}
    out['type'] = (d.get('type') or None) == e['type'] or (e['type'] == 'sten' and d.get('type') == 'sten')
    out['name'] = (e['name'] is None and not d.get('name')) or (e['name'] and low(e['name']) in low(d.get('name')))
    out['n'] = d.get('n') == e['n']
    w = low(d.get('where'))
    out['where'] = (not w) if e['where'] is None else bool(w) and (low(e['where']) in w or w in low(e['where']))
    out['month'] = d.get('month') == e['month']
    out['nights'] = d.get('nights') == e['nights']
    b = d.get('each')
    out['budget'] = (b is None) if e['budget'] is None else (b is not None and abs(b - e['budget']) <= 1)
    out['incl'] = d.get('incl') == e['incl']
    fr = low((d.get('from') or '') + ' ' + (d.get('fromAirport') or '')).strip()
    out['from'] = (not fr) if e['frm'] is None else (low(e['frm']) in fr or fr in low(e['frm'])) and bool(fr)
    ms = ' | '.join(d.get('musts') or []).lower()
    out['musts'] = all(k in ms for k in e['musts']) and not any(k in ms for k in e['never'])
    br = ' | '.join(d.get('bring') or []).lower()
    out['bring'] = all(k in br for k in e['bring'])
    return out


READ = """(() => { const d = __t.st.d || {}; const ms = (d.must || []).map(m => { let o = null; try { o = __t.mustOpt(m); } catch (e) {} return m + (o && o.name && o.name !== m ? ' (' + o.name + ')' : ''); });
  const each = d.hi ? (d.total ? Math.round(d.hi / Math.max(1, d.n || 1)) : Math.round(d.hi)) : null;
  return {type: d.type || null, name: d.name || null, n: d.n || null, where: d.where || null, month: d.month || null, nights: d.nights || (d.days ? null : null),
          each, incl: d.incl === undefined ? null : d.incl, from: d.from || null, fromAirport: d.fromAirport || null, musts: ms, bring: d.bring || [],
          ai: !!(__t.st.ai && __t.st.ai.u), off: __t.st.ai ? __t.st.ai.off || null : null}; })()"""

captured = {}
results = {}
with sync_playwright() as p:
    for c in CHATS:
        if only and c['id'] not in only:
            continue
        b, page, errs = new_page(p, 390, 844)
        bodies = []

        def fake(route, request=None, cid=c['id']):
            if route.request.method == 'OPTIONS':
                return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
            try:
                bodies.append(json.loads(route.request.post_data or '{}'))
            except Exception:
                bodies.append({})
            if mode == 'ai' and cid in RESP and RESP[cid]:
                return route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                                     body=json.dumps({'understanding': RESP[cid], 'model': 'test', 'ms': 1}))
            return route.fulfill(status=503, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body='{"error":"not set up","setup":true}')
        page.context.route(re.compile(r".*functions/v1/understand.*"), fake)
        tap(page, '[data-go="brief"]')
        page.evaluate("(c) => __t.ACT.chatLoad(c)", c['chat'])
        page.wait_for_timeout(400)
        tap(page, '#buildBtn', wait=1200)
        for _ in range(40):
            st = page.evaluate("__t.st.ai ? (__t.st.ai.u ? 'u' : __t.st.ai.off ? 'off' : 'busy') : 'none'")
            if st in ('u', 'off'):
                break
            page.wait_for_timeout(250)
        page.wait_for_timeout(300)
        d = page.evaluate(READ)
        sc = score(d, c['exp'])
        results[c['id']] = {'score': sc, 'got': d}
        if bodies:
            captured[c['id']] = bodies[-1]
        bad = [k for k in KEYS if not sc[k]]
        print(f"{c['id']} {sum(sc.values())}/11 {'(AI applied)' if d['ai'] else ''} {('wrong: ' + ', '.join(f'{k}={d.get(k if k not in ('budget',) else 'each')!r}' for k in bad)) if bad else ''}")
        if errs:
            print('   page errors:', errs[:2])
        b.close()

tot = sum(sum(r['score'].values()) for r in results.values())
print(f"\nTOTAL {tot}/{11 * len(results)}")
print('By detail:', ', '.join(f"{k} {sum(1 for r in results.values() if r['score'][k])}" for k in KEYS))
if mode == 'capture':
    json.dump(captured, open(arg, 'w'), ensure_ascii=False, indent=1)
    print('saved', len(captured), 'requests to', arg)
json.dump(results, open(f'/tmp/wa_{mode}.json', 'w'), ensure_ascii=False, indent=1)
