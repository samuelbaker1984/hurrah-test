# Independent money check (build chat, 31 Dec 2026)
Its own calculator (whole pence and fractions, from the agreed rules), never the app's sums. The friends' page is the live one (a copy of hurrah-site), reading from our database's real rules in a local Postgres.
Set up: copy this folder to /tmp/audit, the version to test to /tmp/audit/app, hurrah-site to /tmp/audit/site; run `node server.mjs 9911` and `python3 -m http.server 9912` in site.
Run: `./run.sh cost 100 101 …` (each person's cost), `people 1 … 10` (leaving and joining), `extra 1 … 26` (what other tests don't cover), `fuzz <any number>` (random). `breaks.py` makes copies with one sum broken each; run them with HURRAH_INDEX.
