"""Samuel's Benidorm test, 15 Dec 14:06 (B35–B39):
B35 "Also a strip club." on its own sentence is a must-do. B36 "boat trip to Benidorm Island" keeps its name and is never a private boat.
B37 no budget or flying-from carried over from an earlier brief. B38 guesses are marked "(our guess)". B39 room below the badges."""
import sys
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
BRIEF = "Stag do in Benidorm, in August, 2 nights. We want an active weekend: paintball and boat trip to Benidorm Island, plus a good dinner and a night out. Also a strip club."
with sync_playwright() as p:
    b, page, errs = new_page(p, w=360, h=780)
    E = page.evaluate
    ms = E(f"__t.parse({BRIEF!r}).must")
    ok('Strip club' in ms, f"B35: 'Also a strip club.' is a must-do ({ms})")
    ok('Boat trip to Benidorm Island' in ms and 'Boat trip' not in ms, f"B36: the named boat trip keeps its words ({ms})")
    E("__t.st.d = __t.st.d || {}; __t.st.d.mustSel = {}")
    o = E("(() => { const o = __t.mustOpt('Boat trip to Benidorm Island'); return [o.name, o.desc, o.q]; })()")
    ok(o[0] == 'Boat trip to Benidorm Island' and 'just for your group' not in o[1], f"B36: shown and searched as that, not a private boat ({o})")
    o2 = E("(() => { const o = __t.mustOpt('Private boat hire'); return o.name; })()")
    ok('rivate' in o2, f"a private boat only when asked ({o2})")
    # B37: an edit made against an earlier brief isn't carried over to a new one
    E("""(() => { const s = __t.st; s.notes = 'Hen do in Budapest, 2 nights, £1000 each, flying from London'; s.d = __t.effD(); s.dNotes = s.notes;
      s.notes = 'Hen do in Budapest, 2 nights'; __t.ovFromD(); })()""")
    E(f"__t.st.notes = {BRIEF!r}")
    d = E("__t.effD()")
    ok(not d.get('hi') and not d.get('from'), f"B37: a new brief has no budget or flying-from from the old one ({d.get('hi')}, {d.get('from')})")
    E(f"__t.st.notes = {BRIEF!r}; __t.st.ov = {{}}; __t.st.screen = 'brief'; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Budget: not set' in v and '£1,000' not in v, "B37: page 1 shows 'Budget: not set'")
    ok('No budget set' == E("(() => { __t.st.d = __t.effD(); return __t.budgetState()[1]; })()"), "B37: the plan says 'No budget set'")
    # B38: guesses marked
    E("__t.st.d = __t.effD(); __t.st.d.from = 'London'")
    ok(E("__t.isGuess('from')"), "B38: a flying-from that wasn't in the brief is a guess")
    E("__t.st.screen = 'playback'; __t.render()"); page.wait_for_timeout(300)
    ok('(our guess)' in page.inner_text('#view'), "B38: page 2 marks it '(our guess)'")
    E("__t.st.notes = 'Stag do in Benidorm in August, 3 days in total'; __t.st.d = __t.effD(); __t.st.d.days = 'Friday to Sunday'; __t.st.d.nights = null")
    ok(E("__t.isGuess('days')"), "B38: Friday to Sunday worked out from '3 days' is a guess")
    # B39: nothing sits behind the fixed Next button
    E(f"__t.st.notes = {BRIEF!r}; __t.st.screen = 'brief'; __t.render()"); page.wait_for_timeout(300)
    page.evaluate("(() => { const sp = document.querySelector('#view [aria-hidden=\"true\"][style*=\"150px\"]'); if (sp) sp.scrollIntoView({block:'end'}); })()"); page.wait_for_timeout(200)
    r = E("""(() => { const chips = [...document.querySelectorAll('#view .chip')]; const btns = [...document.querySelectorAll('button')].filter(x => /^\\s*Next/.test(x.innerText)); if (!chips.length || !btns.length) return null; const nb = btns[btns.length - 1].getBoundingClientRect(); const last = chips[chips.length - 1].getBoundingClientRect(); return [Math.round(last.bottom), Math.round(nb.top)]; })()""")
    ok(r is None or r[0] <= r[1], f"B39: at 360 wide, the last badge ends above the Next button when scrolled down ({r})")
    # B40–B42 (Samuel's Marbella test, 15 Dec 14:45)
    ms = E("__t.parse('Stag do in Marbella in July, 3 nights. Boat party, a good dinner and a night out. Also, a raunchy show.').must")
    ok('Also' not in ms and 'Raunchy show' in ms, f"B40: 'Also' is never a must-do ({ms})")
    E("__t.st.d = __t.effD(); __t.st.d.mustSel = {}; __t.st.d.mustAI = {}")
    o = E("(() => { const o = __t.mustOpt('Raunchy show'); return [o.name, o.desc]; })()")
    ok('adult cabaret or strip show' in o[1], f"B41: an adult show they asked for gets a plain description ({o})")
    ok(E("__t.mustClear('Good dinner')") and E("__t.mustOpt('Good dinner').name") == 'Dinner out', "B42: 'Good dinner' is Dinner out, without asking")
    ok(not E("__t.mustClear('Dinner')"), "B42: a plain 'Dinner' still asks which kind")
    E("__t.st.d.must = ['Dinner']; __t.st.d.mustSel = {}; __t.st.screen = 'playback'; __t.render()"); page.wait_for_timeout(300)
    ok(E("(() => { const r = document.querySelector('[data-act=\"mustSel\"]'); return !!r && /checked|true|on/.test(r.outerHTML); })()") or E("document.querySelectorAll('[data-act=\"mustSel\"] [aria-checked=\"true\"], [data-act=\"mustSel\"][aria-checked=\"true\"]').length") >= 1, "B42: when we do ask, the best guess shows as selected")
    # B43: things to bring are never must-dos
    for br in ["Stag do in Amsterdam in May, bike tour and a canal cruise. Remember to bring ID and a phone charger.",
               "Stag do in Prague, go karting. Please bring your passport and a fancy-dress outfit.",
               "Stag do in Krakow, shooting and a pub crawl. Don't forget your passports and euros.",
               "Stag do in Benidorm, paintball. Bring your passport, sun cream and a fancy dress costume.",
               "Hen do in Bath, spa day. Everyone needs to bring a swimsuit and a dressing gown.",
               "Stag do in Newcastle, go karting. Bring cash for the kitty and comfy shoes."]:
        ms = E(f"__t.parse({br!r}).must")
        ok(not any(any(w in m.lower() for w in ['bring', 'passport', 'charger', 'euro', 'cream', 'gown', 'shoes', 'outfit', 'costume', 'forget']) for m in ms), f"B43: nothing to bring is a must-do ({ms})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
