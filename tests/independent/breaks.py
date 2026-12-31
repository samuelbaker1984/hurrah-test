import os
S = open('/tmp/audit/app/index.html').read()
B = {
 'leave_booked': ("const lostSum = () => st.locked ?", "const lostSum = () => false && st.locked ?"),
 'replacement': ("if (e) st.dropped[e[0]] = {...e[1], fill: i};", ""),
 'kept': ("+ lostSum() - keptSum() + outLostSum()", "+ lostSum() + outLostSum()"),
 'premium_each': ("const feeFor = pay => Math.ceil(999 / pay) / 100;", "const feeFor = pay => Math.ceil(999 / (pay + 1)) / 100;"),
 'came_back': ("const outNet = x => p2(Math.max(0, x.amt - (x.back || 0)));", "const outNet = x => p2(Math.max(0, x.amt));"),
 'money_back': ("p2(Math.max(0, paidOf(i) - share() - kCredit(i))) : 0;", "0 : 0;"),
 'friend_paid_supplier': ("else rows.push({id:'b' + bi.by, from:'SB', to:bi.by, how:[[line, bi.tot]]}); }", "}"),
 'hon_share': ("const share = () => p2(shareOf(totalFirm()));", "const share = () => p2(shareOf(totalFirm()) - (st.honPays || !st.locked ? 0 : 0.01));"),
 'server_share': ("return { v: 1, share: p2(share()), mine,", "return { v: 1, share: Math.round(share()), mine,"),
 'invite_rounded': ("(st.locked ? p2 : Math.round), ...(st.locked && kcOf()", "(Math.round), ...(st.locked && kcOf()"),
 'paid_recalc': ("const depAmtOf = i => st.depAmt && st.depAmt[i] != null ? st.depAmt[i] : depOf();", "const depAmtOf = i => depOf();"),
 'given_back': ("if (!x.keep && x.amt >= 0.01) rows.push({id:'q' + i,", "if (false) rows.push({id:'q' + i,"),
}
for k, (a, b) in B.items():
    assert S.count(a) == 1, (k, S.count(a)); open(f'/tmp/audit/broken/{k}.html', 'w').write(S.replace(a, b))
print(len(B))
