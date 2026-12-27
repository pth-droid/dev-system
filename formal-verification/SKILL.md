---
name: formal-verification
description: "Choose cost-effective checks for invariants, exhaustive cases, concurrency, eventual progress, TLA+/TLC or proof requests. Use when verification choices matter. Skip routine work with adequate evidence."
---

# Choose sufficient evidence at the lowest added cost

Keep all required tests, independent checks, reviews and gates. Use the
existing task and evidence record.

1. **Define each claim.** Name the approved rule, failure, affected boundary
   and required coverage. Include harmful failure paths. Flag unclear policy.
   Distinguish finding one bug from excluding all such bugs. High impact
   warrants stronger evidence at the affected boundary.
2. **Reuse evidence.** Inspect assertions and raw results for the candidate,
   data, configuration and dependencies. Carry evidence forward only where
   permitted and the diff shows unchanged relevant inputs. Record both
   revisions. Honor exact-revision checks. If covered, stop adding work.
3. **Filter by coverage.** Keep checks that can expose the failure and
   meet the claim. If a claim is blocked, cover the others. Choose among
   these alternatives without running each one.

| Claim | Candidate and scope |
| --- | --- |
| Static edit or known regression | Inspect the diff or reproduce the specific failure with a focused test |
| Wiring, storage or timing | Check the real entry point, read back effects or force a race in a safe fixture |
| Small finite rule | Check every input on real code against an independent table |
| Representative values or sequences | Use an existing generator and independent property. Keep a replay case |
| Safety across all orders in a small protocol | Explore all reachable model states. Replay critical traces on code |
| Eventual completion, deadlocks or a maintained TLA+ protocol | Consider [TLA+ and TLC](references/tla.md) for a small model when cheaper checks leave a gap |
| Universal rule beyond enumeration | Use a checked contract or solver with matching semantics and explicit assumptions |

4. **Compare total added cost.** Count shared checks and setup once. Give
   required runs credit for coverage without charging again. Compare tokens,
   elapsed time, review, dependencies and upkeep. Discard plans worse on
   one measure and no better on the others. For tradeoffs follow the user's
   priority, then prefer maintained checks with less new work. Use measured
   costs when available. Label estimates. One slow check can cost more than two.
5. **Run selectively.** Open [the guide](references/method.md) only for formal
   work. Bound optional effort before starting. Stop per claim when covered,
   disproved or out of budget. Preserve a minimal failure for regression.
   If no plan suffices, report the gap and cheapest useful next step.
   Never weaken a guarantee to fit a budget.

Record the rule, revision, choice and reason, command and output pointer,
scope, result and remaining gap. Keep long logs out of context. Use existing
statuses. A model alone cannot mark production behavior VERIFIED.
