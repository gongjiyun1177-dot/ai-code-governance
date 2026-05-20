#!/bin/bash
# ai-code-governance — Token cost tracker
# Usage: ./cost-monitor/token-track.sh [days]

DAYS=${1:-7}
NOW=$(date +%s)
START=$((NOW - DAYS * 86400))

echo "=== AI Token Cost Report ($DAYS days) ==="

# Claude Code session logs
CLAUDE_DIR="$HOME/.claude/projects"
TOTAL=0
SESSION_COUNT=0

if [ -d "$CLAUDE_DIR" ]; then
    for manifest in "$CLAUDE_DIR"/*/session-manifest.json; do
        [ -f "$manifest" ] || continue
        tokens=$(python3 -c "
import json,sys
try:
    d = json.load(open('$manifest'))
    print(d.get('total_tokens', 0))
except: print(0)
" 2>/dev/null)
        TOTAL=$((TOTAL + tokens))
        SESSION_COUNT=$((SESSION_COUNT + 1))
    done
fi

# GitHub Copilot usage (if gh CLI available)
COPILOT_TOKENS=0
if command -v gh &>/dev/null; then
    COPILOT_TOKENS=$(gh api /user/copilot/usage --jq '.total_tokens // 0' 2>/dev/null || echo 0)
fi

TOTAL=$((TOTAL + COPILOT_TOKENS))

# Blended pricing: $3/1M input, $15/1M output, ~$9/1M blended
COST=$(python3 -c "print(f'{(float($TOTAL) / 1000000 * 9):.2f}')")

echo "  Sessions:       $SESSION_COUNT"
echo "  Total tokens:   $(printf "%'d" $TOTAL)"
echo "  Est. cost:      \$$COST"
echo ""

# Per-project breakdown
echo "=== Per-Project ==="
for proj in "$CLAUDE_DIR"/*/; do
    [ -d "$proj" ] || continue
    name=$(basename "$proj")
    ptokens=$(python3 -c "
import json,os,glob
t=0
for f in glob.glob('$proj/*/session-manifest.json'):
    try: t+=json.load(open(f)).get('total_tokens',0)
    except: pass
print(t)
" 2>/dev/null)
    if [ "$ptokens" -gt 0 ] 2>/dev/null; then
        pcost=$(python3 -c "print(f'{(float($ptokens) / 1000000 * 9):.2f}')")
        printf "  %-30s %'12d tokens  \$%s\n" "$name" "$ptokens" "$pcost"
    fi
done

echo ""
echo "  TIP: Set spending alerts with 'govern cost --alert \$50'"
