#!/bin/sh
# Installs the pack into a throwaway HOME and checks it end to end.
# usage: verify_install.sh <repo-url-or-local-path> <count>
set -eu
source=${1:?usage: verify_install.sh <repo-url-or-local-path> <count>}
expected=${2:?count}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
if [ -d "$source" ]; then cp -R "$source" "$tmp/mobile-app-ads-claude-skills"; else git clone "$source" "$tmp/mobile-app-ads-claude-skills"; fi
# A decoy shared folder proves the skills resolve their own pack folder, not a neighbor.
# The marker is built at run time, so this script's own text (shipped in app-ads-shared) never matches it.
marker="decoy-$$-$(date +%s)"
mkdir -p "$tmp/home/.claude/skills/references"
echo "$marker" > "$tmp/home/.claude/skills/references/thresholds.md"
(cd "$tmp" && HOME="$tmp/home" sh -c 'mkdir -p ~/.claude/skills; cp -r mobile-app-ads-claude-skills/*-app-ads mobile-app-ads-claude-skills/app-ads-shared ~/.claude/skills/')
i="$tmp/home/.claude/skills"
count=$(find "$i" -mindepth 1 -maxdepth 1 -type d -name '*-app-ads' -exec test -f '{}/SKILL.md' \; -print | wc -l | tr -d ' ')
[ "$count" = "$expected" ] || { echo "FAIL: found $count skill folders, expected $expected"; exit 1; }
paths=0
for s in "$i"/*-app-ads/SKILL.md; do
  for r in $(grep -Eo '\.\./app-ads-shared/(scripts|references)/[A-Za-z0-9_.-]+' "$s" | sort -u); do
    test -e "$(dirname "$s")/$r" || { echo "FAIL: $s points at missing $r"; exit 1; }
    paths=$((paths+1))
  done
done
if grep -R -- "$marker" "$i/app-ads-shared" >/dev/null; then echo "FAIL: decoy resolved"; exit 1; fi
python3 "$i/app-ads-shared/scripts/validate-skills.py" --expect "$expected"
python3 "$i/app-ads-shared/scripts/selftest.py"
d="$i/app-ads-shared/examples/data"
s="$i/app-ads-shared/scripts"
python3 "$s/cpu.py" "$d/cpu_campaigns.csv" --window-days 30 --compare "$d/cpu_previous.csv" --affordable-cost 110 --trial-days 7 --as-of 2026-11-16 --window-end 2026-10-16 --payer-day 30 >/dev/null
python3 "$s/conversion_rate.py" "$d/conversion_cohorts.csv" --as-of 2026-11-16 --trial-days 7 >/dev/null
python3 "$s/retention.py" "$d/retention_cohorts.csv" --as-of 2026-11-16 >/dev/null
python3 "$s/roas_horizon.py" "$d/roas_cohorts.csv" --as-of 2026-11-16 --net-share 0.85 >/dev/null
python3 "$s/count_check.py" "$d/platform_counts.csv" >/dev/null
python3 "$s/count_check.py" "$d/event_counts.csv" --events >/dev/null
python3 "$s/bid_event.py" "$d/bid_events.csv" --platform google --splits 2 --spend 21000 --affordable-cost 110 --daily-budget 700 >/dev/null
python3 "$s/skan_check.py" "$d/skan_postbacks.csv" --purchase-from 31 >/dev/null
python3 "$s/window_fit.py" "$d/window_users.csv" --as-of 2026-11-16 --window-days 7 >/dev/null
python3 "$s/onboarding_steps.py" "$d/onboarding_funnel.csv" >/dev/null
python3 "$s/fatigue.py" "$d/fatigue_daily.csv" >/dev/null
echo "PASS: installed $count skill folders; checked $paths shared paths; decoy collision did not resolve; ran 10 installed helpers"
