#!/bin/bash
# Full prototype suite: every tests/check_*.py (3 at a time, from the repo root),
# then regression.py, read_test.py --all and wa_test.py word.
# Logs in /tmp/trs/*.log; summary in /tmp/trs/SUMMARY ending DONE.
# A log with a printed FAIL counts as failing even if the script exits 0.
cd /tmp/snap || exit 1
rm -rf /tmp/trs; mkdir -p /tmp/trs
run_one() {
  f="$1"; n=$(basename "$f" .py)
  timeout 900 python3 "$f" > "/tmp/trs/$n.log" 2>&1; rc=$?
  if [ $rc -ne 0 ] || grep -qE '(^|[^A-Z])FAIL' "/tmp/trs/$n.log"; then echo "FAIL $n (rc=$rc)"; else echo "PASS $n"; fi
}
export -f run_one
ls tests/check_*.py | xargs -P 3 -I{} bash -c 'run_one {}' > /tmp/trs/checks.txt
( timeout 1200 python3 tests/regression.py > /tmp/trs/regression.log 2>&1; echo "regression rc=$?" ) > /tmp/trs/extra.txt
( timeout 1200 python3 tests/read_test.py --all > /tmp/trs/read_test.log 2>&1; echo "read_test rc=$?"; tail -3 /tmp/trs/read_test.log ) >> /tmp/trs/extra.txt
( timeout 1200 python3 tests/wa_test.py word > /tmp/trs/wa_word.log 2>&1; echo "wa_test word rc=$?"; tail -3 /tmp/trs/wa_word.log ) >> /tmp/trs/extra.txt
{
  echo "checks: $(grep -c '^PASS' /tmp/trs/checks.txt) pass, $(grep -c '^FAIL' /tmp/trs/checks.txt) fail"
  grep '^FAIL' /tmp/trs/checks.txt
  cat /tmp/trs/extra.txt
  echo DONE
} > /tmp/trs/SUMMARY
cat /tmp/trs/SUMMARY
