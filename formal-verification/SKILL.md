---
name: formal-verification
description: "Choose economical verification for a specific correctness claim. Use for verification tradeoffs, invariants, exhaustive cases, protocol interleavings or proof requests. Skip routine changes with an adequate known check."
---

# Choose evidence for one claim

Use within the existing task and evidence record. Preserve all required tests,
independent checks, reviews and gates. This skill adds no workflow stage.

1. **Set the target.** From the approved rule, name the observable failure,
   boundary and necessary coverage. Distinguish one scenario, representative
   cases, every case in a stated domain, and a universal guarantee. Include
   failure paths where harm could persist. Flag ambiguous policy instead of
   proving a guess. High impact calls for stronger evidence at the affected
   boundary. It does not itself select a prover.
2. **Subtract coverage.** Inspect assertions and raw results for this revision,
   configuration, data and dependencies. Count checks already required once.
   If they cover the target, stop adding work. Recheck only affected claims
   when inputs change.
3. **Filter before comparing costs.** Discard methods that cannot expose the
   failure or meet the required coverage. Use the smallest sufficient combination
   when claims span boundaries. The rows are alternatives, not a sequence.

| Missing evidence | Candidate | Limit |
| --- | --- | --- |
| Static change or known regression | Diff, type check or focused failing-then-passing example | Only the inspected fact or case |
| Wiring, permissions, persistence, timing | Real entry point, read-back or controlled race in a safe fixture | Observed environment and schedules |
| Small finite rule | Enumerate real code against an independent table | All listed inputs only |
| Broad inputs or sequences | Existing generator with an independent property and replayable failures | Samples only |
| Every ordering in a small protocol | Exhaust reachable model states and replay critical traces on code | Modeled transitions only |
| All inputs beyond feasible enumeration | Existing proof tool with checked contracts or a solver on the exact rule | Encoded semantics and assumptions only |

4. **Minimize added cost.** Compare only viable plans. Include context and
   output tokens, setup and run time, review, new dependencies and future
   upkeep. Drop a plan if another costs no more on every dimension and less
   on one. For tradeoffs use the user's constraint first, then prefer existing
   maintained checks with fewer new artifacts and less measured effort.
   Use estimates when needed and label them. Skip speculative benchmarks.
   A maintained proof can be cheaper than new tests.
5. **Run and stop.** For formal work only, open [the method guide](references/method.md).
   Bound optional work before starting. Stop once sufficient, on a decisive
   failure, or when further work cannot close the gap within budget. Preserve
   the smallest failing case for regression. If no feasible plan suffices,
   report the uncovered claim and least costly next step. Never downgrade
   the claim to fit a budget.

In the existing evidence row include the rule, target revision, chosen check
and why, command/output pointer, scope, result and remaining gap. Keep long
logs out of context. A model result alone cannot mark production behavior
VERIFIED. Use the host's existing statuses.
