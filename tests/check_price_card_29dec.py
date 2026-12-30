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
  c.querySelectorAll('*').forEach(e => { const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()); const fs = parseFloat(getComputedStyle(e).fontSize), b = e.getBoundingClientRect(); if (!b.width) return; if (own && fs < 13) small.push([e.textContent.trim().slice(0, 20), fs]); if (own && (b.right > r.right - 8 || b.left < r.left + 8 || e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline')) cut.push(e.textContent.trim().slice(0, 30)); });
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
        # B326.2: the lines add up to the price, whatever the state
        def adds(t, name):
            L = [x.strip() for x in t.split('\n') if x.strip()]; tot = int(re.search(r'About £([\d,]+)', t).group(1).replace(',', '')); v = [int(x[1:].replace(',', '')) for x in L[L.index(next(x for x in L if x.startswith('About'))) + 1:] if re.fullmatch(r'£[\d,]+', x)]; ok(sum(v) == tot, f"{name} at {w}: the lines add up to £{tot} ({v})"); return L
        E(SET, {'d': {'hi': al - 39, 'lo': al - 39}}); t = card(page, 'over', w); L = adds(t, 'over')
        ok('£39 over' in L and f"About £{al:,}" in L and any('share' in x for x in L) and 'Where you stay' in L and 'Food' in L and 'Flights' in L and 'Kitty' not in t and page.locator('[data-pricecard] .btn').count() == 0, f"over: the price, the gap and one line for each part ({L})")
        for k in ('stay', 'do', 'food', 'hon'):
            q = page.locator(f'[data-pricecard] [data-arg="{k}"]')
            if not q.count(): continue
            said = [x for x in q.inner_text().split('\n') if x.startswith('£')][0]; q.click(); page.wait_for_timeout(200); u = page.inner_text('.sheet'); ok(u.count(said) >= 1 and 'NaN' not in u and 'undefined' not in u, f"{k}: a tap says how {said} is worked out"); E(SET, {})
        page.locator('[data-budbar="over"]').click(); page.wait_for_timeout(250); u = page.inner_text('.sheet'); ok('take out' in u.lower() or 'Take out' in u or 'keep my plan' in u, "over: the button opens Make it cheaper"); E(SET, {})
        E(SET, {'d': {'hi': al, 'lo': al}}); t = card(page, 'on it', w); ok('Right on budget' in t, "exactly on the budget")
        E(SET, {'d': {'hi': al + 19, 'lo': al + 19}}); t = card(page, 'inside', w); ok('£19 to spare' in t and 'over' not in t, f"inside the budget: what's left ({t[:90]!r})"); page.locator('[data-budbar="spare"]').click(); page.wait_for_timeout(250); ok('to spare' in page.inner_text('.sheet'), "what's left opens what you could add"); E(SET, {})
        E(SET, {'d': {'hi': al + 400, 'lo': al + 400}}); t = card(page, 'well inside', w); ok('£400 to spare' in t, "well inside: the gap once")
        E(SET, {'d': {'hi': None, 'lo': None}}); t = card(page, 'no budget', w); ok('over' not in t and 'spare' not in t and 'Change it' in t, "no budget: no gap, and the plan can still be changed"); adds(t, 'no budget')
        E(SET, {'d': {'hi': al - 50, 'lo': al - 50, 'min': True}}); t = card(page, 'a minimum', w); ok(' over' not in t, f"a budget that's a minimum is never 'over' ({t[:160]!r})")
        E(SET, {'d': {'min': False, 'incl': False, 'hi': s - 20, 'lo': s - 20}}); t = card(page, 'flights apart', w); ok('£20 over' in t and 'before flights' in t, f"a budget that leaves flights out compares without them ({t[:120]!r})")
        E(SET, {'d': {'incl': None, 'hi': al - 39}}); page.locator('[data-pricecard] [data-go="flights"]').click(); page.wait_for_timeout(300)
        ok('In your price now' in page.inner_text('#view') and '£120 each' in page.inner_text('#view'), "Flights shows what's in the price"); page.locator('[data-act="flOut"]').click(); page.wait_for_timeout(300)
        ok(E("__t.st.screen") == 'plan' and not E("__t.st.flights"), "Take them out goes back to the plan without them")
        E(SET, {'d': {'hi': s + 50, 'lo': s + 50}}); t = card(page, 'flights to add', w); ok('Flights, not added' in t and 'Add' in t and f'Add flights to see how it compares with your £{s + 50:,} budget.' in t and 'spare' not in t, f"flights to add: no guessed comparison ({t[:200]!r})")
        E(SET, {'d': {'hi': s - 30, 'lo': s - 30}}); t = card(page, 'over before flights', w); ok('£30 over' in t and 'before flights' in t and 'Flights, not added' in t, "already over before flights: said")
        E(SET, {'d': {'incl': True, 'hi': s + 50, 'lo': s + 50}}); t = card(page, 'budget has flights', w); ok('budget includes flights. Add them to see how it compares.' in t, "a budget that includes flights waits for them")
        E(SET, {'d': {'incl': None, 'uk': True, 'country': 'United Kingdom', 'hi': s - 10, 'lo': s - 10}, 'st': {'noFl': True, 'travel': 'train'}}); t = card(page, 'no flights', w); ok('Travel, not included' in t and '£10 over' in t, f"no flights: travel isn't in it ({t[:200]!r})")
        E(SET, {'st': {'honPays': True}}); t = card(page, 'everyone pays', w); ok('share' not in t, "the guest of honour pays too: no line for a share"); adds(t, 'everyone pays')
        E(SET, {'st': {'honPays': False}, 'd': {'name': 'Bartholomew-James', 'hi': 12345, 'lo': 12345}}); t = card(page, 'long name', w); ok('to spare' in t and re.search(r'(His|Her|Their) share', t), "a long name doesn't break the line")
        # the no-drinking and step-free lines stay in the card
        E(SET, {'d': {'name': 'Mike', 'hi': s - 10, 'sober': True}}); card(page, 'no drinking', w)
        # a friend never sees the budget
        E(SET, {'st': {'asFriend': True}}); t = page.inner_text('#view'); ok('Your budget' not in t and 'Get it under' not in t, "a friend never sees the organiser's budget"); E(SET, {'st': {'asFriend': False}})
        # locked
        E("__t.ACT.timeTo(4)"); page.wait_for_timeout(300); E("__t.go('plan')"); t = card(page, 'locked', w); ok(re.search(r'EACH( PERSON)? PAYS', t, re.I) and re.search(r'£[\d,]+', t) and 'Kitty' not in t, f"locked: what each person pays, without the kitty ({t[:200]!r})")
        ok(not errs, f"no page errors at {w} ({errs[:2]})"); b.close()
print('FAILED' if fails else 'ALL PASS', fails); sys.exit(1 if fails else 0)
