#!/usr/bin/env bash
# One-line release step: sync codes from the newest RELEASED checkpoints, rebuild pages, push.
# v20.0: builds are hosted on Google Drive; add the new version first:
#   python3 tools/add_release.py --tag v20.1 --name '...' --body-file notes.md --apk <drive link> --win <drive link> --ios <drive link>
# Site repo: crimsonmystique9-lang/crimsonmystique9-lang.github.io (GitHub Pages). No release binaries go to GitHub.
# Usage: bash /workspace/fortflix-site/site/tools/release_sync.sh
set -e
cd "$(dirname "$0")/.."
python3 tools/sync_codes.py "$@"
python3 tools/build.py
git add -A
if git diff --cached --quiet; then echo "site already up to date"; exit 0; fi
git commit -qm "Release sync: $(python3 -c 'import json;print(json.load(open("data/releases.json"))[0]["tag"])') + codes"
git pull --rebase -q && git push -q && echo "pushed"
