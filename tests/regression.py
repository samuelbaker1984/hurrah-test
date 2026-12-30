"""Regression run after the 6 Dec fixes.

A. full new-organiser walk-through (brief -> What we heard -> travel -> plan -> save -> dates)
B. tap every button on every testing stage and every "Screens" entry, organiser and participant
C. invite link opens as a friend
D. 30 x "Generate an idea" -> What we heard reads cleanly
E. place-name checks
"""
import re
from common import new_page, sync_playwright, screen, BASE

fails, notes = [], []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


BAD = re.compile(r"\bundefined\b|\bNaN\b|\[object|\bnull\b")

with sync_playwright() as p:
    # ---------------------------------------------------------------- A
    b, page, errs = new_page(p)
    page.click('[data-go="brief"]')
    page.fill('#notes', "Sarah's hen do, 10 of us, Barcelona in May, 3 nights, about £400 each including flights from London. "
              "She'd love a cocktail class and a boat trip. One of us is gluten free.")
    page.wait_for_timeout(300)
    page.click('#buildBtn')
    page.wait_for_timeout(900)
    ok(screen(page) == 'playback', "A: brief -> What we heard")
    # answer any open must-do questions with the first option
    for _ in range(4):
        sel = page.locator('[data-act="mustSel"]')
        if not sel.count():
            break
        sel.first.click()
        page.wait_for_timeout(200)
    where_ok = page.locator('[data-act="whereOk"]')
    if where_ok.count():
        where_ok.first.click()
        page.wait_for_timeout(200)
    if page.locator('[data-act="honPick"]').count(): page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    ok(page.locator('[data-act="toPlan"]').count() == 1, "A: Build the plan enabled")
    ok(not BAD.search(page.inner_text('#view')), "A: What we heard has no broken text")
    page.click('[data-act="toPlan"]')
    page.wait_for_timeout(500)
    ok(screen(page) == 'flights', f"A: travel step shown ({screen(page)})")
    page.locator('[data-act="flLater"], [data-act="flBuild"]').first.click()
    page.wait_for_timeout(600)
    for _ in range(80):
        if screen(page) == 'plan':
            break
        page.wait_for_timeout(500)
    ok(screen(page) == 'plan', f"A: plan built ({screen(page)})")
    ok(not BAD.search(page.inner_text('#view')), "A: plan has no broken text")
    page.locator('[data-act="save"]').first.click()
    page.wait_for_timeout(300)
    page.locator('[data-act="signin"]').first.click()
    page.wait_for_timeout(400)
    print("   after save:", screen(page))
    page.evaluate("__t.tabTo('home')")
    page.wait_for_timeout(300)
    on = page.evaluate("(document.getElementById('view').innerText.match(/On step (\\d+) of/) || [])[1] || ''")
    ok(on == '3' and page.evaluate("__t.sCur() + 1") == 3, f"A: after saving, Home and tool both say step 3 ({on})")
    hv = page.inner_text('#view'); poster = hv.split('NEXT')[0]  # agreed Home while planning (screens review, 27 Dec): "About £X each if all N come"
    ok(re.search(r'About £[\d,]+ each if all 10 come', poster) and 'answered' not in poster,
       f"A: poster shows people, not '0 answered', before the invite ({poster.replace(chr(10), ' | ')[:120]!r})")
    ok(not errs, f"A: no page errors {errs}")
    b.close()

    # ---------------------------------------------------------------- B
    b, page, errs = new_page(p)
    states = []
    for k in range(8):
        states.append((f"stage {k + 1}", f"__t.ACT.timeTo({k})"))
    for k in range(6):
        states.append((f"guest stage {k + 1}", f"__t.ACT.pTimeTo({k})"))
    for a in range(26):
        states.append((f"screens {a}", f"__t.ACT.jump({a})"))
    total, dead, crashed = 0, [], []
    for label, js in states:
        try:
            page.evaluate("__t.ACT.viewAs('back')") if not label.startswith('guest') else None
            page.evaluate(js)
        except Exception as e:  # noqa: BLE001
            crashed.append((label, str(e)[:120]))
            continue
        page.wait_for_timeout(120)
        snap = page.evaluate("JSON.stringify(__t.st)")
        name = page.evaluate("__t.scrName()")
        n = page.evaluate("document.querySelectorAll('#app [data-act],#app [data-go],#app [data-sheet],#app [data-tab],#app [data-back],#app [data-toast]').length")
        for i in range(n):
            page.evaluate("s => { __t.st = JSON.parse(s); __t.render(); }", snap)
            before = page.evaluate("[JSON.stringify(__t.st), document.getElementById('app').innerHTML.length, location.href]")
            desc = page.evaluate(f"(() => {{ const e = document.querySelectorAll('#app [data-act],#app [data-go],#app [data-sheet],#app [data-tab],#app [data-back],#app [data-toast]')[{i}]; return e ? (e.dataset.act || e.dataset.go || e.dataset.sheet || e.dataset.tab || (e.hasAttribute('data-back') ? 'back' : 'toast')) + ': ' + (e.innerText || e.getAttribute('aria-label') || '').trim().slice(0, 40) : null; }})()")
            if desc is None:
                continue
            nerr = len(errs)
            try:
                page.evaluate(f"document.querySelectorAll('#app [data-act],#app [data-go],#app [data-sheet],#app [data-tab],#app [data-back],#app [data-toast]')[{i}].click()")
            except Exception as e:  # noqa: BLE001
                crashed.append((label, desc, str(e)[:120]))
            page.wait_for_timeout(40)
            after = page.evaluate("[JSON.stringify(__t.st), document.getElementById('app').innerHTML.length, location.href]")
            total += 1
            if len(errs) > nerr:
                crashed.append((label, name, desc, errs[-1][:160]))
            elif before == after and not page.locator('.toast').count():
                dead.append((label, name, desc))
        page.evaluate("s => { __t.st = JSON.parse(s); __t.render(); }", snap)
    print(f"   tapped {total} buttons on {len(states)} stages and screens")
    ok(not crashed, f"B: no errors from any tap ({len(crashed)})")
    for c in crashed[:15]:
        print("     ERROR", c)
    print(f"   taps with no visible result: {len(dead)}")
    for d in dead[:40]:
        print("     DEAD", d)
    b.close()

    # ---------------------------------------------------------------- C
    b, page, errs = new_page(p)
    page.goto(BASE + "?invite")
    page.wait_for_timeout(500)
    ok(screen(page) in ('guest', 'phome'), f"C: invite link opens as a friend ({screen(page)})")
    ok(not errs, f"C: no page errors {errs}")
    b.close()

    # ---------------------------------------------------------------- D
    b, page, errs = new_page(p)
    page.click('[data-go="brief"]')
    bad = []
    for n in range(30):
        page.evaluate("__t.ACT.genIdea()")
        page.wait_for_timeout(100)
        notes_txt = page.evaluate("__t.st.notes")
        page.evaluate("__t.ACT.build()")
        page.wait_for_timeout(750)
        txt = page.inner_text('#view')
        rows = page.evaluate("__t.st.d.where && __t.st.d.n && (__t.st.d.month || __t.st.d.day)")
        if screen(page) != 'playback' or BAD.search(txt) or not rows:
            bad.append((n, screen(page), notes_txt[:90]))
        page.evaluate("__t.go('brief')")
        page.wait_for_timeout(80)
    ok(not bad, f"D: 30 generated briefs all read cleanly ({len(bad)} bad)")
    for x in bad[:5]:
        print("     ", x)
    ok(not errs, f"D: no page errors {errs[:3]}")
    b.close()

    # ---------------------------------------------------------------- E
    b, page, errs = new_page(p)
    page.click('[data-go="brief"]')
    for brief, expect in (("Stag do in Prag in June, 8 of us", "Prague"),
                          ("Stag do in Prage in June, 8 of us", "Prague"),
                          ("Hen do in Bulgaria in July, 10 of us", "Bulgaria"),
                          ("Stag do in Smallvillefordton in June, 8 of us", "Smallvillefordton")):
        page.evaluate("s => { __t.st.notes = s; __t.render(); }", brief)
        page.evaluate("__t.ACT.build()")
        page.wait_for_timeout(1200)
        txt = page.inner_text('#view')
        ok(screen(page) == 'playback' and expect in txt and not BAD.search(txt), f"E: '{brief[:28]}…' -> {expect}")
        page.evaluate("__t.go('brief')")
        page.wait_for_timeout(80)
    ok(not errs, f"E: no page errors {errs[:3]}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
