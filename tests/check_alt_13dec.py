"""Samuel, 13 Dec 15:28: on things to do (not the stay or restaurants), 'Find another thing to do' (or 'Find another event')
opens a page with Activities, Events on your dates (Ticketmaster) and Free and local."""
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
    E("__t.st.d.where = 'Prague'; __t.st.d.month = 'June'; __t.st.ideaQ = {vibe:'chilled'}; __t.st.screen = 'plan'; __t.render()")
    ak = E("__t.allItems().find(([k, it]) => ['bolt','sun'].includes(it.i) && k !== 'stay')[0]")
    E(f"__t.sheet('pedit', '{ak}')"); page.wait_for_timeout(250)
    t = page.inner_text(".sheet").lower()
    ok("find another thing to do" in t and "find another place" not in t, "an activity's page says 'Find another thing to do'")
    page.click('[data-arg="alt"]'); page.wait_for_timeout(250)
    t = page.inner_text(".sheet").lower()
    ok("activities" in t and "events on your dates" in t and "free and local" in t, "the page has the three sections")
    ok("once your dates are agreed" in t, "events wait for dates")
    ok("letná" in t or "beer spa" in t or "charles bridge" in t, "free and local lists Prague's researched things")
    page.locator('[data-act="altLocal"]').first.click(); page.wait_for_timeout(250)
    it = E(f"__t.item('{ak}')")
    ok(it and it.get('local'), f"picking a local thing puts it in the plan ({it and it.get('n')})")
    E("__t.sheet('pedit', 'stay')"); page.wait_for_timeout(250)
    ok("Find another thing to do" not in page.inner_text('.sheet'), "the stay keeps its own wording")
    # event item with games on its dates
    E("""(() => { const w = __t.WK()[1]; __t.st.date = w; const td = __t.tripDates(); __t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Football match', s:'', p:60, i:'bolt', must:true, mm:'Football match', evWait:true, found:true}]);
      __t.st.evs = {key:['football', td.out, td.back, __t.st.d.where].join('|'), busy:false, err:null, list:[{n:'Sparta v Slavia', url:'https://www.ticketmaster.cz/x', d:td.out, t:'18:00', v:'Letná Stadium', min:30, cur:'GBP'}]}; })()""")
    ek = E("__t.allItems().find(([k, it]) => it.mm === 'Football match')[0]")
    E(f"__t.sheet('pedit', '{ek}')"); page.wait_for_timeout(250)
    ok("Find another event" in page.inner_text('.sheet'), "a match says 'Find another event'")
    page.click('[data-arg="alt"]'); page.wait_for_timeout(250)
    t = page.inner_text(".sheet").lower()
    ok(t.index("events on your dates") < t.index("activities") and "sparta v slavia" in t, "for a match, events come first and list the games")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
