"""v62 end-to-end test, batch 1 (Samuel, 9 Dec): on phones the testing tools sit behind the top bar and the
app is full width; "Done – go to my stag do" on Invite after sharing; "I already have an account" opens the
sign-in screen; hurrahapp.com in every link; the first screen's button says "Next"; "Pay on the night";
"Not sent yet" before the invite goes; fixed tab names, Bills, Kitty and Photos from the trip, no back arrow
on tab pages; every new screen opens at the top."""
from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def tabs(page):
    return page.evaluate("[...document.querySelectorAll('.tabbar button, .tabbar [data-tab]')].map(b => b.innerText.trim().split('\\n')[0]).filter(Boolean)")


def no_old_domain(page, where):
    html = page.evaluate("document.getElementById('app').innerHTML")
    ok('hurrah.app' not in html, f"{where}: no hurrah.app anywhere")


with sync_playwright() as p:
    b, page, errs = new_page(p)
    # 1. phone layout
    lay = page.evaluate("""(() => { const d = document.getElementById('device'), a = document.getElementById('app'), r = a.getBoundingClientRect();
      const vis = s => { const e = document.querySelector(s); return !!e && getComputedStyle(e).display !== 'none'; };
      return { tf: getComputedStyle(d).transform, w: r.width, left: r.left, side: vis('.tside'), viewas: vis('.viewas'), tools: vis('.protobar .ponly'), top: r.top }; })()""")
    ok(lay['tf'] in ('none', '') and abs(lay['w'] - 390) < 1 and abs(lay['left']) < 1, f"Phone: the app is full width, not a scaled frame ({lay})")
    ok(not lay['side'] and not lay['viewas'] and lay['tools'], "Phone: testing panel and view switch hidden, a Tools button in the top bar")
    ok(lay['top'] < 50, f"Phone: the app starts right under the top bar ({lay['top']:.0f}px)")
    tap(page, '.protobar .ponly', wait=300)
    t = page.inner_text('.tbox')
    ok('Testing tools' in t and 'Participant attending' in t and 'Comment on this screen' in t and 'See any stage' in t, "Tools: view as, comment and any stage in one place")
    tap(page, '.tbox [data-act="ptView"][data-arg="friend"]', wait=400)
    ok(page.evaluate("__t.st.viewAs") == 'friend' and page.locator('.tbox').count() == 0, "Tools: switching view works and closes the panel")
    page.evaluate("__t.ACT.viewAs('new')"); page.wait_for_timeout(300)

    # 4. I already have an account
    tap(page, '#view [data-act="signInStart"]', wait=350)
    sh = page.inner_text('.sheet')
    ok(sh.startswith('Sign in') and 'Continue with Google' in sh and 'Continue with Apple' in sh and 'Use my email instead' in sh, "I already have an account: the sign-in screen (Google, Apple or email)")
    ok('Save your' not in sh and 'pick the dates' not in sh, "...not the save screen's words")
    tap(page, '.sheet [data-act="emailMode"]', wait=250)
    page.fill('#email', 'sam@example.com'); page.wait_for_timeout(150)
    tap(page, '#emailGo', wait=300)
    ok('Your stag or hen do then opens on this phone.' in page.inner_text('.sheet'), "Email code step: says the do opens on this phone")
    page.fill('#code', '123456'); page.wait_for_timeout(150)
    ok(page.inner_text('#codeGo').strip() == 'Sign in', "Code button just says Sign in")
    tap(page, '#codeGo', wait=400)
    toast = ''
    for _ in range(12):
        toast = page.inner_text('.toast') if page.locator('.toast').count() else ''
        if 'Test version' not in toast: break
        page.wait_for_timeout(300)
    print('   toast:', toast[:80])
    print('   sheet:', (page.inner_text('.sheet')[:160] if page.locator('.sheet').count() else '').replace('\n', ' | '))
    ok(page.locator('.sheet').count() == 1 and 'no stag or hen do saved to this account yet' in page.inner_text('.sheet'), "Nothing saved on this phone: signed in, told to start one (now a sheet, not a toast; B75)")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)

    # 9. first screen's button
    page.evaluate("__t.go('brief')"); page.wait_for_timeout(300)
    ok(page.inner_text('#buildBtn').strip() == 'Next', f"The first screen's button says Next ({page.inner_text('#buildBtn').strip()!r})")

    # 15 + 3 + 5: invite
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.shared = false; __t.go('invite')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('invited' not in v and 'Who’s answered' not in v, "Invite before sharing: no '0 of N invited', and no Who's answered until locked (B256)")
    ok('Done' not in v, "No Done button before sharing")
    no_old_domain(page, "Invite")
    ok('hurrahapp.com/j/' in v, "Invite link on hurrahapp.com")
    page.evaluate("__t.st.shared = true; __t.st.date = null; __t.st.honSees = __t.st.honSees || 'plan'; __t.render()"); page.wait_for_timeout(250)
    btns = page.evaluate("[...document.querySelectorAll('#view .btn')].map(b => b.innerText.trim())")
    # Samuel, 10 Dec: both links first (the group's, then the stag's own), then Done
    ok('Done – go to my stag do' in btns and btns.index('Done – go to my stag do') > btns.index('Share it again') and any(b.startswith('Send ') for b in btns[:btns.index('Done – go to my stag do')]), f"After sharing: both links, then Done – go to my stag do ({btns})")
    tap(page, '#view [data-go="hub"]', wait=350)
    ok(page.evaluate("__t.st.screen") == 'hub', "Done goes to Home")

    # 21: tabs before and after locking, and on the trip
    ok(tabs(page) == ['Home', 'Plan', 'Group', 'Money', 'Photos'], f"(B75: five tabs since 13 Dec) Before locking: Home, Plan, Group, Money, Photos ({tabs(page)})")
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    ok(tabs(page) == ['Home', 'Plan', 'Group', 'Money', 'Photos'], f"Locked, before the trip: the five tabs ({tabs(page)})")
    page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(v.lstrip().startswith('Plan') and 'Local phrases' not in v, "Plan tab is called Plan; no Local phrases before the trip")
    ok(page.locator('#view [data-back]').count() == 0, "No back arrow on the Plan tab")
    page.evaluate("__t.tabTo('group')"); page.wait_for_timeout(300)
    ok(page.locator('#view [data-back]').count() == 0, "No back arrow on the Group tab")
    page.evaluate("__t.go('kittyPre')"); page.wait_for_timeout(300)
    ok(page.locator('#view [data-back]').count() == 1, "The pre-trip kitty page has a back arrow")
    page.evaluate("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    ok(tabs(page) == ['Home', 'Plan', 'Group', 'Money', 'Photos'], f"On the trip: the same five tabs (Bills and Kitty are in Money) ({tabs(page)})")
    for tb in ['bills', 'kitty', 'photos', 'itin']:
        page.evaluate(f"__t.tabTo('{tb}')"); page.wait_for_timeout(250)
        ok(page.locator('#view [data-back]').count() == 0, f"No back arrow on the {tb} tab")

    # 12: pay on the night
    page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(250)
    if page.evaluate("__t.allItems().some(x => x[1].kitty)"):
        ok('Pay on the night' in page.inner_text('#view') or 'Pay on the night' in page.evaluate("document.body.innerHTML"), "Pay on the night, not On the night")

    # friend tabs
    page.evaluate("__t.ACT.pTimeTo(1)"); page.wait_for_timeout(400)
    ok(tabs(page) == ['Home', 'Plan', 'Money', 'Photos'], f"Friend before the trip: Home, Plan, Money, Photos ({tabs(page)})")
    page.evaluate("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(400)
    ok(tabs(page) == ['Home', 'Plan', 'Money', 'Photos'], f"Friend on the trip: the same four tabs ({tabs(page)})")
    for tb in ['bills', 'kitty', 'itin']:
        page.evaluate(f"__t.tabTo('{tb}')"); page.wait_for_timeout(250)
        ok(page.locator('#view [data-back]').count() == 0, f"Friend: no back arrow on the {tb} tab")
    no_old_domain(page, "Friend on the trip")

    # 26: a new screen opens at the top
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('plan')"); page.wait_for_timeout(300)
    ok(page.evaluate("(() => { const v = document.getElementById('view'); return v.scrollHeight > v.clientHeight + 300; })()"), "(the plan and costs page is long enough to scroll)")
    page.evaluate("document.getElementById('view').scrollTop = 300; __t.render()"); page.wait_for_timeout(200)
    ok(page.evaluate("document.getElementById('view').scrollTop") > 200, "Redrawing the same screen keeps your place")
    page.evaluate("__t.go('group')"); page.wait_for_timeout(300)
    ok(page.evaluate("document.getElementById('view').scrollTop") == 0, "A new screen opens at the top")
    page.evaluate("__t.go('plan')"); page.wait_for_timeout(300)
    ok(page.evaluate("document.getElementById('view').scrollTop") == 0, "...and going back to a screen opens it at the top too")

    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
