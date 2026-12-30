"""Samuel, 10 Dec 09:02–09:07: the guest of honour answers the dates like everyone else, from his own link; until he answers
he isn't counted as going; the organiser chooses what he sees; a pop-up before the plan explains it. Real guest list mode
(st.members set by hand, st.honMember for his answers); the prototype's sample mode keeps its sample answers."""
from common import new_page, sync_playwright

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.members = []; __t.st.honMember = null; __t.st.orgName = 'Brian'; __t.render()"); page.wait_for_timeout(200)
    hon = page.evaluate("__t.st.d.name")
    ok('TS' in page.evaluate("__t.asked()") and page.evaluate("__t.INV()") == page.evaluate("__t.N()") - 1, f"{hon} is asked, and counted among the invited")
    w = page.evaluate("__t.pollList()")
    going = page.evaluate(f"(() => {{ const st = __t.st; return __t.ansOf('{w[0]}', 'TS'); }})()")
    ok(going == 'none', f"{hon} hasn't answered yet ({going})")
    page.evaluate("__t.go('results')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    page.locator('#view [data-act="resOpen"]').first.click(); page.wait_for_timeout(250)  # 27 Dec: a row per weekend; tap for who can make it
    v = page.inner_text('#view')
    ok(f"{hon} hasn’t answered yet" in v, f"Each weekend says {hon} hasn't answered yet")
    inv_n = page.evaluate("__t.INV()")
    ok(f"of {inv_n} have answered" in v, f"The count includes him, not you (of {inv_n})")

    # he answers: yes to the first weekend, no to the second
    page.evaluate(f"__t.st.honMember = {{id:'h1', name:'{hon}', rsvp:'yes', answers:{{weeks:{{'{w[0]}':'yes', '{w[1]}':'no'}}}}}}; __t.render()"); page.wait_for_timeout(200)
    ok(page.evaluate("__t.answeredN()") == 1, "His answer counts as answered")
    page.evaluate("__t.go('results')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(f"{hon} can’t" in v, "A weekend he can't make says so")
    first = page.evaluate(f"__t.whoGoing(2, ['SB', 'TS'])")
    ok(first == f"you and {hon}", f"Who can make it names him once he says yes ({first})")
    ok(page.evaluate(f"__t.whoGoing(1, ['SB'])") == "you", "...and leaves him out when he hasn't")

    # his own link and what he sees
    page.evaluate("__t.go('invite')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Send 2 links' in v and f"\n{hon}\n" in v, "The invite screen has his own link, in his own card")
    page.evaluate("(() => { window.__shared = []; navigator.share = async d => { window.__shared.push(d.text); }; return true; })()")
    # B225 (19 Dec): what he sees is asked here first; until then his link shows only the dates and can't be sent
    ok('Choose what to show' in page.inner_text('#view') and page.locator('#view [data-act="shareHon"]').count() == 0 and page.evaluate("__t.honDatesOnly()"), "B225: Invite asks what he sees first; until then only the dates, and no send button")
    page.evaluate("__t.ACT.honSees ? __t.ACT.honSees('plan') : 0; __t.st.honSees = 'plan'; __t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    page.click('#view [data-act="shareHon"]'); page.wait_for_timeout(300)
    ok(page.evaluate("window.__shared.length") == 0, "No saved link yet: nothing shared (the app says to check the connection)")
    page.evaluate("__t.st.honCode = 'hon123hon456'; __t.render()"); page.wait_for_timeout(200)
    page.click('#view [data-act="shareHon"]'); page.wait_for_timeout(300)
    sh = page.evaluate("window.__shared")
    ok(len(sh) == 1 and sh[0].startswith(hon) and "Brian is organising your" in sh[0] and 'https://hurrahapp.com/join/?code=hon123hon456' in sh[0] and sh[0].rstrip().endswith('Get the hurrah. app: hurrahapp.com'), f"His message: from Brian, with his own link ({sh[:1]})")
    page.evaluate("__t.ACT.honSees('dates'); __t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    ok(page.evaluate("__t.st.honSees") == 'dates', "Just the dates: chosen")
    inv = page.evaluate("__t.invitePublic('hon')")
    ok(inv['planHidden'] is True and inv['plan'] == [] and inv['stay'] is None and inv['as'] == 'honoree', "His version: the plan stays a surprise")
    ok(inv['free'] is (not page.evaluate("__t.st.honPays")), "He doesn't see a cost when the group covers him")
    page.evaluate("__t.ACT.honSees ? __t.ACT.honSees('plan') : 0; __t.st.honSees = 'plan'; __t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    k = page.evaluate("__t.allItems().find(([k, it]) => k !== 'stay' && it.i !== 'bed')[0]")
    n0 = page.evaluate(f"__t.item('{k}').n")
    page.evaluate(f"(() => {{ const it = __t.item('{k}'); __t.st.surp = Object.assign({{}}, __t.st.surp, {{['{k}']: {{n: it.n0 || it.n, note:''}}}}); __t.render(); }})()")
    hv = page.evaluate("JSON.stringify(__t.invitePublic('hon').plan)")
    fv = page.evaluate("JSON.stringify(__t.invitePublic().plan)")
    ok('A surprise' in hv and n0 not in hv, f"His version hides the surprise ({n0})")
    ok('A surprise' not in fv and n0.replace(', then fly home', '') in fv, "Friends see what it really is")

    # B225 (Samuel, 19 Dec): no surprise pop-up before the organiser has seen the plan
    page.evaluate("window.__noHonTip = false; __t.st.honTipSeen = false; __t.st.sheet = null; __t.go('plan'); __t.honTipMaybe()"); page.wait_for_timeout(300)
    ok(page.evaluate("__t.st.sheet") is None, "B225: no surprise pop-up when the plan first shows")

    ok(not errs, f"No page errors {errs[:3]}")
    b.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
raise SystemExit(1 if fails else 0)
