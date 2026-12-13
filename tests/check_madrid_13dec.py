"""Samuel, 13 Dec 15:25 (Madrid screenshot): no per-item 'Change for something else?'; local things can go on arrival or
departure days with room; no beach or swimming ideas inland; matches and gigs wait for dates and Ticketmaster."""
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
    r = E("""(() => { let bad = 0, sea = 0; for (let i = 0; i < 300; i++) { const a = __t.ideaFrom(true, true, 'June', 'active'); if (/Madrid|Prague|Budapest|Berlin|Krakow|Amsterdam|Dublin|Bratislava/.test(a) && /beach|swimming/i.test(a)) bad++; if (/Benidorm|Albufeira|Marbella|Ibiza/.test(a) && /swimming|beach/i.test(a)) sea++; } return [bad, sea]; })()""")
    print("   ", r)
    ok(r[0] == 0, "no beach or swimming ideas for inland cities abroad")
    # local things on the arrival day when middle days are full
    E("""(() => { __t.st.d.where = 'Madrid'; __t.st.d.month = 'June'; __t.st.ideaQ = {vibe:'chilled'}; __t.st.added = {1: [{n:'Golf', s:'x', i:'bolt', p:20, h:6, found:true}]}; __t.st.localDone = false; __t.addLocal(); })()""")
    where = E("__t.allItems().filter(([k, it]) => it.local).map(([k, it, di]) => [it.n, di])"); print("   ", where)
    ok(any(di == 0 for _, di in where), "with Saturday full, a local thing goes on the arrival day")
    # event must-do: waits for dates, no partner buttons or map match
    E("""(() => { __t.st.d.must = ['Football match']; __t.st.d.mustSel = {}; __t.st.swaps = {}; __t.st.added = {}; __t.st.found = {town:'Madrid', place:'Madrid', stays:[], food:[], cafes:[], night:[], pubs:[], acts:[], kind:{stadium:[{n:'Movistar Arena', t:{}, km:2}]}}; __t.placeMusts(__t.st.found); __t.st.screen = 'plan'; __t.st.open = {0:true,1:true,2:true}; __t.render(); })()""")
    it = E("(__t.allItems().find(([k, it]) => it.mm === 'Football match') || [])[1]")
    print("   ", it and it.get('s'))
    ok(it and it.get('evWait') and 'Movistar' not in (it.get('s') or '') and 'Ticketmaster' in it['s'], "a football match isn't matched to a venue; it says pick one on Ticketmaster once dates are agreed")
    k = E("__t.allItems().find(([k, it]) => it.mm === 'Football match')[0]")
    E(f"__t.sheet('pedit', '{k}')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('Viator' not in t and 'GetYourGuide' not in t, "its page has no Viator or GetYourGuide buttons")
    v = page.inner_text('#view')
    ok("Change for something else?" not in v and "Not what you meant?" not in v, "no per-item change links on the plan")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
