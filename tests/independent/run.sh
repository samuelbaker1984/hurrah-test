#!/bin/bash
# run.sh <script> <seeds...>
s=$1; shift; printf "%s\n" "$@" | xargs -P 5 -I{} sh -c "timeout 290 python3 $s.py {} > ${TAG}$s{}.log 2>&1 || echo TIMEOUT {} >> ${TAG}$s{}.log"
for i in "$@"; do grep -v 'agent-proxy\|^- \|^If a host\|^Allowed\|^Use the\|^(oldest' ${TAG}$s$i.log; done | cut -c1-${W:-700}
