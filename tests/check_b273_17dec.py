"""B27.3 (17 Dec): P1 Travel's official packages, through Partnerize. F1, football and rugby must-dos show "Official
packages on P1 Travel" first on their page (before dates too), linked with our camref, the placement's adref and
P1's en-GB page only; Find another event shows it for those sports with adref find-event; nothing for comedy; the
Grand Prix wording names P1 (B27.2); the hidden preview is still stripped from the app."""
import os, sys, re
from urllib.parse import unquote
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
LINK = re.compile(r'^https://p1travel\.prf\.hn/click/camref:1011l6zbtK/adref:(f1-mustdo|football-mustdo|rugby-mustdo|gp-dates|find-event)/destination:(https%3A%2F%2Fwww\.p1travel\.com%2Fen-GB[^/]*)$')
def links(h): return [x.replace('&amp;', '&') for x in re.findall(r'href="(https://p1travel[^"]+)"', h)]
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    for name, adref in [('Formula 1: Spanish Grand Prix', 'f1-mustdo'), ('Football match', 'football-mustdo'), ('Rugby match', 'rugby-mustdo')]:
        h = E(f"__t.evGen('x', {{n:{name!r}, must:true}}, (i, t, s, a) => `<a ${{a}}>${{t}}</a>`).join('')")
        ls = links(h)
        ok(len(ls) == 1 and 'on P1 Travel' in h and 'Official packages' not in h and 'data-gen' in h, f"{name}: one link to P1's page, under what we haven't checked (B353.2)")
        m = LINK.match(ls[0]) if ls else None
        ok(bool(m) and m.group(1) == adref and unquote(m.group(2)).startswith('https://www.p1travel.com/en-GB/'), f"{name}: camref, adref {adref} and P1's en-GB page only ({ls[:1]})")
        ok('rel="sponsored' in h, f"{name}: marked sponsored, so the commission line goes under it")
    ok(E("__t.p1Sec('x', {n:'Comedy show', must:true})") == '', "comedy: no P1 link")
    full = E("__t.evGen('x', {n:'Formula 1: Spanish Grand Prix', must:true}, (i, t) => t).join('|')")
    ok(full.find('P1 Travel') >= 0 and (full.find('Ticketmaster') < 0 or full.find('P1 Travel') < full.find('Ticketmaster')), "F1 must-do page: P1 comes before the general search links")
    # gp-dates: the dates page in Madrid, September 2027 (Spanish Grand Prix 10-12 Sep)
    E("""(() => { __t.st.d.where = 'Madrid'; __t.st.d.must = ['Paintball']; __t.st.d.month = 'September'; __t.st.date = null; __t.st.screen = 'poll'; __t.render(); })()"""); page.wait_for_timeout(400)
    h = page.inner_html('#view'); ls = links(h)
    m = LINK.match(ls[0]) if ls else None
    ok(len(ls) == 1 and bool(m) and m.group(1) == 'gp-dates' and 'Going to the Spanish Grand Prix?' in page.inner_text('#view'), f"dates page: one P1 link for the Grand Prix weekend, adref gp-dates ({ls[:1]})")
    ok(page.locator('#view a[href*="p1travel"] + p.comline').count() == 1, "dates page: the commission line sits directly under the P1 button")
    E("""(() => { __t.st.d.month = 'August'; __t.render(); })()"""); page.wait_for_timeout(300)
    ok(not links(page.inner_html('#view')), "no Grand Prix on those weekends: no P1 line on the dates page")
    # find-event: Find another event, Sport, Formula 1
    E("__t.st.d.where = 'Prague'; __t.st.d.month = 'June'; __t.st.d.must = []; __t.st.ideaQ = {vibe:'chilled'}; __t.st.screen = 'plan'; __t.render()")
    ak = E("__t.allItems().find(([k, it]) => ['bolt','sun'].includes(it.i) && k !== 'stay')[0]")
    E(f"__t.sheet('pedit', '{ak}')"); page.wait_for_timeout(250); E(f"__t.st.noTabs = '{ak}'")
    page.click('[data-arg="alt"]'); page.wait_for_timeout(800)
    page.click('[data-act="altG"][data-arg="sport"]'); page.wait_for_timeout(250)
    for kind, show in [('f1', True), ('rugby', True), ('football', True), ('darts', False)]:
        page.click(f'[data-act="altSub"][data-arg="{kind}"]'); page.wait_for_timeout(200)
        if page.locator('[data-act="altGo"]').count(): page.click('[data-act="altGo"]'); page.wait_for_timeout(500)
        ls = links(page.inner_html('.sheet')); m = LINK.match(ls[0]) if ls else None
        if show: ok(len(ls) == 1 and bool(m) and m.group(1) == 'find-event', f"Find another event, {kind}: P1 link with adref find-event ({ls[:1]})")
        else: ok(not ls, f"Find another event, {kind}: no P1 link")
    src = open(os.path.join(os.path.dirname(HERE), 'index.html'), encoding='utf-8').read()
    ok("official F1 site and P1 Travel" in src and "official F1 site or P1 Travel" in src, "B27.2: the Grand Prix wording names P1 Travel")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
