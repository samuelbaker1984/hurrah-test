"""Numbers and wording that must agree across the journey (6 Dec consistency audit).

Checks every organiser and friend screen at every stage for:
- the same headcount and price for the organiser and a friend at the same point,
- the group size from the brief carried through unchanged,
- an exact date in the brief asking the group to confirm that date, not to pick weekends,
- no euros anywhere on a UK do,
- no broken text (NaN, '1 weekends', 'the other 1', 'about £0 per person' and so on).
"""
import re

import common
from common import new_page, sync_playwright

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def T(page):
    return page.evaluate("(() => { const sh = document.querySelector('.sheet'); const v = document.getElementById('view');"
                         " return (sh ? sh.innerText : v.innerText).replace(/\\n+/g, ' | '); })()")


def ev(page, js, wait=220):
    try:
        page.evaluate(js); page.wait_for_timeout(wait); return True
    except Exception:
        return False


ORG = [('home', "__t.st.sheet = null; __t.tabTo('home')"), ('todo', "__t.st.sheet = null; __t.st.screen = 'todo'; __t.render()"),
       ('plan', "__t.st.sheet = null; __t.go('plan')"), ('itin', "__t.st.sheet = null; __t.tabTo('itin')"),
       ('group', "__t.st.sheet = null; __t.tabTo('group')"), ('bills', "__t.st.sheet = null; __t.tabTo('bills')"),
       ('kitty', "__t.st.sheet = null; __t.tabTo('kitty')"), ('invite', "__t.st.sheet = null; __t.go('invite')"),
       ('results', "__t.st.sheet = null; __t.go('results')"), ('lock', "__t.st.sheet = null; __t.go('lock')"),
       ('money', "__t.st.sheet = null; __t.go('money')"), ('settle', "__t.st.sheet = null; __t.go('settle')"),
       ('bookings', "__t.st.sheet = null; __t.go('bookings')"), ('share', "__t.go('plan'); __t.st.sheet = 'share'; __t.render()")]
FR = [('phome', "__t.st.sheet = null; __t.tabTo('home')"), ('pitin', "__t.st.sheet = null; __t.tabTo('itin')"),
      ('pbills', "__t.st.sheet = null; __t.tabTo('bills')"), ('pkitty', "__t.st.sheet = null; __t.tabTo('kitty')"),
      ('pcost', "__t.st.sheet = null; __t.go('pcost')"), ('pgoing', "__t.st.sheet = 'pgoing'; __t.render()"),
      ('gplan', "__t.st.sheet = 'gplan'; __t.render()")]
BAD = re.compile(r"NaN|undefined|\bnull\b|\[object|within 0 km|about £0 per person|\b1 weekends\b|the other 1\b|"
                 r"\b1 people\b|\b1 friends\b|£-|€-|£0\.00 paid|You’s|You's")


def walk(page, stages, screens, jump):
    out = []
    for k in stages:
        ev(page, f"__t.ACT.{jump}({k})", 450)
        for name, js in screens:
            if ev(page, js):
                out.append((k, name, T(page)))
    return out


def build(page, brief):
    page.click('[data-go="brief"]'); page.fill('#notes', brief); page.wait_for_timeout(200)
    page.click('#buildBtn'); page.wait_for_timeout(900)
    playback = T(page)
    for _ in range(4):
        sel = page.locator('[data-act="mustSel"]')
        if not sel.count():
            break
        sel.first.click(); page.wait_for_timeout(150)
    if page.locator('[data-act="honPick"]').count(): page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(500)
    if page.locator('[data-act="travelPick"][data-arg="train"]').count():  # UK trips ask how everyone's getting there first (v74 test 383)
        page.locator('[data-act="travelPick"][data-arg="train"]').first.click(); page.wait_for_timeout(600)
    if page.evaluate("__t.st.screen") == 'flights':
        fl = page.locator('[data-act="useFlight"]')
        if fl.count():
            fl.first.click()
        else:
            for a in ['flLater', 'travel']:
                loc = page.locator(f'[data-act="{a}"]')
                if loc.count():
                    loc.first.click(); page.wait_for_timeout(400)
        page.wait_for_timeout(600)
    for _ in range(60):
        if page.evaluate("__t.st.screen") == 'plan':
            break
        page.wait_for_timeout(500)
    plan = T(page)
    page.locator('[data-act="save"]').first.click(); page.wait_for_timeout(300)
    page.locator('[data-act="signin"]').first.click(); page.wait_for_timeout(400)
    return playback, plan


def no_bad(snaps, label):
    bad = [(k, n, m.group(0), t[max(0, m.start() - 50):m.end() + 20]) for k, n, t in snaps for m in [BAD.search(t)] if m]
    ok(not bad, f"{label}: no broken text on {len(snaps)} screens {bad[:3]}")


with sync_playwright() as p:
    # 1. The sample do: organiser and friend see the same headcount and price at the same point.
    b, page, errs = new_page(p)
    org = {}
    for tk in range(3, 8):
        ev(page, f"__t.ACT.timeTo({tk})", 450)
        ev(page, "__t.tabTo('group')"); home = T(page)  # screens review (27 Dec): once locked, Home's poster has the price and deposit, Group the headcount
        ev(page, "__t.go('money')"); money = T(page)
        ev(page, "__t.go('lock')"); lock = T(page)
        ev(page, "__t.sheet('lockHow')"); lock += ' ' + ' '.join(page.locator('#lockWhat').all_inner_texts()); ev(page, "(() => { __t.st.sheet = null; __t.render(); })()")  # 29 Dec: Lock's card is one line; what each pays if all come is in How it's worked out
        g = re.search(r'(\d+) (?:going|went)', home); e = re.search(r'How it’s worked out[\s|]*£([\d,]+(?:\.\d\d)?) each', money, re.I); e = e and str(int(float(e.group(1).replace(',', '')) + 0.5))
        lk = re.search(r'(\d+) (?:going|went)(?: · \d+ maybe)?(?: · \d+ not answered yet)?(?: · (\d+) paying)? · £([\d,]+) each', lock)
        org[tk] = (g and g.group(1), e)
        lkAll = re.search(r'If all \d+ came: about £([\d,]+) each', lock)  # 26 Dec (personas 8): Lock prices the yeses, with "if all N came" as its own line
        ok(lk is not None and lk.group(1) == org[tk][0] and (lk.group(3) == org[tk][1] or (lkAll is not None and lkAll.group(1).replace(',', '') == org[tk][1])),
           f"Organiser stage {tk + 1}: Home, Money and Lock agree ({org[tk]} vs {lk and lk.groups()})")
        ln = re.search(r'Locking now counts the (\d+) going[^:]*: about £([\d,]+) each', lock)  # rec 4 (25 Dec): before locking the price is the planned group's; the friend's locked price is what locking counts
        if ln: org[tk] = (ln.group(1), ln.group(2))
    snaps = walk(page, range(8), ORG, 'timeTo')
    no_bad(snaps, "Sample, organiser")
    ok(not errs, f"No page errors (sample organiser): {errs}")
    b.close()

    b, page, errs = new_page(p)
    page.goto(common.BASE + '?invite'); page.wait_for_timeout(500)
    for tk, pk in [(3, 1), (3, 2), (5, 3), (6, 4), (7, 5)]:  # deposit stage = just after locking (supplier quotes, which now count, come later)
        ev(page, f"__t.ACT.pTimeTo({pk})", 450)
        ev(page, "__t.tabTo('home')"); home = T(page)
        g = re.search(r'(\d+) (?:going|went), including you', home); e = re.search(r'About £([\d,]+) · Based on (\d+) going', home)
        if e:
            ok(e.group(1) == org[tk][1] and e.group(2) == org[tk][0],
               f"Friend stage {pk + 1}: price and headcount match the organiser ({e.groups()} vs {org[tk]})")
        if pk < 4:  # screens review (27 Dec): Who's going is a row before the trip; on the trip and after, Home is the day and what to pay
            ok(g is not None and g.group(1) == org[tk][0], f"Friend stage {pk + 1}: 'going' count matches the organiser ({g and g.group(1)} vs {org[tk][0]})")
        else:
            ok(('You’re going' if pk == 4 else 'You went') in home, f"Friend stage {pk + 1}: the poster says {'You’re going' if pk == 4 else 'You went'}")
    snaps = walk(page, range(6), FR, 'pTimeTo')
    no_bad(snaps, "Sample, friend")
    ok(not errs, f"No page errors (sample friend): {errs}")
    b.close()

    # 2. A group of 6 with an exact date: 6 everywhere, and the group is asked to confirm that date.
    b, page, errs = new_page(p)
    playback, plan = build(page, "Rob's stag, 6 of us, Amsterdam, on 17th Dec for 3 nights, about £1,000 each including flights from London.")
    ok('6 people, including you and Rob' in playback, "Brief read back: 6 people, including you and Rob")
    ok('17 DECEMBER' in plan.upper() and '17 DECEMBER 2027' not in plan.upper(), "Plan header shows 17 December, this year (on 4 Dec the 17th is still ahead; rec 2, 25 Dec)")
    ev(page, "__t.tabTo('home')"); home = T(page)
    ok(('6 people' in home or 'all 6 come' in home) and 'Check 17 December with the group' in home, "Home: 6 people, and a to-do to check 17 December with the group")
    page.evaluate("__t.go('poll')"); page.wait_for_timeout(300); poll = T(page)
    ok('Check the date with the group' in poll and 'Tick 2' not in poll, "Weekends step asks to check the date, not to tick 2 to 4 weekends")
    sel = page.evaluate("(__t.st.poll || []).length")
    ok(sel == 1, f"Only the 17 December weekend is ticked ({sel})")
    nxt = page.locator('#view .btn:not([disabled])').filter(has_text=re.compile('invite|Next|Save|Continue', re.I))
    ok(nxt.count() > 0, "Can carry on with 1 weekend ticked")
    page.evaluate("__t.st.pollSaved = true; __t.st.invEdit = true; __t.go('invite')"); page.wait_for_timeout(300); inv = T(page) + ' ' + page.input_value('#invMsg')  # 10 Dec: the message opens with Change the message  # the message is now an editable box
    ok('say if you can make it' in inv and 'which weekends' not in inv,  # B256 (22 Dec): the 'N people in all' line went with Who's answered until locking
       "Invite asks if they can make it (not which weekends) and says 6 people in all")
    ok(not re.search(r'\b(?:8|14) people\b', home + inv + playback), "No other group size appears")
    snaps = walk(page, range(1, 8), ORG, 'timeTo')
    no_bad(snaps, "Group of 6, organiser")
    multi = [(k, n) for k, n, t in snaps if re.search(r'You offered \d+ weekends|which weekends', t)]
    ok(not multi, f"No stage talks about several weekends for an exact date {multi[:4]}")
    ok(page.evaluate("__t.st.date") == '17–20 December', "Jumping to 'dates agreed' keeps 17 December")
    ev(page, "__t.ACT.pTimeTo(0)", 450); g = T(page)
    ok('Are you in?' in g, "Friend's invite asks 'Are you in?' (B326.11)")
    after = [t for k, n, t in snaps if n == 'results' and 'Dates agreed' in t]
    ok(all('You offered 1 weekends' not in t for t in after) and (not after or any('You asked the group about' in t for t in after)),
       "Results after the date: 'You asked the group about …', not 'You offered 1 weekends'")
    sizes = sorted({int(m.group(1)) for k, n, t in snaps for m in re.finditer(r'(\d+) people in all', t)})
    ok(sizes in ([], [6]), f"Every 'people in all' says 6 ({sizes})")
    ok(not errs, f"No page errors (group of 6): {errs}")
    b.close()

    # 3. A UK do: pounds only, for the organiser and a friend, at every stage.
    b, page, errs = new_page(p)
    build(page, "Dan's stag, 10 of us, Newcastle in May, 2 nights, £250 each. He wants go-karting.")
    snaps = walk(page, range(1, 8), ORG, 'timeTo')
    eu = [(k, n, t[max(0, t.find('€') - 40):t.find('€') + 20]) for k, n, t in snaps if '€' in t or re.search(r'\beuros?\b|\bEUR\b|\bIBAN\b', t)]
    ok(not eu, f"UK do, organiser: no euros on {len(snaps)} screens {eu[:3]}")
    no_bad(snaps, "UK do, organiser")
    fsn = walk(page, range(6), FR, 'pTimeTo')
    eu = [(k, n, t[max(0, t.find('€') - 40):t.find('€') + 20]) for k, n, t in fsn if '€' in t or re.search(r'\beuros?\b|\bEUR\b|\bIBAN\b', t)]
    ok(fsn and 'Newcastle' in ' '.join(t for _, _, t in fsn), "Friend view shows the Newcastle do")
    ok(not eu, f"UK do, friend: no euros on {len(fsn)} screens {eu[:3]}")
    no_bad(fsn, "UK do, friend")
    ok(not errs, f"No page errors (UK do): {errs}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
