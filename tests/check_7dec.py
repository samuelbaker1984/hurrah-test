"""6 Dec tester feedback: 'Must bring' list, group size includes the stag and isn't
changed to 6, exact dates in the plan header, and small groups at every stage."""
import re

from common import new_page, sync_playwright, tap, P1CHIPS

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def screen(page):
    return page.evaluate("__t.st.screen")


BRIEF = ("Rob has asked me to be his best man. I am arranging his stag do. "
         "I am thinking Amsterdam for 3 nights. On 17th Dec. I'm thinking all in will be about £1,000 per person "
         "and if everyone's ok I suggest we pay for Rob between us. Please bring your passport.")

with sync_playwright() as p:
    b, page, errs = new_page(p)
    # the reader puts things to bring in their own list
    d = page.evaluate("__t.parse(\"Hen do in Bath. Bring swimwear for the baths. Everyone bring something pink for Saturday. "
                      "Don't forget your passport. Wear white on Friday.\")")
    print('   bring:', d.get('bring'), '| notes:', d.get('notes'))
    ok(d.get('bring') == ['Swimwear for the baths', 'Something pink for Saturday', 'Passport'], "Reader: things to bring go in 'Must bring'")
    ok(any('white' in n.lower() for n in d.get('notes') or []) and not any('swimwear' in n.lower() for n in d.get('notes') or []), "Reader: other instructions stay as notes")
    # brief screen
    page.click('[data-go="brief"]')
    page.fill('#notes', "Tom's stag, Amsterdam")
    page.wait_for_timeout(300)
    ok('things to bring' in page.inner_text('#view'), "Brief: things to bring can be added (behind 'Add more', 27 Dec)")
    page.fill('#notes', BRIEF)
    page.wait_for_timeout(300)
    ok('Must bring: Passport' in page.evaluate(P1CHIPS), "Brief: picked up 'Must bring: Passport'")
    page.click('#buildBtn'); page.wait_for_timeout(900)
    v = page.inner_text('#view')
    ok('MUST BRING' in v and 'Passport' in v, "What we heard: a 'Must bring' list")
    # add one more thing to bring
    tap(page, '[data-sheet="editchip"][data-arg="bring|new"]', wait=300)
    ok('What should everyone bring?' in page.inner_text('.sheet'), "Add sheet: 'What should everyone bring?'")
    page.fill('#chipv', 'Fancy dress'); tap(page, '.sheet [data-act="chipSave"]', wait=300)
    ok('Fancy dress' in page.inner_text('#view'), "Added 'Fancy dress'")
    # group size
    tap(page, '[data-sheet="editchip"][data-arg="who|1"]', wait=300)
    ok('How many people in total, including you and Rob?' in page.inner_text('.sheet'), "Size sheet says it includes you and Rob")
    page.evaluate("__t.ACT.setN(4)"); page.wait_for_timeout(200)
    tap(page, '.sheet [data-act="nDone"]', wait=300)
    ok('4 people, including you and Rob' in page.inner_text('#view'), "Who: '4 people, including you and Rob'")
    ok('sample group has 6 to 14' not in page.inner_text('#view'), "No note about the sample size")
    for _ in range(4):
        sel = page.locator('[data-act="mustSel"]')
        if not sel.count():
            break
        sel.first.click(); page.wait_for_timeout(200)
    if page.locator('[data-act="honPick"]').count(): page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(500)
    if screen(page) == 'flights':
        page.locator('[data-act="flLater"], [data-act="flBuild"]').first.click(); page.wait_for_timeout(600)
    for _ in range(80):
        if screen(page) == 'plan':
            break
        page.wait_for_timeout(500)
    v = page.inner_text('#view')
    print('   plan header:', v[:200].replace('\n', ' | '))
    ok(screen(page) == 'plan' and '4 PEOPLE' in v.upper() and '6 PEOPLE' not in v.upper(), "Plan header: 4 people")
    ok('17 DECEMBER' in v.upper() and '17 DECEMBER 2027' not in v.upper() and '3 NIGHTS' in v.upper() and 'DATES TO BE AGREED' not in v.upper(), "Plan header: 17 December, 3 nights (this year: on 4 Dec the 17th is still ahead; rec 2, 25 Dec)")
    # small groups at every stage, organiser
    page.locator('[data-act="save"]').first.click(); page.wait_for_timeout(300)
    page.locator('[data-act="signin"]').first.click(); page.wait_for_timeout(400)
    bad = []
    for k in range(8):
        page.evaluate(f"__t.ACT.timeTo({k})"); page.wait_for_timeout(250)
        for tab in ['home', 'itin', 'group', 'bills', 'kitty', 'photos']:
            try:
                page.evaluate(f"__t.tabTo('{tab}')"); page.wait_for_timeout(120)
            except Exception as e:
                bad.append((k, tab, str(e)[:80]))
            t = page.inner_text('#view')
            if re.search(r'\bundefined\b|\bNaN\b|\[object', t):
                bad.append((k, tab, 'broken text'))
    print('   n at stage 8:', page.evaluate("__t.st.d.n"), bad[:5])
    ok(page.evaluate("__t.st.d.n") == 4 and not bad, "A group of 4 works at every stage and tab")
    ok(not errs, f"No page errors (organiser): {errs}")
    b.close()

    # friend: the list shows on their Home; sizes 2-5 have no errors
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.pTimeTo(2)"); page.wait_for_timeout(300)
    page.evaluate("__t.st.d.bring = ['Passport', 'Fancy dress']; __t.st.screen = 'phome'; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok('BRING' in v.upper() and 'Fancy dress' in v, "Friend's Home lists what to bring")
    for n in [2, 3, 5]:
        page.evaluate(f"__t.st.d.n = {n}; __t.render()"); page.wait_for_timeout(150)
        for tab in ['home', 'itin', 'bills', 'kitty', 'photos']:
            page.evaluate(f"__t.tabTo('{tab}')"); page.wait_for_timeout(100)
    ok(not errs, f"No page errors (friend, 2 to 5 people): {errs}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
