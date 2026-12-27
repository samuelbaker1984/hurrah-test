"""B290-B294 (Samuel's Camberley spa plan, 26 Dec; "build", 27 Dec 08:04): Spabreaks anywhere in the UK, a spa is a real spa, a spa break
stays a spa break, free things are never a town, and spare budget upgrades must-dos. Made-up places in the shape Google returns."""
import sys, re, json
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
def understand(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    if 'free_for' in body:
        return route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"free": ["Bagshot", "Frimley Lodge Park"]}))
    route.fulfill(status=503, content_type="application/json", headers=CORS, body=json.dumps({"error": "off"}))
def places(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    q = str(body.get('q', '')).lower(); la, lo = float(body.get('lat') or 51.3365), float(body.get('lon') or -0.7426)
    out = []
    if q.startswith('bagshot'): out = [{"id": "gbag", "name": "Bagshot", "lat": la + 0.01, "lon": lo + 0.01, "type": "locality", "types": ["locality", "political"], "address": "Bagshot, UK"}]
    elif q.startswith('frimley lodge park'): out = [{"id": "gflp", "name": "Frimley Lodge Park", "lat": la + 0.005, "lon": lo - 0.005, "type": "park", "types": ["park", "tourist_attraction"], "address": "Frimley Green, UK"}]
    elif re.search(r'\bspa\b|massage', q): out = [{"id": "gsal", "name": "Serenity Hair & Spa", "lat": la + 0.002, "lon": lo, "type": "hair_care", "types": ["hair_care", "beauty_salon"], "address": "High Street, Camberley"}]
    elif re.search(r'restaurant|dinner|food|brunch|meal|cafe', q): out = [{"id": "gr1", "name": "Test Kitchen", "lat": la + 0.001, "lon": lo + 0.001, "type": "restaurant", "types": ["restaurant"], "address": "Camberley"}]
    elif re.search(r'hotel|hostel|apartment|resort|lodging', q): out = [{"id": "ghot", "name": "Test Spa Hotel", "lat": la + 0.003, "lon": lo + 0.002, "type": "hotel", "types": ["hotel", "lodging"], "address": "Camberley"}]
    elif re.search(r'\bbar\b|pub|club|night', q): out = [{"id": "gbar", "name": "Test Bar", "lat": la + 0.001, "lon": lo, "type": "bar", "types": ["bar"], "address": "Camberley"}]
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out}))

def plan(page, brief):
    E = page.evaluate
    page.context.route(re.compile(r".*supabase\.co/functions/v1/places.*"), places)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/understand.*"), understand)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
    for _ in range(140):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(3000); E("__t.render()"); page.wait_for_timeout(300)

def spa_key(page):
    return page.evaluate("(() => { const x = __t.allItems().find(([k, it]) => it && it.must && /spa/i.test((it.mm || '') + ' ' + (it.n0 || it.n))); return x ? x[0] : null; })()")

def book_html(page, k):
    page.evaluate(f"__t.sheet('itItem', '{k}')"); page.wait_for_timeout(400)
    h = page.inner_html('.sheet') if page.locator('.sheet').count() else ''
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(100)
    return h

with sync_playwright() as p:
    # Samuel's brief: Camberley, a spa break, a night out
    b, page, errs = new_page(p); E = page.evaluate
    plan(page, "Hen do for Melanie in Camberley, 8 of us, March 2027, 2 nights, £250 each. A spa break and a night out.")
    ok('Spa break' in E("__t.st.d.must") and 'Spa' not in E("__t.st.d.must") and 'Spa day' not in E("__t.st.d.must"), f"B292: 'a spa break' stays a spa break ({E('__t.st.d.must')})")
    ok(E("__t.st.d.stayWant") == 'Spa hotel', f"B292: the stay looks for a spa hotel first ({E('__t.st.d.stayWant')!r})")
    k = spa_key(page); it = E(f"__t.allItems().find(([x]) => x === '{k}')[1]") if k else {}
    ok(k and str(it.get('n', '')).startswith('Spa break'), f"B292: the must-do reads 'Spa break' ({it.get('n')!r})")
    ok('Serenity Hair' not in str(it.get('n', '')) + str(it.get('sup', '')), f"B291: never a hair salon for a spa ({it.get('n')!r}, {it.get('sup')!r})")
    h = book_html(page, k) if k else ''
    ok('See spa breaks near Camberley on Spabreaks.com' in h and 'regions%2Fcamberley%2Fspa_breaks' in h, "B290, B292: Book it links Spabreaks' spa breaks near Camberley")
    m = re.search(r'awin1\.com/cread\.php\?[^"]*', h)
    ok(m and 'clickref=&amp;' in m.group(0) or (m and 'clickref=&' in m.group(0)), f"B290: through Awin, with nothing about anyone in the link ({m.group(0)[:160] if m else None})")
    gy = h.find('GetYourGuide'); sb = h.find('Spabreaks.com')
    ok(sb >= 0 and (gy < 0 or sb < gy), "B290: the Spabreaks row comes above GetYourGuide")
    names = E("__t.allItems().map(([k, it]) => it && (it.n0 || it.n))")
    ok(not any(re.fullmatch(r'Bagshot.*', str(n or '')) for n in names), f"B293: no town as a free thing ({[n for n in names if 'Bagshot' in str(n)]})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
    # a spa day in Camberley: the town's spa days page
    b, page, errs = new_page(p); E = page.evaluate
    plan(page, "Hen do for Amy in Camberley, 6 of us, March 2027, 2 nights, £250 each. A spa day.")
    k = spa_key(page); h = book_html(page, k) if k else ''
    ok('See spa days near Camberley on Spabreaks.com' in h and 'regions%2Fcamberley%2Fspa_days' in h, "B290: a spa day near Camberley links Spabreaks' spa days page")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
    # Bath (Spabreaks deals): the spa is a deal's venue; raising the budget upgrades it
    b, page, errs = new_page(p); E = page.evaluate
    plan(page, "Hen do for Amy in Bath, 6 of us, March 2027, 2 nights, £180 each. A spa day.")
    k = spa_key(page); it = E(f"__t.allItems().find(([x]) => x === '{k}')[1]") if k else {}
    deals = E("__t.SPADEALS.bath.slice(0, 3).map(d => [d[0], d[1], d[3]])")
    ok(k and any(str(it.get('n', '')).endswith(d[1]) for d in deals) and it.get('p') == min(d[2] for d in deals), f"B291: the spa must-do is a Spabreaks venue at the cheapest deal ({it.get('n')!r}, £{it.get('p')})")
    p0 = it.get('p')
    E("(() => { __t.st.d.hi = 900; __t.st.d.budget = 900; __t.spareUp(); __t.render(); })()"); page.wait_for_timeout(300)
    it2 = E(f"__t.allItems().find(([x]) => x === '{k}')[1]")
    ok(it2.get('p', 0) > p0 and it2.get('mm') == it.get('mm') and any(it2.get('n', '').endswith(d[1]) for d in deals), f"B294: with spare budget, the spa takes a dearer Spabreaks deal; the must-do stays ({it.get('n')!r} £{p0} -> {it2.get('n')!r} £{it2.get('p')})")
    ok(E("__t.share()") <= E("__t.planBudget()") * 1.10 + 0.01, "B294: and the plan stays within budget (up to 10% over)")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
sys.exit(1 if FAILS else 0)
