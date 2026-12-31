"""B342 (Samuel, 31 Dec 2026, 15:16; seen on his Android phone): on the first page, "Not sure what to do yet?" sat on the example text with the keyboard open.
The keyboard makes any phone under 700 px tall, where the box is 132 px. Measured with the app's own font: the example never touches the link or the microphone."""
import base64, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, t): print(('PASS ' if c else 'FAIL ') + t); FAILS.append(t) if not c else None
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'figtree-latin-600-normal.woff2')
CSS = f"@font-face{{font-family:'Figtree';font-weight:400 800;src:url(data:font/woff2;base64,{base64.b64encode(open(F, 'rb').read()).decode()}) format('woff2')}}"
SHORT = 'e.g. Tom’s stag, 12 of us, Majorca in June, 3 nights, £350 each'
# the example's own lines, laid out in a copy of the box, then how far they are from the link and the microphone
M = """() => { const n = document.getElementById('notes'), c = getComputedStyle(n), b = n.getBoundingClientRect(), d = document.createElement('div');
 ['fontFamily','fontSize','fontWeight','fontStyle','letterSpacing','lineHeight','paddingTop','paddingLeft','paddingRight','borderTopWidth','borderLeftWidth','borderRightWidth','wordSpacing'].forEach(k => d.style[k] = c[k]);
 Object.assign(d.style, {position: 'fixed', left: b.left + 'px', top: b.top + 'px', width: b.width + 'px', boxSizing: 'border-box', borderStyle: 'solid', whiteSpace: 'pre-wrap', overflowWrap: 'break-word', visibility: 'hidden'}); d.textContent = n.placeholder; document.body.appendChild(d);
 const r = document.createRange(); r.selectNodeContents(d); const L = [...r.getClientRects()].filter(x => x.width > 1), ys = [...new Set(L.map(x => Math.round(x.top)))]; d.remove();
 const gap = e => { if (!e || !e.getClientRects().length) return null; const q = e.getBoundingClientRect(); return Math.min(...L.map(x => { const dx = Math.max(q.left - x.right, x.left - q.right, 0), dy = Math.max(q.top - x.bottom, x.top - q.bottom, 0); return Math.round(dx ? Math.hypot(dx, dy) : dy); })); };
 const nx = [...document.querySelectorAll('#view .btn')].pop(); return {text: n.placeholder, lines: ys.length, link: gap(document.querySelector('.ideaIn')), mic: gap(document.querySelector('[data-act="listen"]')), box: Math.round(b.height), inside: Math.max(...L.map(x => x.bottom)) <= b.bottom - 1, font: document.fonts.check('600 16px Figtree')}; }"""
with sync_playwright() as p:
    b, page, errs = new_page(p, 390, 844); E = page.evaluate; page.add_style_tag(content=CSS); E("document.fonts.load('600 16px Figtree')"); E("__t.go('brief')"); page.wait_for_timeout(300)
    def at(w, h): page.set_viewport_size({'width': w, 'height': h}); page.wait_for_timeout(200); return E(M)
    for w, h in ((320, 480), (360, 545), (390, 560), (412, 600)):
        E("__t.render()"); page.set_viewport_size({'width': w, 'height': 844}); page.wait_for_timeout(120); E("(() => { document.getElementById('notes').focus(); window.__n = document.getElementById('notes'); })()"); m = at(w, h)
        ok(m['font'] and m['text'] == SHORT and m['lines'] == 2, f"{w}x{h}: the short example, on two lines ({m})"); ok(m['link'] >= 24 and m['mic'] >= 24, f"{w}x{h}: 24 px or more from the link and the microphone ({m['link']}, {m['mic']})")
        ok(E("document.activeElement === window.__n && document.getElementById('notes') === window.__n"), f"{w}x{h}: the page isn't drawn again, so the keyboard stays open")
        m = at(w, 844); ok('including flights from Manchester' in m['text'] and m['link'] > 0 and m['mic'] > 0, f"{w}: keyboard closed: the full example is back, clear of both ({m['lines']} lines, {m['link']}, {m['mic']})")
        page.set_viewport_size({'width': w, 'height': h}); E("__t.render()"); m = at(w, h); ok(m['text'] == SHORT, f"{w}x{h}: and the short one when the page is drawn on a short screen")
        E("(() => { __t.st.listening = true; __t.render(); })()"); m = at(w, h); ok(m['text'] == 'Listening…' and m['link'] >= 24 and m['mic'] >= 24, f"{w}x{h}: Listening… ({m['link']}, {m['mic']})")
        E("(() => { __t.st.listening = false; __t.st.chatD = __t.parse('Stag do for Tom, 8 of us, Cardiff in May'); __t.st.chat = 'x'; __t.render(); })()"); m = at(w, h); ok('Anything the chat' in m['text'] and m['link'] is None and m['mic'] > 0 and m['inside'], f"{w}x{h}: after a WhatsApp chat is added ({m['lines']} lines, {m['mic']} px from the microphone)"); E("(() => { __t.st.chatD = null; __t.st.chat = ''; __t.render(); })()")
    for w, h in ((320, 701), (360, 740), (412, 915)): m = at(w, h); ok('including flights' in m['text'] and m['link'] > 0 and m['mic'] > 0, f"{w}x{h}: a taller phone keeps the full example, clear of both ({m['lines']} lines, {m['link']}, {m['mic']})")
    at(390, 560); page.fill('#notes', 'Jo’s hen'); at(390, 844); ok(page.input_value('#notes') == 'Jo’s hen', "what's typed is never touched"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
