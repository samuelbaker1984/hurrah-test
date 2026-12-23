"""B267 Lovetovisit (Samuel, 23 Dec 08:36: build it now; pop-up: kind pages, "Choose [town] on their page", no price on the row).
UK trips only; the thing's own words must match one of Lovetovisit's kinds; London shows go to West End shows, musicals or plays;
after Viator and Tiqets, before any Contact row; the link carries only our publisher ID, Lovetovisit's merchant ID, a fixed
placement word and their page; no price; nothing official-sounding; booked there, no contact rows; friends never see it."""
import re, sys
from urllib.parse import urlparse, parse_qs
from common import new_page, sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
src = open('tests/check_b108_b114_16dec.py').read().split('\nwith sync_playwright() as p:')[0]
exec(compile('def build' + src.split('def build', 1)[1], 'b', 'exec'))

ROWS = """((k) => { const it = __t.item(k); const row = (ic, t, sub, attr) => JSON.stringify({t, sub, attr});
 return __t.bookRows(k, it, row).map(x => { try { return JSON.parse(x); } catch (e) { return {t: String(x), sub: '', attr: ''}; } }); })"""

def must_rows(page, word):
    E = page.evaluate
    k = E(f"(() => {{ const r = __t.allItems().find(([k, it]) => it && it.must && /{word}/i.test([it.mm, it.n0, it.n].join(' '))); return r ? r[0] : null; }})()")
    return k, (E(f"{ROWS}({k!r})") if k else [])

def ltv_ok(url):
    u = urlparse(url); q = parse_qs(u.query)
    dest = q.get('ued', [''])[0]
    return (u.netloc == 'www.awin1.com' and set(q) == {'awinmid', 'awinaffid', 'clickref', 'ued'} and q['awinmid'] == ['86769']
            and q['awinaffid'] == ['3185631'] and q['clickref'][0] in ('show-mustdo', 'show-idea', 'attraction-mustdo', 'attraction-idea')
            and re.fullmatch(r'https://www\.lovetovisit\.com/things-to-do/attractions/[a-z-]+', dest) is not None)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # London hen: a West End show
    build(page, "Hen do for Priya in London, 10 of us, June, 2 nights, £400 each. A West End show and an escape room.")
    k, rows = must_rows(page, 'west end|show')
    lt = [r for r in rows if 'Lovetovisit' in r['t']]
    ok(k and len(lt) == 1 and lt[0]['t'] == 'West End shows on Lovetovisit', f"London: a West End show gets one Lovetovisit row ({[r['t'] for r in rows]})")
    if lt:
        href = re.search(r'href="([^"]+)"', lt[0]['attr']).group(1).replace('&amp;', '&')
        ok(ltv_ok(href) and href.endswith('west-end-shows') and 'clickref=show-mustdo' in href, f"the link carries only our IDs, a fixed placement word and their page ({href})")
        ok('sponsored' in lt[0]['attr'] and 'data-bkaway' in lt[0]['attr'] and 'Lovetovisit' in lt[0]['attr'], "sponsored (commission line), and Did you book it? on return")
        ok('£' not in lt[0]['t'] + lt[0]['sub'], f"no price on the row ({lt[0]['sub']})")
        ok(not re.search(r'official|partner of|part of|supported', (lt[0]['t'] + lt[0]['sub']).lower()), "nothing that sounds official")
    k2, rows2 = must_rows(page, 'escape')
    lt2 = [r for r in rows2 if 'Lovetovisit' in r['t']]
    ok(k2 and len(lt2) == 1 and lt2[0]['t'] == 'Escape rooms on Lovetovisit' and 'Choose London on their page' in lt2[0]['sub'], f"London: an escape room gets the escape rooms page with Choose London ({[r['t'] + ' / ' + r['sub'] for r in lt2]})")
    ct = [i for i, r in enumerate(rows2) if 'ctOpen' in r['attr']]
    li = [i for i, r in enumerate(rows2) if 'Lovetovisit' in r['t']]
    ok(not ct or (li and li[0] < ct[0]), f"before any Contact row ({[r['t'] for r in rows2]})")
    # the item sheet shows the commission line once
    E(f"(() => {{ __t.st.sheet = null; __t.sheet('pedit', {k!r}); }})()"); page.wait_for_timeout(400)
    sh = page.inner_text('.sheet')
    ok('West End shows on Lovetovisit' in sh and sh.count('We may earn a commission') == 1, "the item sheet: the row, with the commission line once under Book it")
    # booked there: no contact rows, no Lovetovisit row
    E(f"(() => {{ __t.st.sheet = null; const it = __t.item({k!r}); __t.st.bkInfo = __t.st.bkInfo || {{}}; __t.st.bkInfo[{k!r}] = {{n: it.n0 || it.n, via: 'Lovetovisit', what: 'A show', tot: 500, paid: true}}; __t.render(); }})()")
    bk = E(f"__t.isBkd({k!r}, __t.item({k!r}))")
    rows_b = E(f"{ROWS}({k!r})") if bk else None
    ok(bk and rows_b == [], f"booked on Lovetovisit: no contact or booking rows ({rows_b})")
    ok(E("__t.mailN()") == E("__t.bkItems().filter(([k, it]) => it && !it.kitty && !__t.isBkd(k, it) && !__t.bookOn(k, it) && !it.partner && !(it.aff && it.aff.url)).length"), "Premium's supplier emails never count a booked thing")
    # friends never see it
    E("__t.st.viewAs = 'friend'"); fr = E(f"{ROWS}({k2!r})"); E("__t.st.viewAs = null")
    ok(not any('Lovetovisit' in r['t'] for r in fr), "a friend's view has no Lovetovisit row")
    # Manchester stag: paintball, a stadium tour; a must-do Lovetovisit has no kind for gets nothing
    build(page, "Stag do for Dan in Manchester, 12 of us, May, 2 nights, £350 each. Paintball, a stadium tour and a curry.")
    for w, lab in (('paintball', 'Paintballing on Lovetovisit'), ('stadium', 'Stadium tours on Lovetovisit')):
        kk, rr = must_rows(page, w)
        l = [r for r in rr if 'Lovetovisit' in r['t']]
        ok(kk and len(l) == 1 and l[0]['t'] == lab and 'Choose Manchester on their page' in l[0]['sub'], f"Manchester: {w} gets {lab} ({[r['t'] for r in rr]})")
        if l:
            href = re.search(r'href="([^"]+)"', l[0]['attr']).group(1).replace('&amp;', '&')
            ok(ltv_ok(href) and 'clickref=attraction-mustdo' in href, f"Manchester {w}: link rule ({href})")
    kc, rc = must_rows(page, 'curry')
    ok(not any('Lovetovisit' in r['t'] for r in rc), "a curry (a meal) gets no Lovetovisit row")
    ok(E("__t.ltvKind('x', {n: 'Show at the Palace Theatre', must: true})") is None, "Manchester: a show isn't sent to the West End page")
    # abroad: never
    build(page, "Hen do for Amy in Prague, 9 of us, May, 2 nights, £350 each. An escape room and a boat trip.")
    for w in ('escape', 'boat'):
        kk, rr = must_rows(page, w)
        ok(kk and not any('Lovetovisit' in r['t'] for r in rr), f"Prague: no Lovetovisit row for the {w} ({[r['t'] for r in rr]})")
    # words that aren't the kind
    E("(() => { __t.st.d.where = 'London'; __t.st.d.uk = true; __t.st.found = Object.assign({}, __t.st.found, {town: 'London', place: 'London'}); })()")
    for n, want in (('A drag show', None), ('Stand-up comedy night', 'comedy-events'), ('Rock climbing in the Peak District', None), ('Strip club', None), ('Thames boat party', 'boat-trips-and-cruises'), ('Mamma Mia! the musical', 'musicals')):
        got = E(f"(() => {{ const K = __t.ltvKind('x', {{n: {n!r}, must: true}}); return K ? K[1] : null; }})()")
        ok(got == want, f"'{n}' → {want} ({got})")
    ok(not errs, f"no page errors {errs}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
