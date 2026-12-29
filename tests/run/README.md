# Test helpers (build chat, 29 Dec)

- `syntax_check.sh`: pulls the main script out of index.html and runs `node --check` on it (Node 24 at /opt/node24/bin).
- `rerun_named.sh name1 name2 …`: runs the named tests/check_*.py three at a time; results in /tmp/rr/res.txt, logs in /tmp/rr/*.log. A printed FAIL counts as failing.
- `full_suite_snapshot.sh`: the whole suite on a copy. First `rm -rf /tmp/snap && mkdir /tmp/snap && tar --exclude=.git -cf - . | tar -xf - -C /tmp/snap`, then `nohup bash tests/run/full_suite_snapshot.sh &`. Results in /tmp/trs/SUMMARY (about 50 minutes).
- `app_e2e_all.sh`: the nine hurrah-app tests after `npm run build` there; results in /tmp/e2e/res.txt.

The scripts expect the clones at /home/claude/hurrah-test and /home/claude/hurrah-app; copy them to /tmp/r2 etc. or run them from here.
