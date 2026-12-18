"""Live plan check (Samuel, 16 Dec 08:06, B108–B126 "Testing and release"): builds the testing chat's 7 briefs from
"claude/Plan building rules - v133.md" plus Samuel's Munich stag against the LIVE AI reader, map search and Viator, through the
app's own screens (page 1, page 2, Build the plan), and reports each plan's days, times, Viator picks, removals and cost per person.

Runs on GitHub (hurrah-app branch bench, workflow live-plans.yml), because this workspace can't reach the live services.
Our own test calls are marked as tests: the AI reader gets a model and effort (counted as ai_test), Viator and the map search get
test: true (counted as viator_test and places_test), so the testers' daily limits aren't used. Nothing about a person is sent: only the briefs below.

Usage: python3 tests/live_plans.py [ids...]   (writes live_plans_report.md and prints PLANJSON lines)"""
import base64, json, os, re, sys, time
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HOOK, REPO

BRIEFS = [
    ('edi3', "Hen do in Edinburgh, 10 of us, March, 3 nights, £350 each. Whisky tasting, cocktail class and a ghost tour"),
    ('kra3', "Stag do in Krakow, 12 of us, May, 3 nights, £500 each. Go karting and a big night out"),
    ('bri2', "Stag do in Bristol, 8 of us, June, 2 nights, £250 each. Go karting and a curry"),
    ('brt1', "Hen do in Brighton, 8 of us, July, 1 night, £200 each. Cocktail class and a drag brunch"),
    ('liv2', "Stag do for Tom in Liverpool, 14 of us, October, 2 nights, £300 each. Watch the Liverpool match, paintball and a boat party"),
    ('kra4', "Stag do in Krakow, 12 of us, May, 4 nights, £600 each. Go karting and a big night out"),
    ('edi5', "Hen do in Edinburgh, 10 of us, March, 5 nights, £600 each. Whisky tasting, cocktail class and a ghost tour"),
    ('mun3', "Stag do for James in Munich, February, 15 of us, 3 nights, £800 each including flights. We want to watch a football match"),
    ('alb2', "Hen do in Albufeira, 12 of us, in August, 2 nights, £999 each. We want a proper party weekend: bottomless brunch and the Strip night out, plus a good dinner and a night out."),
    ('alb3', "Hen do in Albufeira, 12 of us, in August, 3 nights, £999 each. We want a proper party weekend: bottomless brunch and the Strip night out, plus a good dinner and a night out."),
    ('veg3', "Me and 12 lads want to go on Tom's stag do to las Vegas. I reckon February. We want to go all out so about 2,000 pounds per person. We need to go gambling, get a good las Vegas show, and have some real las Vegas food and maybe some shooting."),
    ('lis2', "Stag do in Lisbon, 10 of us, June, 2 nights, £600 each. Bairro Alto street bars, a club night, a group dinner and a night out"),
]
# Samuel, 16 Dec 16:17: random briefs from anywhere people go, of every length, five per rule (night out, repeated activities,
# Change, budget) and five 2-night plans changed to 3 nights. Made by a script (tests/live_briefs.json, with the seed).
_LB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live_briefs.json')
EXTRA = json.load(open(_LB, encoding='utf-8')) if os.path.exists(_LB) else []
CAT = {x['id']: x['cat'] for x in EXTRA}
BRIEFS = BRIEFS + [(x['id'], x['brief']) for x in EXTRA]
PORT = int(os.environ.get('PORT', '8765'))
BASE = f"http://127.0.0.1:{PORT}/index.html"


def serve_index(route):
    html = open(REPO, encoding='utf-8').read()
    i = html.rfind("render(); fit();\n}")
    html = html[:i] + HOOK + html[i:]
    route.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)


def mark_test(route):
    """The AI reader counts our reads as tests (ai_test); Viator counts ours as viator_test."""
    req = route.request
    if req.method != 'POST':
        return route.continue_()
    try:
        body = json.loads(req.post_data or '{}')
    except Exception:
        return route.continue_()
    if '/functions/v1/understand' in req.url:
        body.update(model=os.environ.get('MODEL', 'claude-sonnet-5-5'), effort=os.environ.get('EFFORT', 'low'))
    elif '/functions/v1/viator' in req.url or '/functions/v1/places' in req.url:
        body['test'] = True
    return route.continue_(post_data=json.dumps(body))


def tap(page, sel, wait=400):
    for _ in range(4):
        try:
            page.locator(sel).first.click(timeout=4000)
            page.wait_for_timeout(wait)
            return True
        except Exception:
            page.wait_for_timeout(400)
    return False


def build(page, brief, log):
    E = page.evaluate
    page.goto(BASE); page.evaluate("localStorage.clear()"); page.goto(BASE); page.wait_for_timeout(600)
    tap(page, '[data-go="brief"]')
    page.fill('#notes', brief); page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=1500)
    t0 = time.time()
    while time.time() - t0 < 40 and E("__t.st.screen") != 'playback':
        page.wait_for_timeout(500)
    ai = E("!!(__t.st.ai && __t.st.ai.u)")
    log['ai'] = ai; log['ai_secs'] = round(time.time() - t0, 1)
    log['page2_must'] = E("(__t.st.d.must || []).map(m => { const o = __t.mustOpt(m); return o.name + (o.p ? ' £' + o.p : ''); })")
    if page.locator('[data-act="honPick"]').count():
        tap(page, '[data-act="honPick"][data-arg="0"]')
    # B111: a match's day and time; the brief doesn't say, so "Not sure yet"
    for m in E("(__t.st.d.must || [])"):
        sel = f'[data-act="matchDay"][data-arg="{m}|x"]'
        if page.locator(sel).count():
            tap(page, sel)
    # page 2's own questions, answered the way an organiser would (16 Dec: four plans stopped here): the place is right,
    # the budget includes flights, and a headcount when the brief didn't give one
    QS = ['[data-act="whereOk"]', '[data-act="budFl"][data-arg="in"]', '[data-act="setN"][data-arg="8"]']
    def answer():
        for sel in QS:
            if page.locator(sel).count():
                tap(page, sel, wait=500); log.setdefault('answered', []).append(sel)
    for _ in range(5):
        answer(); page.wait_for_timeout(1500)
    tap(page, '[data-act="toPlan"]', wait=800)
    # round 2: Sorrento's map check failed after the loop ("Is Sorrento, Italy the right place?"), so the plan never built
    for _ in range(3):
        if E("__t.st.screen") != 'playback' or not any(page.locator(q).count() for q in QS): break
        answer(); tap(page, '[data-act="toPlan"]', wait=800)
    if page.locator('[data-act="travelPick"][data-arg="train"]').count():
        tap(page, '[data-act="travelPick"][data-arg="train"]', wait=800)
    if page.locator('[data-act="flLater"]').count():
        tap(page, '[data-act="flLater"]', wait=800)
    t0 = time.time()
    while time.time() - t0 < 120 and E("__t.st.screen") != 'plan':
        page.wait_for_timeout(500)
        if E("__t.st.screen") == 'playback' and time.time() - t0 > 8:
            log['stuck_page2'] = page.inner_text('#view')[:900]
            break
    log['search_secs'] = round(time.time() - t0, 1)
    # partner searches for must-dos and the partner fill
    t0 = time.time()
    while time.time() - t0 < 90:
        done = E("__t.allItems().filter(([k, it]) => it.must).every(([k, it]) => (__t.VTC[__t.vtKey(k, it)] || {}).done) && !Object.values(__t.ALTC || {}).some(c => c.busy)")
        if done: break
        E("__t.render()"); page.wait_for_timeout(800)
    page.wait_for_timeout(3000); E("__t.render()"); page.wait_for_timeout(1500)


def report(page, log):
    E = page.evaluate
    log['screen'] = E("__t.st.screen")
    log['days'] = E("""__t.DAYS().map((d, di) => ({day: d[0], items: (__t.dayItemsT || __t.dayItems)(di).map(([k, it]) => ({k, t: __t.itTime(k, it), n: it.n, s: String(it.s || '').slice(0, 80),
      must: !!it.must, viator: !!(it.partner || (it.aff && /viator/i.test(it.aff.url || ''))), free: !!(it.local || it.free) && !(it.p > 0), eve: !!it.eve,
      h: __t.actDur(it), tr: Math.round(__t.travelH(it) * 10) / 10, p: it.p || 0, ph: !!(it.ph || it.nf)}))}))""")
    log['share'] = E("Math.round(__t.share())")
    log['budget'] = E("__t.planBudget() && Math.round(__t.planBudget())")
    log['budget_line'] = E("__t.budgetLine ? __t.budgetLine() : ''")
    log['partner_added'] = E("__t.st.partnerAdded || []")
    log['partner_dropped'] = E("__t.st.partnerDropped || []")
    log['spread_dropped'] = E("__t.st.spreadDropped || []")
    log['local_added'] = E("__t.st.localAdded || []")
    log['auto_fit'] = E("__t.st.autoFit ? __t.st.autoFit.rows.map(r => r.join(': ')) : []")
    log['musts_placed'] = E("(__t.st.d.must || []).map(m => [m, __t.allItems().filter(([k, x]) => x && (x.mm === m || x.phm === m || x.forMust === m)).map(([k, x, d]) => [k, d, x.n, !!x.evWait])])")
    log['dbg'] = E("[__t.st.dbgPM || '', __t.st.dbgNS || '', (__t.st.found && (__t.st.found.night || []).slice(0, 12).map(e => [e.n, (e.t || {}).amenity, (e.t || {})['hurrah:gt'] || ''])) || []]")
    log['removed'] = E("Object.keys(__t.st.removed || {}).filter(k => __t.st.removed[k])")
    log['pools'] = E("Object.fromEntries(Object.entries(__t.ALTC || {}).map(([k, c]) => [k, (c && c.list || []).slice(0, 40).map(x => [x.title, Math.round(+x.from || 0), x.minutes || 0])]))")
    log['in_plan_viator'] = sorted({x['n'] for d in log['days'] for x in d['items'] if x['viator']})
    near = lambda a, b: a[:30].lower() == b[:30].lower()
    log['missing_partner'] = [n for n in log['partner_added'] if not any(near(n, x) for x in log['in_plan_viator']) and n not in log['partner_dropped']]


def audit(page, log):
    """Night order, repeated activities, and whether the budget was really used: dearer stays and Viator options that would still fit."""
    E = page.evaluate
    log['night'] = E("__t.DAYS().map((d, di) => __t.dayItems(di).filter(([k, it]) => k === 'night' || __t.isNightIt(it) || ['dinner','tapas'].includes(k.replace(/\\d+$/, ''))).map(([k, it]) => [__t.itTime(k, it), it.n, it.sup || '', __t.isNightIt(it) ? (__t.isClubIt(it) ? 'club' : 'bar/event') : 'dinner']))")
    log['repeats'] = E("""(() => { const L = __t.allItems().map(([k, it]) => [k, [it.n0 || it.n, it.aff && it.aff.title].filter(Boolean).join(' ')]); const out = []; L.forEach(([k, a], i) => L.slice(i + 1).forEach(([k2, b]) => { if (__t.sameAct(a, b)) out.push([a, b]); })); return out; })()""")
    log['audit'] = E("""(() => { const b = __t.planBudget(); const sh = __t.share(); const F = __t.st.found || {}; const sc = __t.item('stay') || {}; const cur = Math.round(sc.p || 0);
      const stays = [...new Set((F.stays || []).map(e => __t.styOfE(e)))].map(t => [t, __t.stayPP(t)]).filter(([t, pp]) => pp > cur + 1 && (!b || sh - cur + pp <= b + 1));
      const inP = __t.allItems().map(([k, it]) => [it.n0 || it.n, it.aff && it.aff.title].filter(Boolean).join(' ')); const L = []; const seen = new Set(); Object.values(__t.ALTC || {}).forEach(c => (c.list || []).forEach(x => { if (x && x.url && !seen.has(x.url)) { seen.add(x.url); L.push(x); } }));
      const last = __t.DAYS().length - 1; const room = __t.DAYS().map((d, di) => Math.round((__t.dayCap(di) - __t.dayLoad(di)) * 10) / 10);
      const fit = L.filter(x => !(+x.rating > 0 && +x.rating < 4) && !inP.some(t => __t.sameAct(t, x.title) || t === x.title) && (!b || sh + (+x.from || 0) <= b * 1.1 + 1) && room.some((r, di) => di !== last && r >= Math.min(8, (x.minutes || 120) / 60) + 0.5)).map(x => [x.title, Math.round(+x.from || 0), Math.round((x.minutes || 0) / 6) / 10]);
      return {budget: b && Math.round(b), share: Math.round(sh), pct: b ? Math.round(sh / b * 100) : null, stay: [sc.n, Math.round(sc.p || 0), __t.st.stayType || ''], dearer_stays_that_fit: stays, unused_viator_that_fit: fit.slice(0, 8), unused_count: fit.length, day_room_h: room, viator_options_seen: L.length}; })()""")


def change_tabs(page, log):
    E = page.evaluate; out = []
    for k, n in E("__t.allItems().map(([k, it]) => [k, it.n])"):
        try:
            E(f"__t.st.tabs = null; __t.st.noTabs = null; __t.sheet('pedit', '{k}'); __t.ACT.peView('alt')"); page.wait_for_timeout(600)
            tabs = page.locator('[data-act=tabTo]').all_inner_texts()
            if not tabs:
                out.append({'k': k, 'n': n, 'tabs': None, 'view': page.inner_text('.sheet')[:120].replace('\n', ' | ') if page.locator('.sheet').count() else ''}); continue
            on = page.locator('[data-act=tabTo][aria-selected=true]').all_inner_texts()
            res = {}
            for t in E("Array.from(document.querySelectorAll('[data-act=tabTo]')).map(b => b.dataset.arg.split('|')[1])"):
                E(f"__t.ACT.tabTo('{k}|{t}')")
                for _ in range(20):
                    page.wait_for_timeout(500)
                    txt = page.inner_text('.sheet') if page.locator('.sheet').count() else ''
                    if 'Looking' not in txt and 'Checking Skiddle' not in txt: break
                rows = page.locator('[data-act=tabPick]').evaluate_all("bs => bs.map(b => b.closest('.row').querySelector('.t').textContent)")
                body = page.locator('[data-act=tabTo]').first.locator('xpath=../following-sibling::div[1]').inner_text() if page.locator('[data-act=tabTo]').count() else ''
                res[t] = {'rows': len(rows), 'first': rows[:3], 'text': '' if rows else body[:140].replace('\n', ' | ')}
            out.append({'k': k, 'n': n, 'tabs': tabs, 'on': on, 'res': res})
        except Exception as e:
            out.append({'k': k, 'n': n, 'error': str(e)[:150]})
    E("__t.st.sheet = null; __t.render()")
    log['change'] = out


def md(log):
    o = [f"### {log['id']}: {log['brief']}", '',
         f"- AI read: {'yes' if log.get('ai') else 'no (word reader)'} ({log.get('ai_secs')} s); search {log.get('search_secs')} s; screen {log.get('screen')}",
         f"- Page 2 must-dos: {', '.join(log.get('page2_must') or []) or 'none'}",
         f"- Cost: about £{log.get('share')} each against £{log.get('budget')}; line: {log.get('budget_line')}",
         f"- Viator picks added: {', '.join(log.get('partner_added') or []) or 'none'}",
         f"- Viator in the final plan: {', '.join(log.get('in_plan_viator') or []) or 'none'}",
         f"- Taken out: over budget {log.get('partner_dropped') or []}; over-full day {log.get('spread_dropped') or []}; budget fit {log.get('auto_fit') or []}",
         f"- **Viator picks missing with no recorded reason: {log.get('missing_partner') or 'none'}**",
         f"- Free and known-for added: {', '.join(log.get('local_added') or []) or 'none'}", '']
    for d in log.get('days') or []:
        o.append(f"**{d['day']}**")
        for x in d['items']:
            tags = [t for t, on in [('must-do', x['must']), ('Viator', x['viator']), ('free', x['free']), ('arrival evening', x['eve']), ('no place yet', x['ph'])] if on]
            o.append(f"- {x['t'] or '—'} {x['n']} ({x['h']} h + {x['tr']} h travel; £{x['p']}){' · ' + ', '.join(tags) if tags else ''}")
        o.append('')
    if log.get('error'):
        o.append(f"Error: {log['error']}")
    return '\n'.join(o)


if __name__ == '__main__':
    pick = sys.argv[1:] or [b[0] for b in BRIEFS]
    out = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox'])
        for bid, brief in BRIEFS:
            if bid not in pick: continue
            ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
            ctx.route(re.compile(rf".*127\.0\.0\.1:{PORT}/(index\.html)?(\?.*)?$"), serve_index)
            ctx.route(re.compile(r".*supabase\.co/functions/v1/(understand|viator|places).*"), mark_test)
            ctx.route(re.compile(r".*(docs\.google\.com|google\.com/forms).*"), lambda r: r.abort())  # never write to the tester feedback sheet
            page = ctx.new_page(); errs = []
            page.on('pageerror', lambda e: errs.append(str(e)))
            log = {'id': bid, 'brief': brief}
            try:
                build(page, brief, log); report(page, log); audit(page, log)
                if CAT.get(bid) == 'change':
                    change_tabs(page, log)
                if CAT.get(bid) == '2to3':
                    two = {k: log[k] for k in ('days', 'share', 'budget', 'audit', 'night', 'repeats', 'partner_added')}
                    log['two_nights'] = two
                    E = page.evaluate
                    E("__t.st.sheet = null; __t.st.screen = 'playback'; __t.render()"); page.wait_for_timeout(800)
                    E("__t.ACT.whenNights(3)"); page.wait_for_timeout(500)
                    tap(page, '[data-act="toPlan"]', wait=800)
                    if page.locator('[data-act="flLater"]').count():
                        tap(page, '[data-act="flLater"]', wait=800)
                    t0 = time.time()
                    while time.time() - t0 < 120 and E("__t.st.screen") != 'plan':
                        page.wait_for_timeout(500)
                    t0 = time.time()
                    while time.time() - t0 < 90 and E("Object.values(__t.ALTC || {}).some(c => c.busy)"):
                        page.wait_for_timeout(800)
                    page.wait_for_timeout(3000); E("__t.render()"); page.wait_for_timeout(1000)
                    log['nights_after'] = E("__t.st.d.nights")
                    report(page, log); audit(page, log)
            except Exception as e:
                log['error'] = str(e)[:300]
            log['page_errors'] = errs[:5]
            out.append(log)
            print('PLANJSON ' + base64.b64encode(json.dumps(log).encode()).decode(), flush=True)
            print(md(log), flush=True)
            ctx.close()
        browser.close()
    rep = ['# Live plan check', '', f"Prototype: {os.environ.get('PROTO_REF', 'local')}. Run: {time.strftime('%d %b %Y %H:%M UTC', time.gmtime())}.", ''] + [md(l) for l in out]
    open('live_plans_report.md', 'w').write('\n'.join(rep))
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        open(os.environ['GITHUB_STEP_SUMMARY'], 'a').write('\n'.join(rep))
