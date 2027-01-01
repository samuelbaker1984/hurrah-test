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
    # the dates page: no fixtures on the free plan, so no per-weekend game lines
    E("__t.st.screen = 'poll'; __t.render()"); page.wait_for_timeout(800)
    v = page.inner_text('#view')
    ok("rugby match listed" not in v.lower() and "checking for" not in v.lower(), "the dates page doesn't claim games either way")
    # the must-do's page once dates are agreed: a Ticketmaster search link
    E("""(() => { const w = Array.from(document.querySelectorAll('[data-act="pollTog"]'))[0].dataset.arg; __t.st.date = w;
      __t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Rugby match', s:'', p:60, i:'bolt', must:true, mm:'Rugby match', evWait:true, found:true}]);
      const k = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.st.screen = 'plan'; __t.sheet('pedit', k); })()"""); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok("for a rugby match on your dates" in t.lower() and page.locator('.sheet a[href="https://www.ticketmaster.co.uk/search?q=rugby%20Cardiff"]').count() == 1, f"rugby: a Search Ticketmaster link for rugby in Cardiff ({t[:200]!r})")
    # Viator tickets show above the links; Add to plan books it on Viator
    E("""(() => { const k = Object.keys(__t.EVVT).find(x => x.startsWith('rugby|')); __t.EVVT[k] = {key:k, busy:false, list:[{title:'Cardiff Rugby Match Tickets', url:'https://www.viator.com/en-GB/tours/Cardiff/x/d1-7701P1?pid=P1', from:45},]}; const ds = __t.tripIso(), pd = {}; ds.forEach(d => { pd[d] = [[1, null, 45]]; }); const c = __t.pinK('7701P1'); __t.PINF[c] = {cur: 'GBP', from: 45, max: 20, sched: true, opts: [{t: 'P', d: [[1, null, 45]], open: 9, last: null, on: ds, pd}]}; __t.PAT[c] = Date.now();
      const it = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.sheet('pedit', it); })()"""); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok("Cardiff Rugby Match Tickets" in t and "on sale for" in t and page.locator('.sheet a:has-text("Search GetYourGuide")').count() == 0 and page.locator('.sheet a:has-text("Search Ticketmaster")').count() == 1, "Viator tickets listed, with the Ticketmaster search underneath")
    page.click('[data-act="evVtPick"]'); page.wait_for_timeout(300)
    it = E("__t.allItems().find(([k, it]) => it.mm === 'Rugby match')[1]")
    ok(it['n'] == 'Cardiff Rugby Match Tickets' and it['p'] == 45 and it['aff']['url'].startswith('https://www.viator.com'), f"Add to plan puts the Viator tickets in, at £45 ({it.get('n')}, {it.get('p')})")
    E("""(() => { const k = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.setIt ? null : null; const it = __t.item(k); Object.assign(it, {n:'Rugby match', aff:null, evWait:true}); })()""")
    # a picked event keeps its booking link and label (e.g. once Ticketmaster listings come)
    E("""(() => { const td = __t.tripDates(); const kk = ['rugby', td.out, td.back, __t.st.d.where].join('|'); __t.EVC[kk] = {key:kk, busy:false, err:null, list:[{n:'Wales v France', url:'https://www.ticketmaster.co.uk/y', d:td.out, t:'14:15', v:'Principality Stadium', min:70, cur:'GBP', src:'tm'}]};
      const k = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.sheet('pedit', k); })()"""); page.wait_for_timeout(300)
    page.click('[data-act="evPick"]'); page.wait_for_timeout(300)
    it = E("__t.allItems().find(([k, it]) => it.mm === 'Rugby match')[1]")
    ok(it['n'] == 'Wales v France' and it['p'] == 70, "picking an event puts it in the plan with its price")
    E("(() => { const k = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.sheet('pedit', k); })()"); page.wait_for_timeout(300)
    ok(page.locator('.sheet a[href="https://www.ticketmaster.co.uk/y"]').count() == 1 and "see it on ticketmaster" in page.inner_text('.sheet').lower() and "book on ticketmaster" not in page.inner_text('.sheet').lower(), "with a link to it on Ticketmaster, which we can't check (B353)")
    # Formula 1 from the published calendar: Madrid, Spanish Grand Prix 10-12 Sep 2027
    E("__t.sheet(null)")
    n = E("""(() => { __t.st.d.where = 'Madrid'; return __t.evLoad('f1', '2027-09-01', '2027-09-30').list.map(e => e.n); })()""")
    ok(n == ['Spanish Grand Prix'], f"Madrid in September 2027: the Spanish Grand Prix ({n})")
    ok(E("__t.evLoad('f1', '2027-08-01', '2027-08-31').list.length") == 0, "none in August")
    n = E("""(() => { __t.st.d.where = 'London'; return __t.evLoad('f1', '2027-07-01', '2027-07-05').list.map(e => e.n); })()""")
    ok(n == ['British Grand Prix'], f"London on 2-4 July 2027: Silverstone is near enough ({n})")
    E("""(() => { __t.st.d.where = 'Madrid'; __t.st.d.must = ['Paintball']; __t.st.d.month = 'September'; __t.st.date = null; __t.st.screen = 'poll'; __t.render(); })()"""); page.wait_for_timeout(400)
    ws = E("Array.from(document.querySelectorAll('[data-act=\"pollTog\"]')).map(b => b.dataset.arg)")
    v = page.inner_text('#view')
    hit = [w for w in ws if E(f"(() => {{ const s = __t.evSpan('{w}'); return !!s && s[0] <= '2027-09-12' && s[1] >= '2027-09-10'; }})()")]
    ok(len(hit) == 1 and ("Spanish Grand Prix weekend: hotels cost more" in v) and v.count("Grand Prix weekend") == len(hit), f"the dates page flags only the Grand Prix weekend ({ws[:4]}, {hit})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
