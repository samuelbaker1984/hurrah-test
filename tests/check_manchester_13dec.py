"""Samuel, 13 Dec 15:59 (Manchester screenshots): no football match from an Old Trafford tour; the tour isn't matched to AO
Arena; paintball never goes missing; no bar 'known for' when a night out is planned; up to two free things; must-dos can be
ticked as must-have or left as nice to have."""
import sys
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
BRIEF = "Stag do in Manchester, in August, 3 nights. We want an active weekend: paintball and old Trafford stadium tour, plus a good dinner and a night out. Comedy event would also be nice."
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    m = E(f"__t.parse({BRIEF!r}).must"); print("   ", m)
    ok("Trafford stadium tour" not in m and any('trafford' in x.lower() for x in m), "one Old Trafford must-do, not a second 'Trafford stadium tour'")
    ok(all(E(f"__t.mustDef({x!r}).label") != 'Football match' for x in m), "nothing in the brief becomes a football match")
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E(f"__t.st.notes = {BRIEF!r}; __t.st.fromIdea = false; __t.st.d.where = 'Manchester'; __t.st.d.month = 'August'; __t.st.d.mustSoft = {{}}")
    ok(not E("__t.isSoft('Comedy night')") and not E("__t.isSoft('Paintball')"), "what he asked for is a must-do (comedy, paintball); B32: everything the brief reader took from the brief counts")
    r = E("""(() => { __t.st.d.must = ['Paintball', 'Old trafford stadium tour', 'Comedy night', 'Night out']; __t.st.d.mustSel = {}; __t.st.swaps = {}; __t.st.added = {};
      __t.st.found = {town:'Manchester', place:'Manchester', stays:[], food:[], cafes:[], night:[{n:'The Washhouse', t:{amenity:'bar'}, km:1}], pubs:[], acts:[{n:'TeamSport Go Karting', t:{}, km:1}], kind:{stadium:[{n:'AO Arena', t:{}, km:1}], paintball:[{n:'Delta Force Paintball', t:{}, km:20}]}};
      __t.placeMusts(__t.st.found); __t.keepMusts(); const its = __t.allItems().map(([k, it]) => it);
      const tr = its.find(it => /trafford/i.test(it.n)); return [its.some(it => it.mm === 'Paintball'), tr && tr.s, tr && tr.p, (its.find(it => it.mm === 'Comedy night') || {}).soft]; })()""")
    print("   ", r)
    ok(r[0], "paintball is in the plan")
    ok(r[1] and 'AO Arena' not in r[1] and r[2] == 35, "the Old Trafford tour uses the researched entry (£35), not AO Arena")
    ok(not r[3], "comedy, which he asked for, is a must-do")
    E("__t.st.screen = 'plan'; __t.st.open = {0:true,1:true,2:true,3:true}; __t.render()"); page.wait_for_timeout(200)
    E("__t.st.localDone = false; __t.addLocal()")
    la = E("__t.st.localAdded"); print("   ", la)
    ok(la and not any('bar' in x.lower() for x in la), "no bar 'known for' when a night out is planned")
    ok(sum(1 for x in la if x in ('Science and Industry Museum', 'John Rylands Library', 'Castlefield canals', 'Mam Tor in the Peak District')) >= 1, "free cultural things are picked")
    # page 2: suggestions are labelled, no tick boxes; an idea we made is all suggestions; duplicates merged
    E("__t.st.d.must = ['Paintball', 'Football match']; __t.st.d.mustSel = {Paintball:'paint', 'Football match':'football'}; __t.st.started = true; __t.st.fromIdea = true; __t.st.ideaText = __t.st.notes; __t.st.screen = 'playback'; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(page.locator('[data-act="mustSoft"]').count() == 0 and "Our suggestion" not in v, "page 2 has no tick boxes, and an idea they took has no 'Our suggestion' labels (B78)")
    ok(E("__t.dedupeMusts(['Pub crawl', 'Spa day', 'Bar crawl', 'Széchenyi thermal baths', 'Night out'])") == ['Pub crawl', 'Széchenyi thermal baths'], "one crawl and one spa: duplicates merged; a pub crawl covers the plain Night out (B142)")
    E("__t.st.fromIdea = true; __t.st.notes = 'Stag do in Budapest: a bar crawl'; __t.st.ideaText = __t.st.notes")
    ok(not E("__t.isSoft('Bar crawl')"), "B78 (15 Dec): an idea they took is their must-dos")
    E("__t.st.notes = 'Stag do in Budapest: a bar crawl, and we want go-karting'")
    ok(not E("__t.isSoft('Bar crawl')"), "once they edit the idea, what they wrote counts as asked for")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
