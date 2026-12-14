#!/bin/zsh
# Rebuilds the cached resume PDF from resume.html in Chrome's print engine (the @media print / @page rules),
# then bumps the ?v= cache key on every link to it. Run after any resume.html change, before pushing.
set -euo pipefail
cd "$(dirname "$0")/.."
PDF=Roman_Resenchuk_Senior_Software_Engineer_Resume.pdf
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT=8765
TMP=$(mktemp -d)
python3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null; rm -rf "$TMP"' EXIT
sleep 1
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --user-data-dir="$TMP/profile" \
  --print-to-pdf="$TMP/resume.pdf" "http://127.0.0.1:$PORT/resume.html" >/dev/null 2>&1
PAGES=$(python3 -c 'import re,sys; print(len(re.findall(rb"/Type\s*/Page[^s]", open(sys.argv[1],"rb").read())))' "$TMP/resume.pdf")
if [[ "$PAGES" != 2 ]]; then echo "resume PDF has $PAGES pages, expected 2; not replaced" >&2; exit 1; fi
mv "$TMP/resume.pdf" "$PDF"
V=$(date +%Y%m%d%H%M)
grep -rl --include='*.html' "$PDF?v=" . | grep -v '^./repos/' | xargs sed -i '' -E "s/($PDF\?v=)[0-9a-z]+/\1$V/g"
echo "$PDF rebuilt: $PAGES pages, cache key $V"
