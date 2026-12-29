cd /home/claude/hurrah-test && python3 - <<'P'
import re
s=open('index.html',encoding='utf-8').read()
i=s.rfind('<script>'); j=s.rfind('</script>')
blocks=re.findall(r'<script>([\s\S]*?)</script>', s)
big=max(blocks,key=len)
open('/tmp/r2/main.js','w').write(big)
P
PATH=/opt/node24/bin:$PATH node --check /tmp/r2/main.js 2>&1 | head -8
