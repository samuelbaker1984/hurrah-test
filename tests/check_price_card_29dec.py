"""The price card on the plan (Samuel, 29 Dec, 17:05: the text and links weren't clear; 17:18: "B please", the budget bar; B319, testing log 924):
"About £X each", the budget as a bar with the gap in pounds, one main button when it's over, three equal boxes (Paying, Flights or Travel, Kitty),
two equal buttons; "Take them out" is on the Flights screen. Every state, at 320, 360 and 390 wide."""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import new_page, sync_playwright
fails = 0
def ok(c, m):
    global fails
    print(('PASS ' if c else 'FAIL ') + m); fails += 0 if c else 1
SHOTS = os.environ.get('SHOTS')
SIZES = """(() => { const c = document.querySelector('[data-pricecard]'), r = c.getBoundingClientRect(); const small = [], tight = [], cut = [];
  c.querySelectorAll('*').forEach(e => { const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()); const fs = parseFloat(getComputedStyle(e).fontSize), b = e.getBoundingClientRect(); if (own && fs < 13) small.push([e.textContent.trim().slice(0, 20), fs]); if (own && (b.right > r.right - 8 || b.left < r.left + 8 || e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline')) cut.push(e.textContent.trim().slice(0, 30)); });
  c.querySelectorAll('button').forEach(e => { if (e.getBoundingClientRect().height < 44) tight.push(e.textContent); });
  return {small, tight, cut, wide: document.getElementById('view').scrollWidth > innerWidth}; })()"""
def card(page, name, w):
    page.wait_for_timeout(120); z = page.evaluate(SIZES); ok(not z['small'] and not z['tight'] and not z['cut'] and not z['wide'], f"{name} at {w}: words 13px or more, buttons 44px or more, nothing cut off ({z})")
    if SHOTS: page.add_style_tag(content="#toast,[data-toast],.toast{display:none!important}"); page.evaluate("document.querySelector('[data-pricecard]').scrollIntoView({block: 'center'})"); page.wait_for_timeout(60)
    if SHOTS: page.locator('[data-pricecard]').screenshot(path=f"{SHOTS}/{name.replace(' ', '_')}_{w}.png")
    return page.inner_text('[data-pricecard]')
SET = "o => { Object.assign(__t.st.d, o.d || {}); Object.assign(__t.st, o.st || {}); if (o.fl) { __t.st.flights = o.fl; __t.st.flFor = null; __t.st.flLater = false; } __t.st.sheet = null; __t.go('plan'); }"
def share(page): return page.evaluate("Math.round(__t.share())")
with sync_playwright() as p:
    for w in (320, 360, 390):
        b, page, errs = new_page(p, w=w, h=800); E = page.evaluate
        E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
        base = {'min': False, 'total': False, 'incl': None, 'uk': False, 'country': 'Portugal', 'name': 'Mike'}
        E(SET, {'d': base, 'st': {'noFl': False, 'travel': None, 'autoFit': None, 'locked': False}, 'fl': 120}); s = share(page); al = s + 120
        kp = E("Math.round(__t.kittyPlan())")
        # over the budget, flights in
        E(SET, {'d': {'hi': al - 39, 'lo': al - 39}}); t = card(page, 'over', w)
        ok(f"About £{al:,} each" in t and f"Your budget: £{al - 39:,}" in t and '£39 over' in t and f"Get it under £{al - 39:,}" in t, f"over: the price, the budget, the gap and one button ({t[:120]!r})")
        L = [x.strip() for x in t.split('\n') if x.strip()]
        ok('Mike pays nothing' in L and 'people pay' in t and 'Flights £120' in L and 'In this price' in L, f"over: who pays and the flights in boxes ({L})")
        ok('Kitty' not in t, "B324.1: no kitty before it's set up")
        ok('See the full sum' in L and 'Change flights' in L and 'Take them out' not in t and page.locator('[data-pricecard] .btn').count() == 3, "over: two equal buttons under the main one, no Take them out")
        wd = E("(() => { const x = [...document.querySelectorAll('[data-budbar] [role=img] > span')].map(e => e.getBoundingClientRect().width); return x[1] / (x[0] + x[1]); })()"); ok(abs(wd - 39 / al) < .03 or wd < .06, f"over: the amber part is the overspend ({wd:.3f} of the bar, {39 / al:.3f} of the price)")
        page.locator('[data-pricecard] button', has_text='Get it under').click(); page.wait_for_timeout(250); ok('You could take out' in page.inner_text('.sheet') or 'Nothing to take out' in page.inner_text('.sheet') or 'Or keep my plan' in page.inner_text('.sheet'), "over: the button opens what they could take out")
        E(SET, {}); page.locator('[data-pricecard] button', has_text='full sum').click(); page.wait_for_timeout(250); ok(page.locator('.sheet').count() == 1, "How it's worked out opens")
        # exactly on it, inside it
        E(SET, {'d': {'hi': al, 'lo': al}}); t = card(page, 'on it', w); ok('Right on it' in t and 'Get it under' not in t, "exactly on the budget")
        E(SET, {'d': {'hi': al + 19, 'lo': al + 19}}); t = card(page, 'inside', w); ok('£19 left' in t and 'over' not in t and 'Get it under' not in t, f"inside the budget: what's left, no main button ({t[:90]!r})")
        E(SET, {'d': {'hi': al + 400, 'lo': al + 400}}); t = card(page, 'well inside', w); ok('£400 left' in t and 'under your' not in t, f"well inside: the gap once ({t[:300]!r})")
        # no budget, a minimum
        E(SET, {'d': {'hi': None, 'lo': None}}); t = card(page, 'no budget', w); ok('Your budget' not in t and page.locator('[data-budbar]').count() == 0 and f"About £{al:,} each" in t, "no budget: no bar")
        E(SET, {'d': {'hi': al - 50, 'lo': al - 50, 'min': True}}); t = card(page, 'a minimum', w); ok(page.locator('[data-budbar]').count() == 0 and ' over' not in t, f"a budget that's a minimum is never 'over' ({t[:160]!r})")
        # a budget without flights in it, flights added
        E(SET, {'d': {'min': False, 'incl': False, 'hi': s - 20, 'lo': s - 20}}); t = card(page, 'flights apart', w); ok('£20 over, before flights' in t, f"a budget that leaves flights out compares without them ({t[:120]!r})")
        # take them out, from the Flights screen
        E(SET, {'d': {'incl': None, 'hi': al - 39}}); page.locator('[data-pricecard] button', has_text='Change flights').click(); page.wait_for_timeout(300)
        ok('In your price now' in page.inner_text('#view') and '£120 each' in page.inner_text('#view'), "Change flights shows what's in the price"); page.locator('[data-act="flOut"]').click(); page.wait_for_timeout(300)
        ok(E("__t.st.screen") == 'plan' and not E("__t.st.flights"), "Take them out goes back to the plan without them")
        # flights to add
        E(SET, {'d': {'hi': s + 50, 'lo': s + 50}}); t = card(page, 'flights to add', w); ok('Add flights' in t and 'Not added' in t and f'Add flights to see how it compares with your £{s + 50:,} budget.' in t and page.locator('[data-budbar]').count() == 0, f"flights to add: asked for first, no guessed comparison ({t[:160]!r})")
        E(SET, {'d': {'hi': s - 30, 'lo': s - 30}}); t = card(page, 'over before flights', w); ok('£30 over, before flights' in t and 'Add flights' in t and 'Get it under' in t, "already over before flights: said, with both buttons")
        E(SET, {'d': {'incl': True, 'hi': s + 50, 'lo': s + 50}}); t = card(page, 'budget has flights', w); ok('budget includes flights. Add them to see how it compares.' in t, "a budget that includes flights waits for them")
        # UK, no flights
        E(SET, {'d': {'incl': None, 'uk': True, 'country': 'United Kingdom', 'hi': s - 10, 'lo': s - 10}, 'st': {'noFl': True, 'travel': 'train'}}); t = card(page, 'no flights', w); ok('Travel' in t and 'Not in this price' in t and 'Change flights' not in t and '£10 over' in t, f"no flights: travel isn't in it ({t[:200]!r})")
        # everyone pays; one pays; two guests of honour
        E(SET, {'st': {'honPays': True}}); t = card(page, 'everyone pays', w); ok('Everyone going' in t and 'nothing' not in t, "the guest of honour pays too")
        E(SET, {'st': {'honPays': False}, 'd': {'name': 'Bartholomew-James', 'hi': 12345, 'lo': 12345}}); t = card(page, 'long name', w); ok(('The stag doesn’t' in t or 'The hen doesn’t' in t or 'The guest of honour doesn’t' in t) and '£12,345' in t, "a long name doesn't break the box")
        # the no-drinking and step-free lines stay in the card
        E(SET, {'d': {'name': 'Mike', 'hi': s - 10, 'sober': True}}); card(page, 'no drinking', w)
        # a friend never sees the budget
        E(SET, {'st': {'asFriend': True}}); t = page.inner_text('#view'); ok('Your budget' not in t and 'Get it under' not in t, "a friend never sees the organiser's budget"); E(SET, {'st': {'asFriend': False}})
        # locked
        E("__t.ACT.timeTo(4)"); page.wait_for_timeout(300); E("__t.go('plan')"); t = card(page, 'locked', w); ok(re.search(r'EACH PERSON PAYS', t, re.I) and re.search(r'£[\d,]+', t) and 'Kitty' not in t, f"locked: what each person pays, without the kitty ({t[:200]!r})")
        ok(not errs, f"no page errors at {w} ({errs[:2]})"); b.close()
print('FAILED' if fails else 'ALL PASS', fails); sys.exit(1 if fails else 0)
