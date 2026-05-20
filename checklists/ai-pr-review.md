# AI Code Review Checklist

Use this for every PR that contains AI-generated or AI-assisted code.

---

## Security (must pass)

- [ ] **SEC-01** No hardcoded credentials, API keys, or tokens
- [ ] **SEC-02** User input is validated and sanitized
- [ ] **SEC-03** Database queries use parameterized statements (no string interpolation)
- [ ] **SEC-04** No unsafe deserialization (pickle, eval, innerHTML)
- [ ] **SEC-05** Authentication/authorization checks are present on new endpoints
- [ ] **SEC-06** No path traversal via user-supplied file paths
- [ ] **SEC-07** Redirects don't use unsanitized user input
- [ ] **SEC-08** JWT verification enforces algorithm (no `none`)

## Correctness

- [ ] **BUG-01** Error handling doesn't silently swallow exceptions (`except: pass`)
- [ ] **BUG-02** Edge cases handled: null/None, empty list, zero, very large input
- [ ] **BUG-03** Off-by-one errors checked in loops and array access
- [ ] **BUG-04** Async/await usage is correct (no fire-and-forget without error handling)
- [ ] **BUG-05** Type conversions are explicit (no implicit coercion bugs)
- [ ] **BUG-06** No race conditions in concurrent code paths

## Code Quality

- [ ] **QUAL-01** No dead code left by AI (unused imports, vars, unreachable blocks)
- [ ] **QUAL-02** No placeholder comments: `TODO`, `FIXME`, `HACK` without ticket reference
- [ ] **QUAL-03** Comments explain WHY, not WHAT (no `# increment counter by 1`)
- [ ] **QUAL-04** Functions are reasonably sized (under ~50 lines)
- [ ] **QUAL-05** No near-duplicate blocks that should be extracted
- [ ] **QUAL-06** Naming is consistent with project conventions

## Architecture

- [ ] **ARCH-01** No over-engineering: no factories for 1 implementation, no interfaces for 1 class
- [ ] **ARCH-02** New dependency added? Justified, maintained, license-compatible
- [ ] **ARCH-03** Business logic is separated from I/O and presentation
- [ ] **ARCH-04** AI didn't break existing module boundaries
- [ ] **ARCH-05** Database schema changes are backward-compatible or explicitly breaking

## Performance

- [ ] **PERF-01** No N+1 queries (querying in a loop)
- [ ] **PERF-02** Collections have pagination (no `.all()` without limit)
- [ ] **PERF-03** No unnecessary data copies or large in-memory operations
- [ ] **PERF-04** Heavy computation isn't on the hot path without caching

## Testing

- [ ] **TEST-01** New code has tests
- [ ] **TEST-02** Tests verify behavior, not implementation details
- [ ] **TEST-03** Edge cases are tested (not just happy path)
- [ ] **TEST-04** Mocks don't mock the system under test

## AI-Specific

- [ ] **AI-01** AI-generated code is tagged with `@ai-generated` comment
- [ ] **AI-02** Hallucinated APIs checked: does this method actually exist?
- [ ] **AI-03** The AI didn't repeat itself across files (check for copy-paste patterns)
- [ ] **AI-04** Token budget for this change is within project limits

---

**Result:** ___ / 31 checks passed

**Gate:** ≥ 28 to merge. Security checks (SEC-01 through SEC-08) must ALL pass.
