"""Read each test stag or hen do three ways (WhatsApp chat, typed, spoken) and score
what the prototype picks up against the answer key in chat_cases.py.

Run from the repo root with the local server on port 8765:
  python3 tests/read_test.py            # summary table
  python3 tests/read_test.py --detail   # every field
  python3 tests/read_test.py --heldout  # the 3 dos kept back on 6 Dec
  python3 tests/read_test.py --round3   # the 5 dos added at 12:40 on 6 Dec
  python3 tests/read_test.py --all      # all 14
A chat goes through the app's chat reader (readChat) when the app has one.
"""
import json
import sys
import unicodedata

from common import new_page, sync_playwright
from chat_cases import SCENARIOS, HELDOUT, ROUND3

DAYN = {"monday": 1, "tuesday": 2, "wednesday": 3, "thursday": 4, "friday": 5, "saturday": 6, "sunday": 7}


def norm(s):
    return unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower().strip()


def nights_of(d):
    if d.get("nights"):
        return d["nights"]
    days = norm(d.get("days"))
    w = [DAYN[x] for x in days.replace(" to ", " ").split() if x in DAYN]
    if len(w) == 2:
        a, b = w
        return (b - a) % 7 or 7
    return None


def score(key, d):
    """Return a list of (field, ok, got) for the fields the key covers."""
    out = []
    text = " | ".join([*(d.get("must") or []), *(d.get("notes") or []), *(d.get("bring") or []), *(d.get("qs") or []), *(d.get("worry") or []),
                       d.get("diet") or ""]).lower()

    def add(field, ok, got):
        out.append((field, bool(ok), got))

    add("stag or hen", d.get("type") == key["type"], d.get("type"))
    add("name", norm(d.get("name")) == norm(key["name"]), d.get("name"))
    add("people", d.get("n") == key["n"], d.get("n"))
    add("where", norm(d.get("where")) in [norm(x) for x in key["where"]], d.get("where"))
    if key.get("undecided"):
        add("says it's undecided", bool(d.get("whereOpts")), d.get("whereOpts"))
    add("month", d.get("month") == key["month"], d.get("month"))
    if key.get("day"):
        add("date", d.get("day") == key["day"], d.get("day"))
    if key.get("nights"):
        add("nights", nights_of(d) == key["nights"], d.get("nights") or d.get("days"))
    add("budget", d.get("hi") == key["hi"], d.get("hi"))
    add("each or total", bool(d.get("total")) == key["total"], "total" if d.get("total") else "each")
    if "incl" in key:
        add("flights in budget", d.get("incl") == key["incl"], d.get("incl"))
    if key.get("from"):
        add("flying from", d.get("from") == key["from"], d.get("from"))
    musttext = " | ".join(d.get("must") or []).lower()
    for alts in key.get("must", []):
        add("must-do: " + alts[0], any(a in musttext for a in alts), ", ".join(d.get("must") or []) or "none")
    extra = [m for m in (d.get("must") or []) if not any(a in m.lower() for alts in key.get("must", []) for a in alts)
             or any(x in m.lower() for x in key.get("not_must", []))]
    add("no wrong must-dos", not extra, ", ".join(extra))
    for w in key.get("stay", [])[:1]:  # v201 change 4: the stay they asked for
        add("stay: " + w, any(x in (d.get("stayWant") or "").lower() for x in key["stay"]), d.get("stayWant"))
    for w in key.get("diet", [])[:1]:
        add("dietary", any(x in text for x in key["diet"]), d.get("diet"))
    for w in key.get("notes", []):
        add("note: " + w, w in text, "; ".join((d.get("notes") or []) + (d.get("bring") or []) + (d.get("qs") or [])) or "none")
    return out


def main():
    detail = "--detail" in sys.argv
    cases = (SCENARIOS + HELDOUT + ROUND3 if "--all" in sys.argv else HELDOUT if "--heldout" in sys.argv
             else ROUND3 if "--round3" in sys.argv else SCENARIOS)
    results = {}
    with sync_playwright() as p:
        b, page, errs = new_page(p)
        has_chat_reader = page.evaluate("typeof __t.readChat === 'function'")
        for sc in cases:
            for form in ("chat", "typed", "spoken"):
                text = sc[form]
                if form == "chat" and has_chat_reader:
                    d = page.evaluate("t => { const r = __t.readChat(t); return __t.chatFix ? __t.chatFix(__t.parse(r.text), r.msgs) : __t.parse(r.text); }", text)  # B93: as the app reads a chat
                else:
                    d = page.evaluate("t => __t.parse(t)", text)
                results[(sc["id"], form)] = (score(sc["key"], d), d)
        b.close()
    if errs:
        print("PAGE ERRORS:", errs)

    print(f"chat reader in the app: {'yes' if has_chat_reader else 'no (chat read as if typed)'}\n")
    tot = {"chat": [0, 0], "typed": [0, 0], "spoken": [0, 0]}
    print(f"{'':4} {'Chat':>8} {'Typed':>8} {'Spoken':>8}")
    for sc in cases:
        row = []
        for form in ("chat", "typed", "spoken"):
            s, _ = results[(sc["id"], form)]
            ok = sum(1 for _, o, _ in s if o)
            tot[form][0] += ok
            tot[form][1] += len(s)
            row.append(f"{ok}/{len(s)}")
        print(f"{sc['id']:4} {row[0]:>8} {row[1]:>8} {row[2]:>8}   {sc['title']}")
    print(f"{'All':4} " + " ".join(f"{tot[f][0]}/{tot[f][1]:<3}".rjust(8) for f in ("chat", "typed", "spoken"))
          + "   " + "  ".join(f"{f}: {round(100 * tot[f][0] / tot[f][1])}%" for f in ("chat", "typed", "spoken")))

    print("\nMisses:")
    for sc in cases:
        for form in ("chat", "typed", "spoken"):
            s, d = results[(sc["id"], form)]
            bad = [(f, g) for f, o, g in s if not o]
            if bad:
                print(f"  {sc['id']} {form:6}: " + "; ".join(f"{f} → {g!r}" for f, g in bad))
            if detail:
                print("      read:", json.dumps({k: d.get(k) for k in ('type', 'name', 'n', 'where', 'month', 'day', 'nights', 'days', 'hi', 'total', 'incl', 'from', 'must', 'stayWant', 'diet', 'notes', 'bring', 'qs', 'worry')}, ensure_ascii=False))
    out = {f"{k[0]}-{k[1]}": {"score": [[f, o, g] for f, o, g in v[0]]} for k, v in results.items()}
    json.dump(out, open("/tmp/read_results.json", "w"), ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    main()
