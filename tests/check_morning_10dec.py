"""Samuel's 10 Dec morning test of the 08:00 app (08:43–09:00): brief chips add, never write into the brief; must-dos added
later get the AI check; Copy stays in the link box; Home's Choose opens the right item; reminders are real (WhatsApp or any
app, with the invite link); a weekend someone can't make says so; friends see what their cost is based on; clear counts."""
import json
import re

from common import new_page, sync_playwright, P1CHIPS

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def view(page):
    return page.inner_text('#view')


BULL = {"theme": "city break", "where": {"asked": "Lisbon", "level": "town", "fits": True, "note": "", "suggestions": []},
        "musts": [{"asked": "A bull fight", "name": "Bullfight", "what": "Watch a Portuguese bullfight at the city’s bullring.",
                   "parts": [{"name": "Ticket", "per": "person", "gbp": 35, "optional": False}], "search": ["bullfighting arena", "praça de touros"],
                   "every_day": False, "when": "evening", "plain_night_out": False, "allowed": True, "not_allowed_reason": ""}],
        "stay": "", "ideas": [], "questions": []}

with sync_playwright() as p:
    b, page, errs = new_page(p)
    calls = []

    def understand(route):
        body = json.loads(route.request.post_data or "{}")
        calls.append(body)
        page.wait_for_timeout(1200)
        route.fulfill(status=200, content_type="application/json", body=json.dumps({"understanding": BULL}), headers={"Access-Control-Allow-Origin": "*"})

    # 1. brief chips: the add box, no starter text
    page.click('[data-go="brief"]')
    page.fill('#notes', "James's stag, 10 of us, Lisbon on 9 April for 2 nights, £500 each including flights from London. He wants go-karting.")
    page.wait_for_timeout(300)
    if page.locator('#view [data-act="p1more"]').count(): page.click('#view [data-act="p1more"]'); page.wait_for_timeout(250)  # 27 Dec: behind "Add more"
    chip = page.locator('#view .p1r', has_text="Bring")
    ok(chip.count() == 1, "A Must bring chip to tap")
    chip.first.click(); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('add something to bring' in sh.lower() and page.locator('.sheet #listAdd').input_value() == '', f"Must bring opens an empty Add box ({sh[:60]!r})")
    page.fill('#listAdd', 'Passport'); page.click('.sheet [data-act="listAdd"]'); page.wait_for_timeout(300)
    page.click('.sheet [data-act="listDone"]'); page.wait_for_timeout(300)
    notes = page.input_value('#notes')
    ok('Bring:' not in notes and '…' not in notes and notes.startswith("James's stag"), f"Nothing written into the brief ({notes[-40:]!r})")
    v = view(page)
    ok('Must bring: Passport' in page.evaluate(P1CHIPS), "Picked up: Must bring: Passport")
    page.fill('#notes', page.input_value('#notes') + " And a boat party."); page.wait_for_timeout(300)
    d = page.evaluate("__t.effD()")
    ok('Passport' in d['bring'] and any('oat' in m for m in d['must']) and any('art' in m.lower() for m in d['must']), f"What's typed and what's added both count ({d['must']}, {d['bring']})")

    # 2. a must-do added on the next screen gets the AI check
    page.route(re.compile(r".*functions/v1/understand.*"), understand)
    page.click('#buildBtn'); page.wait_for_timeout(900)
    for _ in range(50):  # (15 Dec) B2: "Reading your brief" shows until the AI answers (10 seconds at most)
        if page.locator('[data-act="toPlan"]').count() or page.locator('[data-act="honPick"]').count(): break
        page.wait_for_timeout(300)
    if page.locator('[data-act="honPick"]').count():
        page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    page.evaluate("__t.sheet('editchip', 'must|new')"); page.wait_for_timeout(300)
    page.fill('#chipv', 'A bull fight'); page.click('.sheet [data-act="chipSave"]'); page.wait_for_timeout(300)
    ok('Checking what this involves…' in view(page), "Shows it's checking the new must-do")
    page.wait_for_timeout(2500)
    v = view(page)
    ok(any(c.get('read', {}).get('must') == ['A bull fight'] and 'Must-do: A bull fight' in c.get('brief', '') for c in calls), "Asked the AI about the new must-do")
    ok('Bullfight' in v and 'About £35 each' in v, "Shows what it understood and a rough price")
    ok(page.evaluate("__t.aiMust('A bull fight').search[1]") == 'praça de touros', "Keeps the AI's search words, local name included")

    # 3. invite: Copy stays inside the link box
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('invite')"); page.wait_for_timeout(300)
    box = page.evaluate("""(() => { const b = [...document.querySelectorAll('#view button')].find(x => /Copy/.test(x.textContent)); const r = b.getBoundingClientRect(), pr = b.parentElement.getBoundingClientRect(); return [r.right, pr.right, r.left, pr.left]; })()""")
    ok(box[0] <= box[1] + 0.5 and box[2] >= box[3], f"Copy sits inside the link box ({box})")

    # 4. Home's Next card: the button keeps which item it's for (it opened an empty box)
    ok('data-sheet="phedit" data-arg="a1_0"' in page.evaluate("__t.linkAttr('sheet:phedit:a1_0')"), "Choose keeps the item (sheet:phedit:a1_0)")
    ok('data-act="settleOk" data-arg="p3"' in page.evaluate("__t.linkAttr('act:settleOk:p3')"), "Confirm keeps who paid (act:settleOk:p3)")
    ok(page.evaluate("__t.linkAttr('go:results')") == 'data-go="results"', "Plain links unchanged")
    page.evaluate("""(() => { const st = __t.st; st.added[1] = (st.added[1] || []).concat([{n:'A bull fight', s:'Not found yet. Tap to find it or add your own.', p:0, i:'star', must:true, nf:true, phm:'A bull fight', what:'a bull fight'}]); __t.go('todo'); })()""")
    page.wait_for_timeout(300)
    btn = page.locator('#view [data-sheet="phedit"]')
    ok(btn.count() >= 1, "The to-do list has the bull fight's Choose")
    if btn.count():
        btn.first.click(); page.wait_for_timeout(300)
        ok('We couldn’t find a bull fight' in page.inner_text('.sheet'), "Choose opens the box for that must-do")
        page.evaluate("__t.st.sheet = null; __t.render()")

    # 5. reminders are real: the share sheet (or WhatsApp) with the invite link
    page.evaluate("(() => { window.__shared = []; navigator.share = async d => { window.__shared.push(d.text); }; return true; })()")
    page.evaluate("__t.go('results')"); page.wait_for_timeout(300)
    v = view(page)
    ok('Remind them' not in v and 'Send a reminder' in v, "Results: Send a reminder, not a pretend Remind them")
    page.click('#view [data-act="remindPoll"]'); page.wait_for_timeout(400)
    sh = page.evaluate("window.__shared")
    ok(len(sh) == 1 and sh[0].startswith('Reminder:') and 'hurrahapp.com' in sh[0], f"It shares a reminder with the invite link ({sh[:1]})")
    html = open('index.html', encoding='utf-8').read()
    ok('data-toast="Reminder sent.' not in html and 'We remind the rest for you' not in html and 'We remind anyone who hasn’t answered two days before' not in html, "No claims that we remind people for them")


    # 7 and 8. friends' cost basis and clear counts, as the real app (real guest list)
    page.evaluate("__t.st.members = []; __t.st.orgName = 'Brian'; __t.render()"); page.wait_for_timeout(200)
    n = page.evaluate("__t.INV()")
    page.evaluate("__t.go('results')"); page.wait_for_timeout(300)
    v = view(page)
    hon = page.evaluate("__t.PN('TS')")
    ok(f"of {n} have answered" in v, f"Results: {n} invited, the guest of honour included, not counting you; waiting on {hon} and {n - 1} more")
    page.evaluate("__t.go(__t.homeScreen())"); page.wait_for_timeout(300)
    hv = view(page)  # screens review (27 Dec): with a to-do, NEXT shows it; with none, Home says who it's waiting on
    ok(('waiting on' in hv.lower()) or ('NEXT' in hv.upper() and 'if all' in hv), "Home: waiting on Tom and N more, or the next to-do with the price on the poster")
    gc = page.evaluate("__t.SH.gCost()")  # 27 Dec: the cost basis is in How it's made up
    going = page.evaluate("__t.C().going")
    ok(f"If all {going} come." in gc and "Brian confirms your final cost when the guest list is locked." in gc.replace('&#39;', "'"), "Friends' preview: what the cost is based on, and Brian confirms it")
    each = page.evaluate("__t.invitePublic().cost.each")
    ok(f"£{each}" in gc or f"£{each:,}" in gc, f"The preview shows the same figure as the friends' page (£{each})")
    ok("Sam" not in re.sub(r'<[^>]+>', '', page.evaluate("__t.SH.gplan()")), "No hard-coded Sam in the friends' plan sheet")
    ok(page.evaluate("__t.invitePublic().going") == going, "The invite tells the friends' page how many are going")

    # 6. a weekend someone can't make says so (real guest list: one friend, yes to one weekend and no to the rest)
    page.evaluate("""(() => { const w = __t.pollList(); const weeks = {}; w.forEach((x, i) => { weeks[x] = i === 0 ? 'yes' : 'no'; }); __t.st.members = [{id:'m1', name:'Sam', rsvp:'yes', answers:{weeks}}]; __t.render(); })()""")
    page.evaluate("__t.go('results')"); page.wait_for_timeout(300)
    v = view(page)
    ok('· 1 can’t' in v, "A weekend someone can't make says so, not 'No answers' (one row per weekend, 27 Dec)")
    ok(not errs, f"No page errors {errs[:3]}")
    b.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
raise SystemExit(1 if fails else 0)
