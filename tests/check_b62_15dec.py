"""B62–B64 (Samuel's Tallinn stag, 15 Dec 18:26; "Do it now") and B78 (an idea they take is must-dos):
B62 the number of people is its own chip on page 1, amber with a tap to add when the brief doesn't say;
B63 page 2 doesn't ask whether the budget includes flights once page 1 has settled it (the Budget chip, or typed over a chat);
B64 page 2 never asks "Which do you mean?": every must-do shows our reading with Change and Remove, the organiser's
own words kept when they say more than our option, and nothing to confirm before building."""
import sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

TALLINN = "Stag do in Tallinn, in September, 3 nights. We want a proper party weekend: a boat party and medieval Old Town dinner, plus a good dinner and a night out."

def chips(page):
    return page.evaluate("[...document.querySelectorAll('#view .chip')].map(c => c.innerText.replace(/\\s+/g, ' ').trim())")

def amber(page, start):
    return page.evaluate(f"[...document.querySelectorAll('#view .chip')].filter(c => c.innerText.trim().startsWith({start!r})).map(c => getComputedStyle(c).backgroundColor)")

def to_p2(page):
    tap(page, "#buildBtn", wait=1500)
    if page.locator('[data-act="honPick"]').count(): tap(page, '[data-act="honPick"][data-arg="0"]')
    for _ in range(20):
        if page.evaluate("__t.st.screen") == 'playback': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(300)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.set_viewport_size({'width': 360, 'height': 800})
    E = page.evaluate
    # B62: Tallinn has no headcount: People is amber with a tap to add
    tap(page, '[data-go="brief"]'); page.fill("#notes", TALLINN); page.wait_for_timeout(500)
    cs = chips(page)
    ok('Who: The stag do' in cs, f"Who shows the stag do on its own ({cs[:3]})")
    ok('People? Add it' in cs, f"People is asked for on page 1 ({cs[:3]})")
    ok(amber(page, 'People') == ['rgb(254, 243, 199)'], f"the People chip is amber ({amber(page, 'People')})")
    tap(page, '#view .chip:has-text("People")', wait=400)
    ok('How many people in total' in page.inner_text('.sheet'), "tapping it opens the headcount")
    tap(page, '[data-act="setN"][data-arg="12"]', wait=200); tap(page, '[data-act="nDone"]', wait=400)
    cs = chips(page)
    ok('People: 12 people' in cs, f"12 people now shows on page 1 ({cs[:3]})")
    # B63: budget set on page 1 with the sheet as shown ("Including flights" picked) is settled
    tap(page, '#view .chip:has-text("Budget")', wait=400)
    ok(page.locator('[data-act="budFl"]').count() == 0, "B85 (replaces B63's page 1 half): page 1's budget sheet has no flights choice")
    page.fill('#budv', '2000'); tap(page, '[data-act="budSave"]', wait=400)
    cs = chips(page)
    ok(any(c == 'Budget: £2,000 each' for c in cs), f"B85: page 1 says the budget, nothing about flights ({[c for c in cs if c.startswith('Budget')]})")
    to_p2(page)
    v = page.inner_text('#view')
    ok('How many people' not in v, "page 2 doesn't ask how many people (B62)")
    ok(v.count('include flights?') == 1, "B85: page 2 asks once whether the budget includes flights")
    tap(page, '#view [data-act="budFl"][data-arg="in"]', wait=300); v = page.inner_text('#view')
    ok('include flights?' not in v and '£2,000 each, including flights' in v, "B63/B85: once answered, page 2 shows the answer and doesn't ask again")
    # B64: no asking which they meant; our reading with Change and Remove, their own words kept
    ok('Which do you mean' not in v and 'Best guess' not in v and 'Is this right?' not in v, "no 'Which do you mean?' or 'Best guess' on page 2")
    ok(page.locator('#view [role="radio"]').count() == 0, f"no option lists open ({page.locator('#view [role=radio]').count()} radios)")
    ok('Medieval Old Town dinner' in v, "the medieval dinner keeps their words")
    ok(v.count('Dinner out') == 1, f"'Dinner out' once, for the good dinner ({v.count('Dinner out')})")
    ok(page.locator('#view [data-act="mustOpen"]').count() == 4 and page.locator('#view [data-act="mustDrop"]').count() == 4, "each of the 4 must-dos has Change and Remove")
    ok(E("__t.unconfirmed().length") == 0 and not E("__t.missingBits()"), f"nothing left to confirm ({E('__t.missingBits()')})")
    ok(page.locator('#view [data-act="toPlan"]').count() == 1 and page.locator('#view button.btn[disabled]').count() == 0, "Build the plan is ready")
    # Change still offers the other options, without asking
    tap(page, '#view [data-act="mustOpen"][data-arg="Medieval Old Town dinner"]', wait=300)
    v2 = page.inner_text('#view')
    ok('Tap another option to change it.' in v2 and 'Private chef' in v2 and 'Which do you mean' not in v2, "Change lists the other options without asking")
    tap(page, '#view [data-act="mustSel"][data-arg="Medieval Old Town dinner|chef"]', wait=300)
    ok('Private chef' in page.inner_text('#view') and page.locator('#view [role="radio"]').count() == 0, "picking one closes the list and shows it")
    # same page whatever the reader: an AI answer only fills in the description
    E("__t.st.d.mustSel = {}")
    o = E("JSON.stringify(__t.mustOpt('Dinner'))")
    ok('Dinner out' in o, f"a plain 'Dinner' reads as Dinner out ({o[:80]})")
    ok(not E("__t.mustSaysMore('Good dinner', 'Dinner out')") and E("__t.mustSaysMore('Medieval Old Town dinner', 'Dinner out')"), "only extra words of their own keep their wording")
    ok('cannabis' in E("JSON.stringify(__t.mustOpt('Cannabis cafe'))"), "blocked must-dos still say we don't plan them")
    # B63 over a chat: "before flights" typed in the notes is kept
    E("__t.st.chatD = __t.parse('Stag in Prague in May, 10 of us, 3 nights'); __t.st.notes = 'Budget £400 each before flights'; __t.st.ov = {}")
    ok(E("__t.effD().incl") is False, f"'before flights' typed over a chat is kept ({E('__t.effD().incl')})")
    # B78: an idea from "Not sure what to do yet?" that they take is their must-dos (Samuel's Benidorm test, 19:14)
    BEN = "Hen do in Benidorm, in August, 2 nights. We want an active weekend: an escape room and boat trip to Benidorm Island, plus a good dinner and a night out."
    E(f"__t.st.chatD = null; __t.st.ov = {{}}; __t.st.notes = {BEN!r}; __t.st.ideaText = __t.st.notes; __t.st.fromIdea = true; __t.st.d = __t.effD(); __t.st.d.mustSel = {{}}; __t.st.screen = 'playback'; __t.render()")
    page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Our suggestion' not in v and 'MUST-DOS AND SUGGESTIONS' not in v.upper() and 'Escape room' in v, "B78: an idea they took shows as must-dos, with no 'Our suggestion' labels")
    ok(not errs, f"no console errors ({errs[:2]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
