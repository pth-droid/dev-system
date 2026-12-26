# Verification choices and checks, 2026-12-26

Use [the skill](../formal-verification/SKILL.md) for a named claim.
For example, ask "Use formal-verification to check whether retrying can
create two records. Reuse the existing tests where they cover that risk."
This is an optional method. The standard install and workflow are unchanged.

## Why these choices

- [AWS engineering experience](https://lamport.azurewebsites.net/tla/formal-methods-amazon.pdf)
  describes design errors in concurrent systems despite extensive testing.
  This supports selective modeling of event order. It gives no cost estimate
  for this workflow or implementation guarantee.
- [Hypothesis stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html)
  generates sequences and explains when simpler input generation suffices.
  Use it for finding failures where representative coverage meets the need.
- [Alloy commands and scopes](https://alloy.readthedocs.io/en/latest/language/commands.html)
  distinguish finding a valid example from seeking counterexamples within a
  scope. Check reachability before giving credit for a safety result.
- [Dafny verification optimization](https://dafny.org/dafny/VerificationOptimization/VerificationOptimization)
  describes sensitivity to extra facts and changes in verification conditions.
  Include proof upkeep and timeout risk in cost comparisons.

## Observations

Run `python -B -m unittest validation.test_finite` from the package root.
Six tests passed on Windows with Python 3.14.4. The suite compares the checker
with an independent reachability calculation for all 512 directed graphs
on three vertices, each with three choices of forbidden vertex. It also
checks unequal path lengths, multiple starts, missing witnesses, limits,
invalid input and the reservation example. Scratch changes that skipped
the invariant, treated a limit as success or used a stack instead of a
queue each caused failures. The unequal-path test was added after the
stack change escaped the original tests.

Run `python -B formal-verification/scripts/example.py` for the demonstration.
The sequential schedule passes even with the fault. One controlled overlap
already exposes it. An independent enumeration finds double booking in four
of six legal orders of two reads and two writes. These are counts, not
probabilities. The checker finds a four-step failure. The atomic alternative
has three reachable states and two transitions. A regression for the known
overlap can use one example. A claim about every ordering needs full coverage
within the specified model. Neither establishes database behavior.

Local timing was about 10 microseconds per pair of models in a warm interpreter
(median of five batches of 10,000 pairs using Python timeit). This excludes
startup, specification, review and agent costs. It only characterizes this
tiny example.

Two independent skill trials, each run once, produced these decisions.

| Input | Observed choice |
| --- | --- |
| Tooltip with current screenshot and passing build | Reuse both |
| Two workers start one job after separate observations | Executed a model and found a four-step violation |
| Twelve shipping bands and an approved table | Enumerate the real implementation |
| Current sample, previous proof, all finite lists required | Rerun the existing proof on the candidate |
| Passing policy model and HTTP rejection status | Add a storage comparison through the endpoint test |
| Required proof times out | Leave the universal claim open |

Only the worker model ran in these trials. The other decisions were planning
exercises. A follow-up clarification limits optional mutation work on an
already checked model. No application rollout or token savings were measured.

## Evaluate cost on actual changes

For comparable work, use existing run logs and usage records. Compare the
extra input and output tokens, elapsed time, added dependencies and recurring
edits with the previous sufficient method. Include rework and missed defects.
If ordinary checks catch the same failures and meet the same claim for less,
keep them. Retain a model when it closes a repeatable gap at acceptable cost.
Avoid counting a weaker check as a saving or running two full plans by default.
