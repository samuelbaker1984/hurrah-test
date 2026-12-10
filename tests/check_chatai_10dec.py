"""10 Dec (Samuel, 17:00): the AI reads a pasted WhatsApp chat itself, not only the word rules' summary.
The chat text stays in memory only: never saved on the phone or online. The AI server function is faked.
Run from the repo root with the local server on 8765: python3 tests/check_chatai_10dec.py"""
import json
import re
import sys

from common import new_page, sync_playwright, tap

fails = []
sent = []
CORS = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
U = {"theme": "beach weekend", "where": {"asked": "Lisbon", "level": "city", "fits": True, "note": "", "suggestions": []},
     "musts": [{"asked": "surf lesson", "name": "Surf lesson", "what": "A two-hour group surf lesson.", "parts": [{"name": "Lesson and board", "per": "person", "gbp": 40, "optional": False}],
                "search": ["surf school"], "every_day": False, "when": "day", "plain_night_out": False, "allowed": True}],
     "ideas": [], "questions": []}


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def understand(route):
    if route.request.method == "OPTIONS":
        return route.fulfill(status=200, headers=CORS, body="ok")
    sent.append(json.loads(route.request.post_data or "{}"))
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"understanding": U, "model": "fake"}))


CHAT = "\n".join([
    "[01/12/2026, 19:02:11] Dan: Right lads, Tom's stag. Thinking Lisbon in June?",
    "[01/12/2026, 19:03:40] Mike: Porto's cheaper",
    "[01/12/2026, 19:05:02] Dan: Tom said Lisbon, let's go Lisbon. 3 nights, 10 of us",
    "[01/12/2026, 19:06:15] Raj: Can we do a surf lesson? I'm in",
    "[01/12/2026, 19:07:20] Dan: Budget about £450 each with flights",
] + [f"[02/12/2026, 10:{i:02d}:00] Sam: filler message number {i} about nothing in particular" for i in range(60)])

with sync_playwright() as p:
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/understand.*"), understand)
    tap(page, '[data-go="brief"]')
    page.evaluate("t => __t.ACT.chatLoad(t)", CHAT)
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=1500)
    for _ in range(20):
        if page.evaluate("!!(__t.st.ai && __t.st.ai.u)"):
            break
        page.wait_for_timeout(300)
    ok(len(sent) == 1, f"the chat went to the AI reader once ({len(sent)})")
    b = sent[0]["brief"] if sent else ""
    ok("The group chat, oldest message first:" in b and "Tom said Lisbon, let's go Lisbon" in b and "surf lesson" in b, "the AI gets the chat's own messages")
    ok(len(b) <= 6000, f"what's sent fits the AI reader's 6,000 characters ({len(b)})")
    ok("filler message number 59" in b, "a long chat keeps its latest messages")
    saved = page.evaluate("JSON.stringify(localStorage)")
    ok("Tom said Lisbon" not in saved and "filler message" not in saved, "the chat text isn't saved on the phone")
    ok(page.evaluate("__t.st.d.where") == "Lisbon", "the AI's reading is used")
    # typed notes plus a chat: both go, notes first
    sent.clear()
    page.evaluate("__t.st.notes = 'Keep it under £450 each.'; __t.st.ai = null; __t.go('brief')")
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=1500)
    for _ in range(20):
        if sent:
            break
        page.wait_for_timeout(300)
    b2 = sent[0]["brief"] if sent else ""
    ok(b2.startswith("The organiser’s notes: Keep it under £450 each.") and "The group chat" in b2, "typed notes go first, then the chat")
    # a different chat is read again
    sent.clear()
    page.evaluate("t => __t.ACT.chatLoad(t)", CHAT.replace("Lisbon", "Porto"))
    page.evaluate("__t.go('brief')")
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=1500)
    for _ in range(20):
        if sent:
            break
        page.wait_for_timeout(300)
    ok(sent and "let's go Porto" in sent[0]["brief"], "a new chat is read again")
    ok(not errs, f"no page errors {errs}")
    browser.close()

print("\n" + ("All passed" if not fails else f"{len(fails)} failed"))
sys.exit(1 if fails else 0)
