"""Checks for the 6 Dec fixes: How it works, What we heard, stage numbers, stuck records."""
import sys
from common import new_page, sync_playwright, screen, tap

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp"
fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)

    # 1. How it works: the start button is visible at the top, middle and end
    tap(page, '[data-go="how"]')
    view = page.locator('#view')
    btn = page.locator('#view [data-go="brief"]')
    vb = view.bounding_box()
    for pos, name in ((0, 'top'), (1200, 'middle'), (99999, 'end')):
        page.evaluate(f"document.getElementById('view').scrollTop = {pos}")
        page.wait_for_timeout(150)
        bb = btn.bounding_box()
        ok(bb and bb['y'] >= vb['y'] and bb['y'] + bb['height'] <= vb['y'] + vb['height'] + 1,
           f"How it works: start button visible at {name}")
        page.screenshot(path=f"{OUT}/how_{name}.png")
    ok(btn.inner_text().strip().startswith('Start a stag or hen do'), "How it works: button reads 'Start a stag or hen do'")
    # last card not hidden behind the button at the end
    last = page.locator('#view .card').last.bounding_box()
    ok(last['y'] + last['height'] <= btn.bounding_box()['y'], "How it works: last step not covered by the button")
    btn.click()
    page.wait_for_timeout(300)
    ok(screen(page) == 'brief', "How it works: button opens the brief")

    # 2. What we heard: unclear 'shooting' shows only clay shooting and gun range
    page.fill('#notes', "Tom's stag, about 12 of us, Prague in June, 3 nights, £350 each including flights from Manchester. "
              "He really wants to go karting and shooting. One of the lads is vegan. Please bring your passport and a fancy-dress outfit.")
    page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900)
    ok(screen(page) == 'playback', "brief -> What we heard")
    # B64 (15 Dec): page 2 doesn't ask which they meant: shooting shows our best guess, and Change lists the options
    ok(page.locator('[data-act="mustSel"]').count() == 0 and 'Which do you mean' not in page.inner_text('#view'), "B64: no 'Which do you mean?' on page 2")
    page.locator('[data-act="mustOpen"][data-arg*="hooting"]').first.click(); page.wait_for_timeout(250)
    names = page.eval_on_selector_all('[data-act="mustSel"] .t', "els => els.map(e => e.innerText.trim())")
    ok(len(names) == 2 and names[0].startswith('Clay shooting') and names[1].startswith('Gun range'),
       f"Shooting shows 2 options, got {names}")
    body = page.inner_text('#view')
    ok('£350 each, with flights' in body, "Budget is one plain line")
    ok('Per person' not in body, "No repeated 'Per person' link")
    ok('We’ll pick restaurants' not in body, "No dietary note line")
    ok(page.locator('[data-act="inclToggle"],[data-act="totalToggle"]').count() == 0, "No inline budget toggles")
    page.screenshot(path=f"{OUT}/playback_top.png")
    page.evaluate("document.getElementById('view').scrollTop = 99999")
    page.wait_for_timeout(150)
    page.screenshot(path=f"{OUT}/playback_bottom.png")
    h = page.evaluate("document.getElementById('view').scrollHeight / document.getElementById('view').clientHeight")
    print("   playback length in screens:", round(h, 2))
    # pick gun range -> collapses to one line; build is enabled
    page.locator('[data-act="mustSel"]').nth(1).click()
    page.wait_for_timeout(250)
    ok(page.locator('[data-act="mustSel"]').count() == 0, "Choosing an option collapses the must-do")
    if page.locator('[data-act="honPick"]').count(): page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    ok(page.locator('[data-act="toPlan"]').count() == 1, "Build the plan enabled")
    # Change reopens with the chosen option ticked; Something else still there
    page.locator('[data-act="mustOpen"]').nth(1).click()
    page.wait_for_timeout(250)
    ok(page.locator('[data-act="mustSel"]').count() == 2, "Change reopens the 2 options")
    ok(page.locator('[data-act="mustOwnOpen"]').count() == 1, "Something else row present")
    page.locator('[data-act="mustOwnOpen"]').click()
    page.wait_for_timeout(200)
    fid = page.locator('input[id^="mo_"]')
    ok(fid.count() == 1, "Something else opens a text box")
    fid.fill('shoot real guns at a range')
    page.locator('[data-act="mustOwnSave"]').click()
    page.wait_for_timeout(300)
    ok(page.locator('[data-act="mustOwnYes"]').count() == 1, "Own words: asks to confirm")
    page.locator('[data-act="mustOwnYes"]').click()
    page.wait_for_timeout(300)
    if page.locator('[data-act="honPick"]').count(): page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    ok(page.locator('[data-act="toPlan"]').count() == 1, "Own words confirmed; Build enabled")

    # 3. A vague activity's Change shows 4 options plus 'more options'
    page.evaluate("""() => { const st = __t.st; st.d.must = ['something adrenaline-fuelled']; st.d.mustSel = {}; st.mustOpen = {'something adrenaline-fuelled': true}; __t.render(); }""")  # B64: the options show after Change
    page.wait_for_timeout(200)
    n = page.locator('[data-act="mustSel"]').count()
    ok(n == 4 and page.locator('[data-act="mustShowAll"]').count() == 1, f"Vague activity: 4 options + more ({n})")
    page.locator('[data-act="mustShowAll"]').click()
    page.wait_for_timeout(200)
    ok(page.locator('[data-act="mustSel"]').count() == 10, "More options shows all 10 (indoor climbing added, B338.9)")

    # 4. Flights not said: one-tap chips
    page.evaluate("() => { const st = __t.st; st.d.must = []; st.d.incl = null; __t.render(); }")
    page.wait_for_timeout(200)
    ok(page.locator('[data-act="budFl"]').count() == 2, "Flights not said: two chips")
    page.locator('[data-act="budFl"][data-arg="out"]').click()
    page.wait_for_timeout(200)
    ok('£350 each, before flights' in page.inner_text('#view'), "Chip sets 'before flights'")

    # 5. Stage numbers: tool and Home agree for every stage
    for k in range(8):
        page.evaluate(f"__t.ACT.timeTo({k})")
        page.wait_for_timeout(250)
        tool = page.evaluate("__t.sCur() + 1")
        on = page.evaluate("(document.getElementById('view').innerText.match(/Step (\\d+) of/) || [])[1] || ''")
        scr = screen(page)
        if k == 0:
            ok(scr == 'playback' and tool == 1, f"Stage 1 opens on What we heard (screen {scr}, tool {tool})")
        else:
            if k >= 6:  # screens review (27 Dec): on the trip and after, Home shows the day or what's left, not the step
                pv = page.inner_text('#view .poster')
                ok(tool == k + 1 and ('Day 2 of' in pv if k == 6 else ('Money still to settle' in pv or 'All done' in pv)), f"Stage {k + 1}: tool says {tool}, Home's poster says where the trip is")
            else:
                ok(str(tool) == on and tool == k + 1, f"Stage {k + 1}: tool says {tool}, Home says {on}")
        page.screenshot(path=f"{OUT}/stage{k + 1}.png")
    # info card wording follows the state
    page.evaluate("__t.ACT.timeTo(1)")
    page.wait_for_timeout(200)
    ok('Check the plan' in page.inner_text('#tside'), "Stage 2 info card: check the plan")

    # 6. Stuck records: jumping between stages is not 'back and forth'
    page.evaluate("__t.fb.sentKeys = new Set(); __t.fb.stuck = []")
    for k in (1, 4, 1, 4, 6, 4, 1, 4, 1):
        page.evaluate(f"__t.ACT.timeTo({k})")
        page.wait_for_timeout(120)
    for a in (8, 12, 8, 12):  # Screens menu: Home: planning / Home: just locked
        page.evaluate(f"__t.ACT.jump({a})")
        page.wait_for_timeout(120)
    page.evaluate("__t.ACT.viewAs('new')")
    page.wait_for_timeout(150)
    page.evaluate("__t.ACT.viewAs('back')")
    page.wait_for_timeout(150)
    page.evaluate("__t.ACT.viewAs('new')")
    page.wait_for_timeout(150)
    page.evaluate("__t.ACT.viewAs('back')")
    page.wait_for_timeout(150)
    stuck = page.evaluate("[...__t.fb.sentKeys]")
    ok(stuck == [], f"No stuck records from testing-tool jumps: {stuck}")
    print("   route:", page.evaluate("__t.fb.path.slice(-6).join(' > ')"))
    # a genuine back-and-forth is still recorded
    page.evaluate("__t.ACT.viewAs('new')")
    page.wait_for_timeout(150)
    for _ in range(2):
        tap(page, '[data-go="how"]')
        page.locator('#view [data-back]').first.click()
        page.wait_for_timeout(200)
    stuck = page.evaluate("[...__t.fb.sentKeys]")
    ok(any('back and forth' in x for x in stuck), f"Genuine back-and-forth still recorded: {stuck}")

    ok(not errs, f"No page errors: {errs}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
