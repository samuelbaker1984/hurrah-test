cd /home/claude/hurrah-test
rm -rf /tmp/rr; mkdir -p /tmp/rr
for n in "$@"; do echo tests/$n.py; done | xargs -P 3 -I{} bash -c 'f={}; n=$(basename $f .py); timeout 900 python3 $f > /tmp/rr/$n.log 2>&1; rc=$?; if [ $rc -ne 0 ] || grep -qE "(^|[^A-Z])FAIL" /tmp/rr/$n.log; then echo "FAIL $n"; else echo "PASS $n"; fi' > /tmp/rr/res.txt
echo DONE >> /tmp/rr/res.txt
