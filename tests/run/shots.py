"""The app screens shown on hurrahapp.com and in the profitability deck (B327), retaken in one go:
    python3 tests/run/shots.py OUT [site|deck]
Run after any change to those screens. Example trips only: made-up names, products, prices and ratings. Uses the app's own fonts and full-size layout."""
import base64, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE); OUT = sys.argv[1]; WHAT = sys.argv[2] if len(sys.argv) > 2 else 'all'; sys.argv = ['x', 'none']; sys.path.insert(0, T)
src = open(os.path.join(T, 'check_b323_30dec.py')).read().split("\nwith sync_playwright() as p:")[0].replace("os.path.dirname(__file__)", repr(T)); exec(src)
NAMES = re.findall(r"\['([^']+)',\[", re.search(r'const JUMPS = (.*?);\n', open(os.path.join(os.path.dirname(T), 'index.html')).read(), re.S).group(1))
import common
FD = os.environ.get('FONTS', '/home/claude/hurrah-site/fonts'); APPCSS = os.environ.get('APPCSS', '/home/claude/hurrah-app/src/app/app.css')
f64 = lambda n: base64.b64encode(open(f'{FD}/{n}.woff2', 'rb').read()).decode()
CSS = f"@font-face{{font-family:'Figtree';font-weight:300 900;src:url(data:font/woff2;base64,{f64('figtree')}) format('woff2')}}@font-face{{font-family:'Bricolage Grotesque';font-weight:200 800;src:url(data:font/woff2;base64,{f64('bricolage')}) format('woff2')}}" + open(APPCSS).read() + "#toast,.toast,.pnote{display:none!important}*{caret-color:transparent!important}"
PR = [("8501P1", "Lisbon Cooking Class with Market Visit", 58, 180, list(range(7))), ("8502P1", "Lisbon Sunset Sailing Trip", 36, 120, list(range(7))), ("8503P1", "Lisbon Tile Painting Workshop", 32, 120, list(range(7)))]
def big(page): page.add_style_tag(content=CSS); page.evaluate("Promise.all(['400','600','700','800'].map(w => document.fonts.load(w + ' 16px Figtree')).concat([document.fonts.load('800 30px \"Bricolage Grotesque\"')]))"); page.wait_for_timeout(300)
def snap(page, n):
    page.wait_for_timeout(350); cdp = page.context.new_cdp_session(page); r = cdp.send('Page.captureScreenshot', {'format': 'png', 'clip': {'x': 0, 'y': 0, 'width': 390, 'height': 844, 'scale': 2}}); open(f'{OUT}/{n}.png', 'wb').write(base64.b64decode(r['data'])); print(n)
STAGE = {'plan': 1, 'invite': 2, 'results': 2, 'lock': 3, 'home': 4, 'trip': 6, 'after': 7}
with sync_playwright() as p:
    os.makedirs(OUT, exist_ok=True)
    if WHAT in ('site', 'all'):
        b, page, errs = new_page(p); big(page); page.click('[data-go="brief"]'); page.fill('#notes', "Emma's hen do in Lisbon, 10 of us, June, 3 nights, about £600 each not including flights. We'd love a cooking class, a big night out and time by the sea."); page.wait_for_timeout(700); page.evaluate("document.activeElement.blur()"); snap(page, 'site-brief'); b.close()
        b, page, errs, a = build(p, "Emma's hen do in Lisbon, 10 of us, June, 3 nights, about £600 each not including flights. We'd love a cooking class, a big night out and time by the sea.", PR=PR, w=390); big(page); E = page.evaluate; page.set_viewport_size({'width': 390, 'height': 844})
        E("(() => { const s = __t.st; s.signed = true; s.started = true; __t.go('plan'); })()"); snap(page, 'site-plan'); k = E("(__t.allItems().find(([, x]) => x && x.aff && /Cooking/.test(x.aff.title)) || [])[0]"); print('   partner item', k, E("__t.allItems().map(([k, x]) => x.n)")); E("k => __t.sheet('pedit', k)", k); page.wait_for_timeout(1500); snap(page, 'site-partner'); b.close()
    b, page, errs = new_page(p); big(page); E = page.evaluate
    def at(n, stage, scr=None, js='', y=0): E(f"__t.ACT.timeTo({stage})"); E("(() => { const s = __t.st; " + js + ("; __t.go('" + scr + "')" if scr else '; __t.render()') + "; })()"); page.wait_for_timeout(300); E("y => { const v = document.getElementById('view'); if (v) v.scrollTop = y; }", y); snap(page, n)
    if WHAT in ('site', 'all'): at('site-invite', 2, 'invite'); at('site-kitty', 6, 'kitty', "s.kInfo = true; s.kittyTip = false"); E("n => __t.ACT.jump(n)", NAMES.index('Settle up')); page.wait_for_timeout(300); snap(page, 'site-settle')
    if WHAT in ('deck', 'all'):
        def jump(n, name, js='', y=0): E("n => __t.ACT.jump(n)", NAMES.index(name)); E("(() => { const s = __t.st; " + js + "; __t.render(); })()"); page.wait_for_timeout(300); E("y => { const v = document.getElementById('view'); if (v) v.scrollTop = y; }", y); snap(page, n)
        for n, name in (('deck-heard', 'What we heard'), ('deck-plan', 'The plan'), ('deck-dates', 'Date results'), ('deck-lock', 'Lock'), ('deck-reply', 'Supplier reply'), ('deck-pay', 'Guest: pay'), ('deck-trip', 'Home: on the trip'), ('deck-itin', 'Itinerary'), ('deck-kitty', 'Kitty'), ('deck-bills', 'Bills'), ('deck-bill', 'Bill detail'), ('deck-settle', 'Settle up'), ('deck-after', 'After the trip'), ('deck-guest', 'Guest: join')): jump(n, name)
    print(errs[:3]); b.close()
