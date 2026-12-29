#!/usr/bin/env bash
# Read-only smoke test for this static Pages site. Never echo response bodies.
set -euo pipefail
cd "$(dirname "$0")/../.."
url=${1%/}
[[ $url =~ ^https://[a-zA-Z0-9.-]+(/[a-zA-Z0-9._-]+)*$ ]] || exit 2
host=${url#https://}
host=${host%%/*}
tmp=$(mktemp -d)
trap 'rm -f "$tmp/body"; rmdir "$tmp"' EXIT
fail=0
request() {
  code=$(curl -sS --max-time 25 --retry 2 --proto '=https' --max-filesize 2097152 \
    -H 'Cache-Control: no-cache' "${route[@]}" -o "$tmp/body" -w '%{http_code}' \
    "$url/$1?probe=$(date +%s)-$RANDOM") || code=000
}
bad() { printf 'FAIL %s HTTP %s\n' "$1" "$code"; fail=1; }
markers() {
  LC_ALL=C grep -aiEq '<[?]php|RewriteEngine|parameters:|\$databases|"require"[[:space:]]*:|BEGIN .*PRIVATE KEY|DB_PASSWORD=|ref: refs/heads/' "$tmp/body"
}
check_site() {
  for path in index.html share.json player.9588432bec.js player-license.txt optimize-storage.zip; do
    if [[ $path == index.html ]]; then request ''; else request "$path"; fi
    if [[ $code != 200 ]] || ! cmp -s "docs/$path" "$tmp/body"; then bad "$path"; fi
  done
  for path in .htaccess .env .env.local .git/HEAD .git/config .git/index backup.zip dump.sql error.log \
    index.html.bak index.html.old .index.html.swp 'index.html~' .vscode/settings.json \
    src/ src/index.js config.json package.json package-lock.json yarn.lock pnpm-lock.yaml \
    node_modules/ scripts/scan.py SKILL.md skills/optimize-storage/SKILL.md skills/optimize-storage/scripts/scan.py tests/test_scan.py .github/workflows/test.yml \
    player.js player.9588432bec.js.map index.js.map style.scss; do
    request "$path"
    if [[ $code != 403 && $code != 404 ]] || markers; then bad "$path"; fi
  done
  for path in "missing-$RANDOM" ".well-known/acme-challenge/missing-$RANDOM"; do
    request "$path"
    if [[ $code != 404 ]] || markers; then bad "$path"; fi
  done
  request .well-known/security.txt
  if [[ $code != 200 && $code != 404 ]] || markers; then bad security.txt; fi
}
route=(--silent)
check_site
if [[ -n ${ORIGIN_IP:-} ]]; then
  route=(--resolve "$host:443:$ORIGIN_IP")
  check_site
fi
exit "$fail"
