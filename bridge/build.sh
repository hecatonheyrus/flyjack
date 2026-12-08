#!/usr/bin/env bash
# Bundle the blackjack engine from its own repository into bridge/build/.
# The engine source is not copied into this repository; its commit and digest
# are recorded so every run can be traced to the exact rules that were played.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
src="${BLACKJACK_REPO:-$HOME/claude/blackjack}"
esbuild="$(ls -d "$src"/node_modules/.pnpm/esbuild@*/node_modules/esbuild/bin/esbuild | sort -V | tail -1)"
mkdir -p "$here/build"
"$esbuild" "$here/server.ts" --bundle --platform=node --format=esm --target=node22 \
  --alias:@engine="$src/engine" --outfile="$here/build/server.mjs" --log-level=warning
commit="$(git -C "$src" rev-parse HEAD)"
dirty="$(git -C "$src" status --porcelain -- engine | wc -l | tr -d ' ')"
digest="$(cd "$src" && find engine -type f -name '*.ts' | sort | xargs sha256sum | sha256sum | cut -d' ' -f1)"
printf '{"engine_repo":"%s","engine_commit":"%s","engine_uncommitted_files":%s,"engine_ts_sha256":"%s","bundle_sha256":"%s"}\n' \
  "blackjack" "$commit" "$dirty" "$digest" "$(sha256sum "$here/build/server.mjs" | cut -d' ' -f1)" > "$here/build/provenance.json"
cat "$here/build/provenance.json"
