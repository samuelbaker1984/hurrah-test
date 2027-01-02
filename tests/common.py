"""Shared Playwright helpers for the hurrah prototype tests.

Run from the repo root: python3 -m http.server 8765 --bind 127.0.0.1 (in the background),
then python3 tests/regression.py. Uses /usr/bin/google-chrome at phone size 390x844.

All outside requests are blocked or mocked, so no test ever writes to the
feedback sheet (Google Form) or hits the map servers.
"""
import json
import re, sys
from urllib.parse import urlparse, parse_qs

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/index.html"
CHROME = "/usr/bin/google-chrome"

# A few fake map results so live searches return something.
FAKE = [
    ("The Old Bell", "pub", 0.001, 0.002),
    ("Grand Hotel", "hotel", 0.002, -0.001),
    ("Riverside Kitchen", "restaurant", -0.002, 0.001),
    ("Axe Arena", "leisure", 0.003, 0.003),
    ("Cookery School", "school", -0.001, -0.003),
    ("Canal Cruises", "tourism", 0.0015, -0.002),
    ("Night Club One", "nightclub", -0.003, 0.002),
    ("Spa House", "spa", 0.0025, 0.0005),
]


def nominatim(route):
    url = route.request.url
    q = parse_qs(urlparse(url).query)
    text = (q.get("q") or [""])[0]
    lat, lon = 51.5072, -0.1276
    out = []
    if q.get("viewbox") or len(text.split()) <= 6:
        for i, (n, t, dy, dx) in enumerate(FAKE):
            out.append({
                "place_id": 1000 + i, "lat": str(lat + dy), "lon": str(lon + dx),
                "display_name": f"{n}, London, England, United Kingdom",
                "name": n, "type": t, "class": "amenity", "importance": 0.5,
                "address": {"city": "London", "country": "United Kingdom", "country_code": "gb"},
            })
    # A plain place-name lookup (no viewbox): return the town itself.
    if not q.get("viewbox"):
        out = [{
            "place_id": 1, "lat": str(lat), "lon": str(lon),
            "display_name": f"{text.title()}, England, United Kingdom",
            "name": text.title(), "type": "city", "class": "place", "importance": 0.8,
            "address": {"city": text.title(), "country": "United Kingdom", "country_code": "gb"},
        }] + out
    route.fulfill(status=200, content_type="application/json", body=json.dumps(out))


def block(route):
    route.abort()


# A fixed answer from our flights server function, in its real shape (tests only: the app never shows made-up fares).
FAKE_FLIGHTS = [
    {"p": 96, "a": "Ryanair", "st": 0, "o1": "18:40", "o2": "21:55", "oA": "STN", "oB": "PMI", "b1": "07:05", "b2": "08:20", "bA": "PMI", "bB": "STN"},
    {"p": 104, "a": "Vueling", "st": 1, "o1": "09:30", "o2": "14:40", "oA": "LGW", "oB": "PMI", "b1": "10:45", "b2": "15:55", "bA": "PMI", "bB": "LGW"},
    {"p": 118, "a": "easyJet", "st": 0, "o1": "06:10", "o2": "09:25", "oA": "LGW", "oB": "PMI", "b1": "19:40", "b2": "20:55", "bA": "PMI", "bB": "LGW"},
    {"p": 125, "a": "TUI", "st": 0, "o1": "16:10", "o2": "19:25", "oA": "LGW", "oB": "PMI", "b1": "12:30", "b2": "13:45", "bA": "PMI", "bB": "LGW"},
    {"p": 131, "a": "easyJet", "st": 0, "o1": "08:45", "o2": "12:00", "oA": "LTN", "oB": "PMI", "b1": "21:30", "b2": "22:45", "bA": "PMI", "bB": "LTN"},
    {"p": 142, "a": "Jet2", "st": 0, "o1": "13:20", "o2": "16:35", "oA": "STN", "oB": "PMI", "b1": "15:10", "b2": "16:25", "bA": "PMI", "bB": "STN"},
    {"p": 164, "a": "British Airways", "st": 0, "o1": "07:15", "o2": "10:30", "oA": "LHR", "oB": "PMI", "b1": "18:05", "b2": "19:20", "bA": "PMI", "bB": "LHR"},
]


# made-up venues: (name, town, km north of the place asked about, deals)
SPAS = [("Testville Hotel & Spa", "Testville", 1, [{"id": 90001, "n": "Testy Spa Day", "p": 60, "s": [[10, 14, None]]}, {"id": 90002, "n": "Testy Twilight", "p": 45, "s": [[17, 20, None]]}]),
        ("Sample Springs Spa", "Samplebury", 3, [{"id": 90003, "n": "Sample Escape", "p": 75}]),
        ("The Mockford Spa", "Mockford", 12, [{"id": 90004, "n": "Mock Morning", "p": 90, "w": "am"}]),
        ("Far Away Spa", "Farton", 48, [{"id": 90009, "n": "Too Far", "p": 20}])]
def spa_list(L, lat, lng, checked="2027-01-02"):
    return {"checked": checked, "venues": [{"slug": re.sub(r"[^a-z]+", "-", n.lower()).strip("-"), "n": n, "t": t, "ll": x if isinstance(x, (list, tuple)) else [round(lat + x / 111.2, 4), lng], "d": d} for n, t, x, d in L]}
def fake_spas(route):
    b = json.loads(route.request.post_data or "{}"); route.fulfill(status=200, content_type="application/json", body=json.dumps(spa_list(SPAS, b.get("lat", 0), b.get("lng", 0))), headers={"Access-Control-Allow-Origin": "*"})
def fake_flights(route):
    try:
        body = json.loads(route.request.post_data or "{}")
    except Exception:
        body = {}
    import datetime
    out = {"ok": True, "at": datetime.datetime.utcnow().isoformat() + "Z", "from": body.get("from"), "to": body.get("to"),
           "out": body.get("out"), "back": body.get("back"), "list": [dict(f, oB=body.get("to") or f["oB"], bA=body.get("to") or f["bA"]) for f in FAKE_FLIGHTS], "conv": None}
    route.fulfill(status=200, content_type="application/json", body=json.dumps(out), headers={"Access-Control-Allow-Origin": "*"})


import os
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "index.html")
REPO = os.environ.get('HURRAH_INDEX') or REPO  # B97: score an older version (git show <commit>:index.html > file)
HOOK = ("window.__t = { evTxt, spaCands, spaFor, spaPx, spaOk, spaWin, spaWhen, spaMin, spaIs, spaAsk, SPAL, sbDealUrl, nopTxt, bookRows, evGen, PAT, gpName, offSeason, saleOf0, saleOf, evFind, evNone, sportNear, ptHas, VTC, ltvKind, CLUBS, DIDX, skPx, skTime, clubLL, p1Near, sightOff, sightW, ptAll, dayPr, slotsOf, evOver, evClear, matchQ, FXV, spaSes, evK, TQI, TQN, vtUnk, ltvRows, bookRows, mustSpread, ownDos, dSub, delBtn, joinUrl, nAns, nTrip, nSet, acIn, depRemInfo, vtRuns, clubOf, evOf, evBest, evBusy, evSk, evLook, evCan, skShow, evLate, ppOf, payGroup, dGo, av, shortNm, planSet, wkCalc, yesIds, goingFor, maybeLeft, planN, dinnerOk, notBowls, nfMust, whoHome, pollList, invitePublic, creditOpen, flTag, flPart, extraOf, mailL, homePx, honIncl, flightsIn, meetLoad, eachNow, verOpen, priceLines, stayEach, stayDiff, STYPES, vtSafe, elsewhere, ptBad, ptPick, ptGrade, spaFirst, spaHotel, spareFits, spareLeft, spareCard, fitUnder, invOut, dtSpan, SPATOP, durTxt, vtDear, ptUnsure, ptNear, trimOwn, mustFirst, affSync, dAlts, dSwap, limOutCard, vCodeOf, isTkt, isTqt, itFlag, rulesCard, titleK, tripNotices, tzNm, atIn, openNotice, openFriend, noBookTxt, fetchP, vtMiss, PMISS, ptSearch, partnerFill, vtNo, vtRuns, vtTwo, vtFar, vtFitTxt, pinK, tripIso, dIso, dIssues, dLoad, dAuto, dList, dCard, agRow, vtQ, setIt, ptAct, shOut, shSent, shIn, pKey, pSlot, myClaims, memKittySync, memPaidSync, paysReal, doReal, gpEach, gpOf, gpN, gpNow, gpTxt, pxTxt, vtTrue, PINF, tripYm, vtWhere, ownPick, nopTxt, NOTEV, nextThing, todayDi, tripOff, syncDay, realDay, countdown, itinBody, openItems, honMember: () => st.honMember, honSep, honOr, jointNames, isJoint, lostSum, outNet, dayLimFix, limDays, limStart, limOk, promBreak, SPAHI, BUSY, holDay, VIBEWD, paidList, outLostL, outLostSum, collected, planChange, upWhen, depFixN: () => st.depFix, doPoster, whereNm, islandOf, chipVals, get st() { return st; }, set st(v) { st = v; }, homePx, flTrip, DEPT, kittyNotIn, kMem, payFor, howKind, owedWhy, lockEach, totalFirm, total, shareOf, kittyPending, kShare, kBal, kSpent, kitTotTxt, pTodos, ROLES, kSpends, ppl, isHon, ansOf, PN, kIn, todos, FXr, extraOf, claimOf, targetOf, xIds, xDueOff, depAmtOf, xPaidOf, xSaidOf, lockBase, inKit, setBk, bkOf, lockedShare, moneyOf, askOff, depDueOff, dueOff, balPaidOf, feeFor, fee, stayRange, stayGuideTxt, stayFloorPP, nights, stayRate, stayPP, hostelRate, skiFloor, spareUp, sbRegion, spaBreak, aiApply, parse, planBudget, lateLand, earlyGo, leaveH, edgeRow, fee, feeFor, depLines, partsCard, ruleFix, fullDate, G2, dayStr, knownFor, dupMust, rowSub, shutFix, holNote, holDay, nyeDay, balRel, depWord, kitTotTxt, mailMsg, askLine, askWhat, LANDMK, sayingPaid, wdClash, farTrip, kSpent, onePay, dueOff, depDueOff, canFor, briefIn, kcOf, kCredit, outs, ROLES, shareIf, avInk, viewOnce, tripDay, planBudget, honIds, draftName, resumeName, get LASTPL() { return LASTPL; }, bkItems, bookOn, knownPlace, mailN, lateN, fewerOf, offerBox, NEXTSTEPS, cxlTxt, arrH, mustSpread, moveTo, budgetFill, allItems, dayItems, WKALL, daysTo, cdText, countdown, payFor, styOfE, isMatch, pItem, actDur, travelH, ppOf, accBad, LATERE, NIGHTRE, SMALLG, PDARK, daySched, hOf, P1C, mustOptB, tellMsg, homeScreen, edgeAuto, dayRules, bigIt, goingTxt, ptAll, ptRank, ptLead, ptBookRows, bkSec, todayDi, mapTownLL, wmapData, planLL,  ACT, tqTag, PARTNERS, ptSearch, noPubAft, mealPx, PLVPX, stayLL, styWant, honDatesOnly, surpriseSaid, honCard, dryHon, nightAsked, weekendsFor, WK, clearHead, soberFix, slotAlt, flCard, flOf, flLine, flShow, flWho, movable, isAct, isGap, evPlanDay, EVERE, overFix, mustSpread, mealMust, SHOWTAG, keyHit, ptPick1, aiFreeNames, GAMBLE, TTAG, TAGK, tagKinds, venueOf, sportMust, groundFits, paidOf, backOf, balPaidOf, setBal, pDueCard, me, saving, creditTo, vibeList, vibeMore, ppl, payIds, joint, isHon, tally, adultAsked, noRepeats, clashesOn, fItem, wmapPins, wmapDayUrl, locPeople, readHL, aiReread, p2Changed, p2Obj, otherPlace, aiRead, p1Sec, p1Btn, gpP1, evLoad, evSpan, p1Url, evSec, isSpa, flAdded, allIn, isUK, needAccess, accBad, freeLive, keyHit, actGroups, sameAct, p2Warn, namedFree, daysOk, pbNeed, whoLine, whoJoined, datesNext, fixSpan, exactWk, headline, placeShut, honN, N, C, bookOn, sbRows, sbRow, bookRows, fb, render, go, back, tabTo, vtPicks, vtRows, partnerFill, isGuess, effD, ovFromD, dateOf, budgetLine, isMarket, HonC, allIn, flPart, unconfirmed, missingBits, mustSaysMore, budgetState, mustOpt, autoUp, share, planBudget, isSoft, dayLoad, dayCap, DIDX, mustConf, askedKnown, vtCountry, vtGeo, "
        "homeScreen, sCur, scrName, R, SH, parse, effD, mustDef, mustClear, mustOpt, ptGrade, ptPlace, ptIsM, hon, Hon, DAYS0, newsList, premPay, ptPick, affOk, ptSims, ptMOrd, bkChoices, mustAmb, aiApply, altActs, edgeClash, edgeRoom, arrH, leaveH, todos, ALTC, localPicks, readChat, chatFix: typeof chatFix === 'undefined' ? null : chatFix, vtSafe: typeof vtSafe === 'undefined' ? null : vtSafe, sunsetH: typeof sunsetH === 'undefined' ? null : sunsetH, styOfE, fitStay, applyFound, daySched: typeof daySched === 'undefined' ? null : daySched, travelH, me, kBal, kAsk, kittyIn, PN, sheet, DAYS, dayItems, allItems, share, spareNow, addSearch, moreIdeas, townLL, mustOpt, aiMust, depOf, depLines, feeWhen, balOf, PAYS, saving, kIn, kPaid, total, item, settleOpen, ND, totalFirm, kitPick, C, bkState, timeOk, itTime, realG, invitePublic, memAt, INV, answeredN, pollList, N, flPart, dayItems, asked, hasAns, ansOf, PN, FLX, FLC, flKey, flTo, flFrom, flDates, flEst, skyUrl, flRes, linkAttr, aiMustCheck, effD, honUrl, honMsg, memOf, whoGoing, remindMsg, bookOn, ucf, honTipMaybe, payTxt, payDetOf, youId, writeTo, tripDates, owedWhy, goingTxt, todos, goingIds, kitPick, kittyIn, styUrl, styGuide, pkind, ptEligible, ptQs, ptFits, ptNone, ptOrder, PARTNERS, VTC, vtKey, whoLbl, orgN, refMk, depPaid, phPrev, payN, goingFor, pollList, depRemInfo, cleanNm, stayPP, stayRate, pxCity, peakNow, stayRange, stayGuideTxt, spreadPlan, parse, isSoft, dedupeMusts, keepMusts, item, tripDates, WK, roomDay, ABSEA, placeMusts, evNeed, evTag, EVC, f1Tag, evLoad, evSpan, EVVT, evVt, evSec, evOf, addLocal, localPicks, KNOWN, nearSea, isSeaside, freeSwap, ideaFrom, autoFit, fitLine, ukPl, ukAlts, sugFor, mustOpt, CLASSRE, busyDays, dayLoad, dayCap, actDur, moveTo, aiParts, stayObs, priceTag, STY, todos, realKind, bookOn, exWeekend, back, premMail, GN, upG, gPairs, KADDR, addrOf, whereRows, comLines, localItem, localPicks, localKey, COMTXT, dayCap, rankOf, matchDay, boozy, dryLastDay, fitLine, firstShow, isMatch, inviteMsg, honMsg, honSeesTxt, kittyMsg, pEach, byOpts, styNamed, styWant, NEWS, prow, PAYS, LATERE, unclearAlt, mealOk, sameAct, actGroups, autoUp, tabKind, nightMerge, partnerFill, isNightIt, isClubIt, ACT, LAWNRE, budgetFill, vneedCheck, elsewhere, budgetTrim, sameMark, markW, offSeason, KIDSRE, barLike, clubLike, VNEED, dayItemsT, tKey, mustTidy, pDueK, pDueAmt, sayingPaid, budChip, costCard, kSpends, kWho, kPaid, kBal, kittyIn, stayRate, ltvKind, ltvRows, ltvUrl, LTVK, bookRows, isUK, isBkd, bkInf, moneyPublic, memPaidSync, bankSync, memOf, PEOPLE, payDetOf, KB, ptBad, kqNeeds, kindQ, mustCard, KQ_SUB, pollGo, waitWho, ansLong, ansShort, depAsked, journey, INV, answeredN, today, fmtOff, wkLong, depDueOff, tripOff, yesIds, YR, toAnsN, lockEach, kShare, kCredit, balPaidOf, setBal, depOf, balOf, payIds, pTodos, coldOut, busyTag, busyOf, ownNm, eveFree, thingsN, owedRows, setl, PAYS, tripOff, flCard, kittyPlan, uniqCost, eveDays, eveHas, WKALL, artOf, plW, tripHome, isoD, oneLinkOn, dayOfKey, isAct, moveTo, daySched, isNightIt, hOf, itTime, leaveH, DAYS };\nwindow.__noHonTip = true;\n")


def serve_index(route):
    """Serve the working copy with a test-only hook that exposes the app's internals.
    The shipped file is not changed: the main script is one block, so its
    variables are otherwise out of reach."""
    html = open(REPO, encoding="utf-8").read()
    i = html.rfind("render(); fit();\n}")
    assert i > 0, "hook point not found"
    html = html[:i] + HOOK + html[i:]
    route.fulfill(status=200, content_type="text/html; charset=utf-8", body=html)


FOLDS = 'check_b330' not in ' '.join(sys.argv) and 'check_b326' not in ' '.join(sys.argv) and 'check_b332' not in ' '.join(sys.argv) and 'check_b333' not in ' '.join(sys.argv)
class _Sold:
    """B353 (1 Jan 2027): a partner's button shows only when the partner has confirmed the day. A check that fakes a partner's products but says nothing about their days gets the plain
    answer our server gives for something on sale every day, for up to 20, at its own price. A check that answers for the days itself is left alone."""
    def __init__(s, r, px): s.__dict__.update(r=r, px=px)
    def __getattr__(s, k): return getattr(s.r, k)
    def fulfill(s, **k):
        try: q = json.loads(s.r.request.post_data or '{}'); j = json.loads(k.get('body') or 'null')
        except Exception: return s.r.fulfill(**k)
        tq = 'tiqets' in s.r.request.url
        if k.get('status', 200) < 400 and isinstance(j, dict) and isinstance(j.get('products'), list) and 'info' not in q:
            for x in j['products']:
                m = re.search(r'-p(\d{3,12})(?=[/?#]|$)', x.get('url') or '') if tq else re.search(r'(?:d\d+-|/)([0-9]{2,8}(?:[A-Z]|_[A-Z0-9])[A-Z0-9_]{0,24})(?=[/?#]|$)', x.get('url') or '')
                for c in {x.get('code'), m and m[1]}:
                    if c: s.px[str(c)] = x.get('from') or 20
        elif k.get('status', 200) < 400 and isinstance(j, dict) and isinstance(q.get('info'), list):
            ds = q.get('days') or []
            if 'info' not in j: j['info'] = {str(c): ({"on": ds, "px": {d: s.px.get(str(c), 20) for d in ds}, "at": {}, "max": 20, "next": ds[0] if ds else None} if tq else {"type": "PER_PERSON", "max": 20, "cur": "GBP", "from": s.px.get(str(c), 20), "sched": True, "opts": [{"t": "P", "d": [[1, None, s.px.get(str(c), 20)]], "open": 20, "last": None}]}) for c in q['info']}
            if not tq and ds:
                for i in j['info'].values():
                    for o in (i or {}).get('opts') or []:
                        if 'on' not in o and o.get('open') != 0 and i.get('sched') is not False: o['on'] = ds
                        if 'pd' not in o and o.get('on'): o['pd'] = {d: o.get('d') for d in o['on']}
            k['body'] = json.dumps(j)
        return s.r.fulfill(**k)
def _sold(route, px):
    import inspect
    def add(pat, h, **z):
        n = len(inspect.signature(h).parameters) if callable(h) else 1
        def h2(r):
            f = _Sold(r, px) if re.search(r'functions/v1/(?:viator|tiqets)', r.request.url) else r
            return h(f) if n < 2 else h(f, r.request)
        return route(pat, h2, **z)
    return add
def new_page(p, w=390, h=844, storage_clear=True):
    browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                              is_mobile=True, has_touch=True)
    px = {}; ctx.route = _sold(ctx.route, px)
    ctx.route(re.compile(r".*127\.0\.0\.1:8765/(index\.html)?(\?.*)?$"), serve_index)
    ctx.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), nominatim)
    ctx.route(re.compile(r".*(overpass|docs\.google\.com|google\.com/forms|open-meteo).*"), block)
    # our server functions (Google place search, AI reader): "not set up" unless a test fakes them, so the fallbacks are tested
    ctx.route(re.compile(r".*supabase\.co/functions/v1/.*"), lambda route: route.fulfill(status=503, content_type="application/json", body='{"error":"not set up","setup":true}', headers={"Access-Control-Allow-Origin": "*"}))
    # B334: our list of Spabreaks' venues, made up, around whatever place is asked about. A check that wants its own list changes SPAS.
    ctx.route(re.compile(r".*supabase\.co/functions/v1/spas.*"), fake_spas)
    # Live flight prices (functions/v1/flights): a fixed test answer, registered last so it wins over the 503 above.
    ctx.route(re.compile(r".*supabase\.co/functions/v1/flights.*"), fake_flights)
    ctx.add_init_script("window.__noHonAsk = true")  # B255's surprise question is tested in check_b247_b266_22dec; older checks go straight to Invite
    if FOLDS: ctx.add_init_script("window.__p1open = true")  # B330.7 (30 Dec): the first page's rows and the must-do cards are folded; older checks look at them open. check_b330 looks at them as they are
    page = ctx.new_page(); page.route = _sold(page.route, px)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" and "net::ERR" not in m.text and "Failed to load resource" not in m.text else None)
    page.goto(BASE)
    if storage_clear:
        page.evaluate("localStorage.clear()")
        page.goto(BASE)
    page.wait_for_timeout(400)
    return browser, page, errors


def screen(page):
    return page.evaluate("__t.st.screen")


def tap(page, selector, nth=0, wait=250):
    # (15 Dec, B49) the plan re-renders while partner activities arrive, so a found element can be replaced before the click:
    # find it again and retry, up to 4 times
    for attempt in range(4):
        el = page.locator(selector).nth(nth)
        try:
            el.scroll_into_view_if_needed(timeout=10000)
            # the tab bar floats over the bottom of every screen (10 Dec): bring the button to the middle first, as a person would scroll
            try:
                el.evaluate("e => { if (!e.closest('.tabbar,.sheet,.tbox,.protobar')) e.scrollIntoView({block: 'center'}); }")
            except Exception:
                pass
            el.click(timeout=10000)
            break
        except Exception as e:
            if attempt == 3 or 'not attached' not in str(e) and 'detached' not in str(e):
                raise
            page.wait_for_timeout(400)
    page.wait_for_timeout(wait)

# Screens review (27 Dec): page 1's chips became one card of rows (label on the left, value on the right).
# P1CHIPS reads the rows back as the old chip words ("Where: Magaluf", "People? Add it", "Must bring: Passport").
P1CHIPS = """[...document.querySelectorAll('#view .p1r')].map(r => { const k = ((r.querySelector('.p1k') || {}).innerText || '').trim(); const v = ((r.querySelector('.p1v') || {}).innerText || '').replace(/\\s+/g, ' ').trim(); const l = ({Bring: 'Must bring'})[k] || k; return /\\?/.test(v) ? v : `${l}: ${v}`; })"""


# B330.13, B326.19 (30 Dec): Money has totals only; names, deposits and balances are in Group's table, and a name opens the person's page
def confirm_pay(page, i):
    page.evaluate("__t.st.sheet = null; __t.tabTo('group')"); page.wait_for_timeout(200)
    page.click(f'[data-paytable] [data-arg="{i}"]'); page.wait_for_timeout(200); page.click('.sheet [data-act="okPay"]'); page.wait_for_timeout(300)


def pay_totals(text):
    f = lambda n: (lambda m: float(m.group(1).replace(',', '')) if m else 0.0)(re.search(n + r'[\s|]+£([\d,]+(?:\.\d\d)?)', text))
    return f('Still to come in'), f('Paid to you so far')
