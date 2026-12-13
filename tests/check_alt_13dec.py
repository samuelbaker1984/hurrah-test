"""Samuel, 13 Dec 15:28 and 16:16: 'Find another thing to do' / 'Find another event' opens three clearly separate cards:
Events (pick a type, then a choice or your own words, then Search Ticketmaster), Activities (Viator list, or 'we couldn't find
any' with Search Viator and Search GetYourGuide) and Free and local."""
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
    ok("find another thing to do" in page.inner_text('.sheet').lower(), "an activity's page says 'Find another thing to do'")
    page.click('[data-arg="alt"]'); page.wait_for_timeout(1200)
    t = page.inner_text('.sheet').lower()
    ok(all(x in t for x in ["events", "activities", "free and local"]) and page.locator('.sheet .card .ico').count() >= 3, "three separate cards, each with its own icon")
    ok("search for your own" in t and page.locator('.sheet a:has-text("Search Viator")').count() == 1 and page.locator('.sheet a:has-text("Search GetYourGuide")').count() == 1, "no activities found: says so and links to Viator and GetYourGuide")
    ok("in june" in t and "1. what kind?" in t, "events show the trip's month and a first step")
    page.click('[data-act="altG"][data-arg="sport"]'); page.wait_for_timeout(250)
    t = page.inner_text('.sheet').lower()
    ok("2. pick one, or type your own" in t and "horse racing" in t and page.locator('#altQ').count() == 1 and "search ticketmaster" in t, "picking Sport shows choices, a box for your own and a Search Ticketmaster button")
    page.fill('#altQ', 'basketball'); page.click('[data-act="altGo"]'); page.wait_for_timeout(300)
    run = E("__t.st.alt.run")
    ok(run and run.get('q') == 'basketball', f"typing basketball and Search runs a Ticketmaster search for it ({run})")
    E("""(() => { const r = __t.evRange ? null : null; const k = Object.keys(__t.st).length; })()""")
    key = E("__t.st.evs && __t.st.evs.key")
    E(f"""__t.st.evs = {{key:{key!r}, busy:false, err:null, list:[{{n:'Prague Basketball Night', url:'https://www.ticketmaster.cz/x', d:'2027-06-12', t:'19:00', v:'O2 Arena', min:20, cur:'GBP'}}]}}; __t.render()"""); page.wait_for_timeout(200)
    t = page.inner_text('.sheet').lower()
    ok("prague basketball night" in t and "add to plan" in t and "showing everything in june" in t, "results list with Add to plan, and says it shows the whole month until dates are agreed")
    page.locator('[data-act="evPick"]').first.click(); page.wait_for_timeout(250)
    ok(E(f"__t.item('{ak}').n") == 'Prague Basketball Night', "Add to plan puts the event in")
    E(f"__t.sheet('pedit', '{ak}')"); page.wait_for_timeout(200)
    ok(page.locator('.sheet a[href="https://www.ticketmaster.cz/x"]').count() == 1, "and it's booked on Ticketmaster")
    E("__t.sheet('pedit', 'stay')"); page.wait_for_timeout(250)
    ok("find another thing to do" not in page.inner_text('.sheet').lower(), "the stay keeps its own wording")
    E("""(() => { __t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Football match', s:'', p:60, i:'bolt', must:true, mm:'Football match', evWait:true, found:true}]); })()""")
    ek = E("__t.allItems().find(([k, it]) => it.mm === 'Football match')[0]")
    E(f"__t.st.alt = null; __t.sheet('pedit', '{ek}')"); page.wait_for_timeout(250)
    ok("you’ll choose a football match once your dates are agreed" in page.inner_text('.sheet').lower(), "clearer wording before dates")
    page.click('[data-arg="alt"]'); page.wait_for_timeout(300)
    t = page.inner_text('.sheet').lower()
    ok(t.index("events") < t.index("activities") and page.locator('[data-act="altSub"].on[data-arg="football"]').count() == 1, "for a match, events come first with Sport and Football already picked")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
