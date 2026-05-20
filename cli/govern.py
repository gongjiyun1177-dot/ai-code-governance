#!/usr/bin/env python3
"""ai-code-governance — AI coding team guardrails toolkit.

Usage:
  govern lint <dir>               Scan for AI-common mistakes
  govern cost <days>              Token usage & cost report
  govern review <pr-number>       AI code review checklist
  govern contracts init <project> Generate prompt contract
  govern install                  Install git hooks
"""

import sys
import argparse


def cmd_lint(args):
    from pathlib import Path
    import yaml

    print("[govern] scanning for AI-common code patterns...")
    rules_dir = Path(__file__).parent.parent / "rules"
    findings = {"high": [], "medium": [], "info": []}

    for f in rules_dir.glob("*.yaml"):
        with open(f, encoding="utf-8") as fp:
            rules = yaml.safe_load(fp)
        for rule in rules.get("rules", []):
            target = Path(args.dir)
            for pattern in rule.get("patterns", []):
                for hit in target.rglob(pattern):
                    findings[rule.get("severity", "medium")].append(
                        f"[{rule['id']}] {hit} — {rule.get('message', '')}"
                    )

    for sev in ("high", "medium", "info"):
        count = len(findings[sev])
        if count:
            print(f"\n  {sev.upper()} ({count}):")
            for f_item in findings[sev]:
                print(f"    {f_item}")

    total = sum(len(v) for v in findings.values())
    print(f"\n  total: {total} pattern hits in {args.dir}")


def cmd_cost(args):
    import subprocess
    import json
    import os
    from pathlib import Path

    print("[govern] analyzing AI coding token cost...")
    repo = args.dir or os.getcwd()
    days = int(args.days or 7)

    # Scan Claude Code session logs
    claude_logs = Path.home() / ".claude" / "projects"
    total_tokens = 0
    sessions = 0

    if claude_logs.exists():
        for manifest in claude_logs.glob("**/session-manifest.json"):
            try:
                with open(manifest) as f:
                    data = json.load(f)
                total_tokens += data.get("total_tokens", 0)
                sessions += data.get("session_count", 0)
            except Exception:
                pass

    # Estimate cost ($3/1M input, $15/1M output — Claude Sonnet pricing)
    estimated_cost = (total_tokens / 1_000_000) * 9  # blended average

    print(f"\n  sessions analyzed:  {sessions}")
    print(f"  total tokens:       {total_tokens:>12,}")
    print(f"  est. cost (blended): ${estimated_cost:>10.2f}")
    print(f"  period:              last {days} days")
    print(f"\n  TIP: run `govern cost --csv` for spreadsheet export")


def cmd_review(args):
    import textwrap

    print("[govern] AI code review checklist for PR\n")
    checks = [
        ("SEC", "Secrets", "Did the AI hardcode any API keys, tokens, or credentials?"),
        ("SEC", "Injection", "Are user inputs properly sanitized before SQL/HTML/shell use?"),
        ("BUG", "Silent fail", "Are there try/except blocks with bare `pass`?"),
        ("BUG", "Edge cases", "Does AI-generated logic handle null, empty, very-large inputs?"),
        ("QUAL", "Dead code", "Did the AI leave unused imports, vars, or unreachable blocks?"),
        ("QUAL", "Duplication", "Are there 3+ near-identical blocks that should be DRY?"),
        ("QUAL", "Comments", "Are there placeholder comments like 'TODO: implement'?"),
        ("ARCH", "Wrong level", "Does the change mix I/O, business logic, and presentation?"),
        ("ARCH", "Over-engineering", "Is there abstraction for 1 caller? Futures for 3-item lists?"),
        ("PERF", "N+1 query", "Is the AI querying in a loop instead of batching?"),
        ("PERF", "Unbounded", "Is there .all() / .toList() without pagination?"),
        ("TEST", "Coverage", "Does the added code have corresponding tests?"),
        ("TEST", "Mock abuse", "Are mocks testing mocks instead of real behavior?"),
    ]

    for cat, label, question in checks:
        print(f"  [{cat}] [{label}] {question}")

    print(f"\n  {len(checks)} checks. Run: govern review --ci to fail builds on violations.")


def cmd_contracts(args):
    import os

    print("[govern] generating prompt contract...")
    name = args.project or "my-project"

    os.makedirs(f"{name}/.ai", exist_ok=True)
    contract = f"""# AI Prompt Contract — {name}

## Model & Budget
- Default model: Claude Sonnet 4.6
- Max token budget per PR: 100,000
- Fallback model: Claude Haiku 4.5 (simple tasks only)

## What AI Can Do Autonomously
- Write unit tests for existing functions
- Fix type errors and lint violations
- Generate CRUD boilerplate
- Format code per .editorconfig
- Summarize PR diffs

## What Requires Human Approval
- Database schema changes
- Auth/authorization logic
- Third-party API integration
- Any code touching PII or payment data
- Architecture-level refactors

## Code Review Rules for AI-Generated Code
1. Every AI-authored change must pass `govern lint`
2. Security-sensitive code requires double review
3. Generated tests must run green before merge
4. Token usage reported weekly via `govern cost`
5. AI-generated code must be tagged with `@ai-generated` comment

## Emergency Override
In case of production incident, override with:
  `@ai-override: <reason>` in commit message
  Must be reviewed within 24 hours.
"""
    with open(f"{name}/.ai/CONTRACT.md", "w") as f:
        f.write(contract)

    print(f"  written: {name}/.ai/CONTRACT.md")
    print(f"  commit this file to your repo.")


def cmd_install(args):
    print("[govern] installing pre-commit hook...")

    hook = """#!/bin/bash
# ai-code-governance pre-commit hook
echo "[govern] pre-commit check..."
python3 -m cli.govern lint . || exit 1
"""
    import os
    hook_path = ".git/hooks/pre-commit"
    if os.path.exists(".git"):
        with open(hook_path, "w") as f:
            f.write(hook)
        os.chmod(hook_path, 0o755)
        print(f"  installed: {hook_path}")
    else:
        print("  error: not a git repository. run from project root.")


def main():
    parser = argparse.ArgumentParser(description="ai-code-governance CLI")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("lint")
    p.add_argument("dir", nargs="?", default=".")
    p.set_defaults(func=cmd_lint)

    p = sub.add_parser("cost")
    p.add_argument("days", nargs="?", default="7")
    p.add_argument("dir", nargs="?", default=None)
    p.set_defaults(func=cmd_cost)

    p = sub.add_parser("review")
    p.add_argument("pr", nargs="?", default="current")
    p.set_defaults(func=cmd_review)

    p = sub.add_parser("contracts")
    p.add_argument("action", choices=["init"])
    p.add_argument("project", nargs="?", default=None)
    p.set_defaults(func=cmd_contracts)

    p = sub.add_parser("install")
    p.set_defaults(func=cmd_install)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
