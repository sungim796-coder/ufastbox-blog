set -eu
# Preview only. Emit sanitized failure categories for build diagnosis.
bash .checks/verify.sh >/tmp/checktrace 2>&1 || true
python3 - <<'PY'
import re
s=open('/tmp/checktrace').read()
lines=re.findall(r'File "[^"]+\.py", line (\d+)',s)
codes=re.findall(r'(?:\w+Error|[0-9]{3} HTTP|미디어 검사 보류|미디어 중복|검수 통과|naver/[0-9]{12}|No matching distribution|not found|Killed)',s)
open('qa.txt','w').write(str((lines[-10:],codes[-10:])))
PY
