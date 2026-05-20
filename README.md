# AI Code Governance

Guardrails for teams that ship code with AI. Not anti-AI — anti-"who reviewed this?"

**The problem:** Your team uses Cursor, Claude Code, or Copilot. Code velocity is up. But nobody knows:
- How much is this costing?
- Are we shipping AI-generated security bugs?
- Which PRs need extra human scrutiny?

**This toolkit answers all three.** Install in 5 minutes, no SaaS, no API keys, runs locally.

## Quick Start

```bash
git clone https://github.com/<your-username>/ai-code-governance
cd ai-code-governance

# Run lint on any codebase
python3 cli/govern.py lint /path/to/your/project

# Track token spending
./cost-monitor/token-track.sh 30

# Print AI code review checklist
python3 cli/govern.py review

# Generate a prompt contract for your team
python3 cli/govern.py contracts init my-project
```

## What You Get

| Component | What it does | Why it matters |
|---|---|---|
| `govern lint` | Scans for 18 AI-common mistakes + 8 security patterns | Catches things humans miss in AI PR review |
| `govern cost` | Token usage & cost report per project | AI coding costs are invisible until the bill comes |
| `govern review` | 31-point AI code review checklist | Standardize "what to check" across the team |
| `govern contracts` | Prompt contract template for teams | Define what AI can do autonomously vs. needs approval |
| `govern install` | Pre-commit hook for AI code checks | Block bad AI code before it hits the repo |

## The Lint Rules

Two rule sets targeting what AI assistants commonly get wrong:

### ai-common-mistakes.yaml (10 rules)
- `AI001` — bare `except: pass` that hides errors
- `AI002` — unused imports AI left behind
- `AI003` — TODO/FIXME without owner or ticket
- `AI004` — calls to methods that don't exist (hallucinated APIs)
- `AI005` — hardcoded credentials in source
- `AI006` — functions taking user input without validation
- `AI007` — over-eager abstraction (Base class for 1 use case)
- `AI008` — comments that repeat the code
- `AI009` — DB transactions without rollback on error
- `AI010` — queries without pagination

### security.yaml (8 rules)
- `SEC001-008` — SQL injection, XSS, command injection, insecure deserialization, missing CSRF, open redirect, path traversal, JWT none algorithm

## The 31-Point Review Checklist

Organized into Security / Correctness / Quality / Architecture / Performance / Testing / AI-Specific.

Security checks are **hard gates** — all 8 must pass. Everything else: ≥ 28/31 to merge.

## Prompt Contract

The `contracts/` directory has a template that defines:
- Which model for which task
- Token budget and alert thresholds
- Four autonomy levels (autonomous → assisted → supervised → prohibited)
- Emergency override protocol
- Compliance measurement cadence

## Why This Exists

AI coding tools produce code that looks right but breaks subtly:
- Hallucinated API calls
- Security patterns copied from training data without context
- Error handling that silently swallows failures
- Over-engineered abstractions for one-off use cases

Code review catches some of this. But without a systematic checklist and automated scanning, stuff slips through. This toolkit closes that gap.

## How to Charge for This

If you're a freelancer or consultant:
1. Run `govern lint` on a prospect's codebase as a free audit
2. Deliver the findings report — it sells itself
3. Offer the full setup: contract, hooks, team training
4. Monthly retainer for rules updates and cost monitoring

## License

Apache 2.0
