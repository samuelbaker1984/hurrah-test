"""Samuel, 13 Dec 13:05: games and events (Ticketmaster through our 'events' function). While picking dates, each weekend
says which games are on; once dates are agreed, the must-do's page lists them to pick, with a Ticketmaster link."""
import sys
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E("__t.st.d.where = 'Cardiff'; __t.st.d.must = ['Rugby match']; __t.st.d.month = 'February'")
    ok(E("__t.evNeed() && __t.evNeed()[1]") == 'rugby', "a rugby must-do asks for rugby games")
    ok(E("__t.evOf('Afternoon tea')") is None, "an afternoon tea doesn't")
    # the dates page, with games found for one weekend
    E("__t.st.screen = 'poll'; __t.render()"); page.wait_for_timeout(800)
    E("""(() => { const k = Object.keys(__t.EVC).find(x => x.startsWith('rugby|')); const d = k.split('|')[1];
      __t.EVC[k] = {key:k, busy:false, err:null, list:[{n:'Wales v England', url:'https://www.ticketmaster.co.uk/search?q=Wales%20v%20England', d:d, t:'16:45', v:'Principality Stadium', src:'tm'}]};
      const f = Object.keys(__t.EVC).find(x => x.startsWith('f1|')); __t.EVC[f] = {key:f, busy:false, err:null, list:[]}; __t.render(); })()"""); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok("Wales v England" in v and "No rugby match listed that weekend" in v, "each weekend says which games are on, or none")
    # the must-do's page once dates are agreed
    E("""(() => { const w = Array.from(document.querySelectorAll('[data-act="pollTog"]'))[0].dataset.arg; __t.st.date = w; const td = __t.tripDates();
      __t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Rugby match', s:'', p:60, i:'bolt', must:true, mm:'Rugby match', found:true}]);
      const kk = ['rugby', td.out, td.back, __t.st.d.where].join('|'); __t.EVC[kk] = {key:kk, busy:false, err:null, list:[{n:'Wales v France', url:'https://www.ticketmaster.co.uk/y', d:td.out, t:'14:15', v:'Principality Stadium', min:70, cur:'GBP', src:'tm'}]};
      const k = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.st.screen = 'plan'; __t.sheet('pedit', k); })()"""); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok("Wales v France" in t and "Pick this" in t and "members first" in t, "the must-do's page lists the games, with the honest caveat")
    page.click('[data-act="evPick"]'); page.wait_for_timeout(300)
    it = E("__t.allItems().find(([k, it]) => it.mm === 'Rugby match')[1]")
    ok(it['n'] == 'Wales v France' and it['p'] == 70, "picking a game puts it in the plan with its price")
    E("(() => { const k = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.sheet('pedit', k); })()"); page.wait_for_timeout(300)
    ok(page.locator('.sheet a[href="https://www.ticketmaster.co.uk/y"]').count() == 1, "and a Book on Ticketmaster link")
    # no key yet: nothing shows, nothing breaks
    ok("book on ticketmaster" in page.inner_text('.sheet').lower(), "labelled Book on Ticketmaster")
    # a kind we can't list yet (darts): a Ticketmaster search link instead
    E("""(() => { const td = __t.tripDates(); const kk = ['darts', td.out, td.back, __t.st.d.where].join('|');
      __t.EVC[kk] = {key:kk, busy:false, err:null, list:[], tmOnly:true, search:'https://www.ticketmaster.co.uk/search?q=darts%20Cardiff'};
      __t.st.d.must = ['Darts night']; __t.st.added[1].push({n:'Darts night', s:'', p:40, i:'bolt', must:true, mm:'Darts night', evWait:true, found:true});
      const k = __t.allItems().find(([k, it]) => it.mm === 'Darts night')[0]; __t.sheet('pedit', k); })()"""); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok("can’t list darts" in t.lower() and page.locator('.sheet a[href*="ticketmaster.co.uk/search?q=darts"]').count() == 1, f"darts: says we can't list them yet, with a Search Ticketmaster link ({t[:300]!r})")
    # Formula 1: a Grand Prix weekend is flagged on the dates page
    E("__t.sheet(null); __t.st.d.where = 'Barcelona'; __t.st.d.must = ['Paintball']; __t.st.date = null; __t.st.screen = 'poll'; __t.render()"); page.wait_for_timeout(500)
    E("""(() => { const f = Object.keys(__t.EVC).find(x => x.startsWith('f1|') && x.endsWith('|Barcelona')); const w = Array.from(document.querySelectorAll('[data-act="pollTog"]'))[0].dataset.arg;
      const sp = __t.evSpan(w); __t.EVC[f] = {key:f, busy:false, err:null, list:[{n:'Spanish Grand Prix', d:sp[1], from:sp[0], v:'Circuit de Barcelona-Catalunya', src:'f1', url:'https://tickets.formula1.com/en'}]}; __t.render(); })()"""); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok("Spanish Grand Prix weekend: hotels cost more" in v, "a Grand Prix weekend shows a warning on the dates page")
    ok(v.count("Grand Prix weekend") == 1, "only on the weekend it falls on")
    E("__t.st.evs = null; __t.render()"); page.wait_for_timeout(200)
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
