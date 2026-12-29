cd /home/claude/hurrah-app
rm -rf /tmp/e2e; mkdir -p /tmp/e2e
for t in e2e_signin e2e_money e2e_join e2e_google e2e_dos e2e_update e2e_layout e2e_extras e2e_loc; do
  timeout 600 python3 tests/$t.py > /tmp/e2e/$t.log 2>&1; rc=$?
  if [ $rc -ne 0 ] || grep -qE "(^|[^A-Z])FAIL" /tmp/e2e/$t.log; then echo "FAIL $t (rc=$rc)"; else echo "PASS $t"; fi
done > /tmp/e2e/res.txt
echo DONE >> /tmp/e2e/res.txt
