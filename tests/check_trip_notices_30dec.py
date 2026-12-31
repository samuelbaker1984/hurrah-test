"""Trip notifications (B268; week plan part 3): the words, the times in the place's own morning, surprises never named, and the settings.
The sending itself is on our server (hurrah-app: take_due_notices and the notify function)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import check_trip_real_29dec as T
from common import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
with sync_playwright() as p:
    g, s = T.real(p); pg = T.opened(g, s, '2027-04-01'); E = pg.evaluate
    L = E("__t.tripNotices()"); print(json.dumps(L, indent=1, ensure_ascii=False))
    ok([x['key'] for x in L] == ['day0', 'day1', 'day2', 'settle'], f"one each morning and one to settle up ({[x['key'] for x in L]})")
    ok(L[0]['at'].startswith('2027-05-14T0') and L[3]['at'] == '2027-05-17T09:00:00.000Z', f"on the right days: 14 May to the day after the last, 10:00 UK time ({L[0]['at']}, {L[3]['at']})")
    ok(all('06:00' <= x['at'][11:16] <= '09:00' for x in L[:3]), "in the morning, never overnight")
    ok(L[0]['title'] == 'Nadia’s hen do starts today' and L[1]['title'] == 'Nadia’s hen do: day 2 of 3' and L[3]['title'] == 'Settle up for Nadia’s hen do', "titles")
    first = E("(() => { const [k, x] = __t.dayItems(1).find(([k, x]) => k !== 'stay' && x && !x.nf && !x.loose); return [k, x.n0 || x.n]; })()"); nm = first[1].split(':')[0]; ok(nm in L[1]['body'], f"the day's things are named ({nm})"); ok(all(len(x['title']) <= 80 and len(x['body']) <= 240 for x in L), "within what our server takes"); ok(not any(w in json.dumps(L) for w in ('£', 'undefined', 'null', 'NaN')), "no prices")
    E("([k, n]) => { __t.st.surp = {[k]: {n}}; }", first); M = E("__t.tripNotices()"); ok(nm not in M[1]['body'] and 'a surprise' in M[1]['body'], "a surprise is never named")
    # time zones
    for w, c, z, at in (('Las Palmas', 'Spain', 'Atlantic/Canary', '08:00'), ('Krakow', 'Poland', 'Europe/Paris', '07:00'), ('Athens', 'Greece', 'Europe/Athens', '06:00'), ('Lisbon', 'Portugal', 'Europe/Lisbon', '08:00'), ('Tenerife', 'Spain', 'Atlantic/Canary', '08:00')):
        r = E("([w, c]) => { __t.st.d.uk = false; __t.st.d.where = w; __t.st.d.country = c; const z = __t.tzNm(); return [z, __t.atIn(new Date(2027, 4, 15), 9, z).toISOString().slice(11, 16)]; }", [w, c]); ok(r == [z, at], f"09:00 in {w} in May ({r})")
    r = E("(() => { __t.st.d.where = 'Las Vegas'; __t.st.d.country = 'United States'; __t.st.swaps = {}; __t.st.found = {ll: [36.1, -115.1]}; return [__t.tzNm(), __t.atIn(new Date(2027, 4, 15), 9, null).toISOString()]; })()"); ok(r[0] is None and r[1].startswith('2027-05-15T1'), f"a place with no zone listed: morning by its position ({r})")
    pg.close()
    # nothing before locking, for the samples, or on a friend's phone
    pg = T.opened(g, s, '2027-04-01'); E = pg.evaluate; ok(E("(() => { __t.st.locked = false; const n = __t.tripNotices().length; __t.st.locked = true; __t.st.example = true; const m = __t.tripNotices().length; __t.st.example = false; __t.st.friendOf = 'x'; const f = __t.tripNotices().length; __t.st.friendOf = null; return n + m + f; })()") == 0, "none before locking, for the example, or from a friend's phone"); pg.close()
    # the app is told, once a trip ID exists; the settings
    pg = T.opened(g, s, '2027-04-01'); E = pg.evaluate
    E("(() => { window.__sent = []; window.__on = []; window.hurrahPush = {enable: async () => true, depReminder: () => {}, trip: (id, L) => window.__sent.push([id, L.length]), tripOn: v => window.__on.push(v)}; __t.st.tripId = 'T1'; __t.st.started = true; __t.st.notif = 'yes'; __t.render(); __t.sheet('acct'); })()"); pg.wait_for_timeout(200)
    ok(E("window.__sent.at(-1)") == ['T1', 4], "the app hands the list to our server"); pg.click('.sheet [data-arg="notif"]'); pg.wait_for_timeout(150); t = pg.inner_text('.sheet'); ok('Trip reminders' in t and 'On' in t, "Trip reminders in the account menu")
    pg.locator('.sheet [data-act="tripRem"]').click(); pg.wait_for_timeout(150); ok(E("window.__on.at(-1)") is False and pg.locator('.sheet [data-act="tripRem"]').get_attribute('aria-checked') == 'false', "and it turns off")
    E("__t.openNotice('day', '1')"); pg.wait_for_timeout(200); ok(E("[__t.st.screen, __t.st.itDay]") == ['itin', 1], "tapping a morning's opens that day"); E("__t.openNotice('settle')"); ok(E("__t.st.screen") == 'settle', "tapping settle up opens Settle up"); ok(not pg.errs, f"no page errors ({pg.errs[:2]})"); pg.close()
    # a friend's phone: asked once, and never with the organiser's own choices
    pg = T.opened(g, s, '2027-04-01'); E = pg.evaluate
    E("""(() => { window.__on = []; window.hurrahPush = {enable: async () => true, depReminder: () => {}, trip: () => window.__bad = 1, tripOn: v => window.__on.push(v)}; __t.st.notif = null; __t.st.tripRem = null; const {stack, sheet, ...o} = __t.st; o.notif = 'yes'; o.tripRem = false; const m = o.members[0]; __t.openFriend({id: 'T1', state: JSON.parse(JSON.stringify(o)), member: m, members: o.members, hon: null, hon2: null, pay: null}); __t.render(); })()"""); pg.wait_for_timeout(300)
    ok(E("[__t.st.notif, __t.st.tripRem]") == [None, None], "a friend starts with their own choice, not the organiser's"); ok(pg.locator('[data-tripask]').count() == 1, "they're asked on Home")
    pg.locator('[data-tripask] [data-act="tripRem"]').click(); pg.wait_for_timeout(250); ok(E("[__t.st.notif, window.__on.at(-1)]") == ['yes', True] and pg.locator('[data-tripask]').count() == 0, "Yes turns it on, and the question goes")
    E("__t.sheet('acct')"); pg.wait_for_timeout(150); ok('Trip reminders' in pg.inner_text('.sheet') and 'Answers and deposits' not in pg.inner_text('.sheet'), "their account menu has Trip reminders only"); ok(not E("window.__bad"), "a friend's phone never sets the group's list"); ok(not pg.errs, f"no page errors ({pg.errs[:2]})"); pg.close(); g.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
