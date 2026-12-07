"""One-off: find a map position for every place in the prototype's library (LIB in index.html)
with OpenStreetMap's Nominatim, at most one request a second, and write tools/library_ll.json:
{city: [[lat, lon] or null, ...]} in the same order as LIB[city][3].
Data © OpenStreetMap contributors (ODbL)."""
import json
import re
import time
import urllib.parse
import urllib.request

UA = "hurrah-prototype-geocoder/1.0 (+https://github.com/samuelbaker1984/hurrah-test)"
src = open("index.html", encoding="utf-8").read()
LIB = json.loads(re.search(r"const LIB = (\{.*?\});\n", src).group(1))
last = 0.0


def ask(q, cc, lat, lon):
    global last
    wait = 1.1 - (time.time() - last)
    if wait > 0:
        time.sleep(wait)
    last = time.time()
    d = 0.35
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({
        "q": q, "format": "jsonv2", "limit": 1, "countrycodes": cc, "bounded": 1,
        "viewbox": f"{lon - d},{lat + d},{lon + d},{lat - d}"})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=20) as r:
            j = json.load(r)
        return [round(float(j[0]["lat"]), 5), round(float(j[0]["lon"]), 5)] if j else None
    except Exception as e:  # keep going; a missing position just means no distance for that place
        print("  error", q, e)
        return None


out, found, total = {}, 0, 0
for city, (country, cc, (lat, lon), places) in LIB.items():
    res = []
    for kind, _, name, area, _p in places:
        total += 1
        ll = None
        if area and area.lower() != city.lower():
            ll = ask(f"{name}, {area}, {city}", cc, lat, lon)
        if not ll:
            ll = ask(f"{name}, {city}", cc, lat, lon)
        if ll:
            found += 1
        res.append(ll)
        print(city, "|", name, "|", ll)
    out[city] = res
with open("tools/library_ll.json", "w") as f:
    json.dump(out, f, indent=0)
print(f"found {found} of {total}")
