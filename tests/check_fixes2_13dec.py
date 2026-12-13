"""Samuel, 13 Dec 11:47 (Belfast/Marbella test): no beach clubs in UK ideas; a UK trip gets UK alternatives; picking
somewhere abroad means flying; classes are daytime things and swap for classes; over budget picks cheaper options;
'Change something' at the top of each day."""
import sys
from common import new_page, sync_playwright, tap
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.st.started = true; __t.st.screen = 'brief'; __t.render()"); page.wait_for_timeout(300)
    page.click("text=Not sure what to do yet?"); page.wait_for_timeout(200)
    for v in ['chilled', 'active', 'party']:
        bad = E(f"""(() => {{ let n = 0; for (let i = 0; i < 150; i++) {{ __t.st.ideaQ = {{hen:true, abroad:false, vibe:'{v}'}}; __t.ACT.ideaMake(); if (/beach|swimming/i.test(__t.st.notes)) n++; __t.st.sheet = 'ideaAsk'; }} return n; }})()""")
        ok(bad == 0, f"UK hen ideas ({v}) never suggest a beach club ({bad})")
    # UK alternatives
    E("""(() => { const d = __t.st.d; d.where = 'Belfast'; d.uk = true; d.whereOk = false; d.aiWhere = {note:'Belfast has no beach club scene', sug:[{place:'Marbella', why:'x', country:'Spain'}, {place:'Ibiza Town', why:'x', country:'Spain'}]}; __t.st.screen = 'playback'; __t.render(); })()"""); page.wait_for_timeout(300)
    sg = E("__t.st.d.aiWhere.sug.map(x => x.place)"); print("   ", sg)
    ok(sg and all(E(f"__t.ukPl({x!r})") for x in sg) and sg[0] == 'Portrush', "a UK trip's alternatives are the nearest UK seaside towns (Portrush for Belfast)")
    # abroad pick: flying, no travel question
    E("""(() => { const d = __t.st.d; d.aiWhere = {sug:[{place:'Marbella', why:'sun', country:'Spain'}], ukOnly:true}; d.whereOk = false; __t.ACT.aiWherePick('Marbella'); })()""")
    ok(E("__t.st.d.uk") is False and E("__t.st.travel") is None, "picking Marbella means flying (not UK, no travel mode)")
    E("__t.st.d.where = 'Belfast'; __t.st.d.uk = true; __t.st.d.aiWhere = null")
    # classes: daytime, even when the AI says night
    sl = E("""(() => { __t.st.d.must = ['Cocktail class']; __t.st.d.mustAI = {'Cocktail class': {name:'Cocktail masterclass', when:'night', parts:[]}}; return __t.mustOpt('Cocktail class').slot; })()""")
    ok(sl in ('aft', 'quad'), f"a cocktail class is a daytime thing even when the AI says night ({sl})")
    ok(E("__t.ACT && true") and E("(() => { __t.st.notes = 'We want a cocktail class'; __t.st.d.mustSel = {}; return __t.mustOpt('Cocktails').id; })()") == 'class', "'Cocktails' from a brief that says cocktail class guesses the class")
    alts = E("""(() => { __t.st.found = {town:'Belfast', place:'Belfast', stays:[], food:[], cafes:[], night:[{n:'Club X', t:{amenity:'nightclub'}, km:1}], pubs:[{n:'Pub Y', t:{amenity:'pub'}, km:1}], acts:[{n:'Gin School Workshop', t:{}, km:1}, {n:'Bowling', t:{}, km:1}], kind:{}};
       return __t.sugFor('quad', {n:'Cocktail masterclass', i:'moon', must:true, mm:'Cocktail class', p:35}).map(x => x.n); })()""")
    print("   ", alts)
    ok(alts and all('Club X' not in a and 'Pub Y' not in a for a in alts) and any('Workshop' in a for a in alts), "a class's alternatives are classes, not nights out")
    # over budget: cheaper choices picked
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    r = E("""(() => { __t.st.found = {town:'Majorca', place:'Majorca', stays:[], food:[], cafes:[], night:[], pubs:[], acts:[], kind:{}}; const s0 = __t.share(); __t.st.d.total = false; __t.st.d.hi = Math.round(s0 * 0.85); __t.autoFit(); return [Math.round(s0), __t.st.d.hi, __t.st.autoFit && __t.st.autoFit.now, __t.st.autoFit && __t.st.autoFit.rows.length]; })()""")
    print("   ", r)
    ok(r[2] is not None and r[2] < r[0] and r[3] >= 1, "over budget, cheaper options are picked automatically")
    E("__t.st.screen = 'plan'; __t.st.open = {1:true}; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok("Over budget, so we picked cheaper options" in v and "Put my plan back" in v, "the plan says what changed, with a way back")
    page.click('[data-act="fitUndo"]'); page.wait_for_timeout(200)
    ok(E("__t.st.autoFit") is None and round(E("__t.share()")) == r[0], "Put my plan back restores it")
    # Change something
    ok(page.locator('[data-sheet="dayChange"]').count() >= 1, "an open day has Change something at the top")
    page.locator('[data-sheet="dayChange"]').first.click(); page.wait_for_timeout(250)
    t = page.inner_text('.sheet'); n = page.locator('.sheet [data-sheet="pedit"]').count()
    ok("Change something" in t and n >= 2, f"it lists the day's things to pick from ({n})")
    page.locator('.sheet [data-sheet="pedit"]').first.click(); page.wait_for_timeout(250)
    ok(E("__t.st.sheet") == 'pedit', "picking one opens its options")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
