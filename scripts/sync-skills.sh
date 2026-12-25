#!/usr/bin/env bash
# Sync the shared skills from the public skills repo into .claude/skills and .agents/skills.
#
#   scripts/sync-skills.sh --check   report only (exit 0 = in sync, 1 = content differs)
#   scripts/sync-skills.sh           copy the skills and update .lab/skills.json
#
# The skills repo is public, so this needs no repo attachment or token: an anonymous
# `git clone` over HTTPS is enough. Content is compared, not just commit ids: a merge
# commit on the skills repo with identical files only moves the pointer in .lab/skills.json.
# Lab-only skills (the "local" list in .lab/skills.json, such as lab-tutor) live only in this
# repo: they are left out of the comparison and kept when the shared skills are copied.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

url="$(python3 -c "import json;print(json.load(open('.lab/skills.json'))['source'])" 2>/dev/null || true)"
case "$url" in
  https://*) ;;
  "" | *) url="https://github.com/doikenichi/spec-driven-tdd-agent-skills" ;;
esac
current="$(python3 -c "import json;print(json.load(open('.lab/skills.json')).get('commit',''))")"
read -r -a local_skills <<<"$(python3 -c "import json;print(' '.join(json.load(open('.lab/skills.json')).get('local',[])))")"
excludes=()
for name in "${local_skills[@]}"; do excludes+=(-x "$name"); done

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
git clone --quiet --depth 1 "$url" "$tmp/repo"
head="$(git -C "$tmp/repo" rev-parse HEAD)"

differs=0
for dir in .claude/skills .agents/skills; do
  if ! diff -rq "${excludes[@]}" "$tmp/repo/skills" "$dir" >/dev/null 2>&1; then differs=1; echo "content differs: $dir"; fi
done

if [ "${1:-}" = "--check" ]; then
  if [ "$differs" -eq 0 ] && [ "$current" = "$head" ]; then echo "in sync at $head"; exit 0; fi
  if [ "$differs" -eq 0 ]; then echo "same content; pointer moves $current -> $head"; exit 0; fi
  echo "skills changed upstream: $current -> $head"; exit 1
fi

for dir in .claude/skills .agents/skills; do
  mkdir -p "$tmp/keep/$dir"
  for name in "${local_skills[@]}"; do
    if [ -d "$dir/$name" ]; then cp -r "$dir/$name" "$tmp/keep/$dir/"; fi
  done
  rm -rf "$dir"; mkdir -p "$dir"; cp -r "$tmp/repo/skills/." "$dir/"
  cp -r "$tmp/keep/$dir/." "$dir/"
done
python3 - "$head" <<'PY'
import json, sys
path = ".lab/skills.json"
data = json.load(open(path))
data["commit"] = sys.argv[1]
json.dump(data, open(path, "w"), indent=2)
open(path, "a").write("\n")
PY
echo "synced to $head"
git status --short .claude/skills .agents/skills .lab/skills.json | head -20
