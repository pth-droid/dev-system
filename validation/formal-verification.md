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
- [Programming Z3](https://theory.stanford.edu/~nikolaj/programmingz3.html)
  explains the solver interface and its logical theories. The experiment
  below uses mathematical integers and a search for a counterexample.

## 4.16 optional TLA+ checks

See [when to use TLC](../formal-verification/references/tla.md). Run
`python -B -m unittest discover -s validation` from the repository root.
For the live checks set `TLA2TOOLS_JAR` and supply Java as described in
the guide. Without the JAR, live cases are explicitly skipped. The remaining
tests include incomplete, duplicate and contradictory output and a wrong JAR.
No project needs Java to use the Python checker.

- With Java 21 and TLC 1.8.0 the [seat model](Seat.tla) exposed the split
  read and write in four actions. The atomic case had three distinct states.
  In five local Windows trials the median elapsed time to check both variants
  was 0.066 s with the Python example and 2.16 s with TLC. This includes one
  Python process for the pair versus two runner and JVM launches, with TLC
  also checking for deadlocks and saving evidence. It excludes model writing,
  installation and review. Prefer the smaller tool for this safety question.
- [OrderSync](../formal-verification/assets/OrderSync.tla) showed why the
  extra check can matter. Lost acknowledgement and no deduplication allowed
  two copies. Deduplication alone passed the invariant in four states but
  failed eventual completion. A duplicate acknowledgement fixed the loop
  within this model. With weak fairness removed, TLC found a stuttering run.
- A separate SQLite exercise used a file database and another reader. After
  a lost first reply the unguarded write produced counts 0, 1, 2. A unique
  key kept one row but the worker still retried when it received no success
  on conflict. Acknowledging the existing row finished with one copy. This
  exercise compared finite prefixes only. It says nothing about a live service.
- An independent two-boat model exposed a stale configuration setting,
  missed choices under random sampling and a repeated action name in a
  stuttering trace. The runner now checks supplied names and values with
  TLC, blocks common sampling operators and reads the loop type from the log.
  A declared but unused option still needs a sensitivity check.
- TLC by itself returned zero on an empty initial state set and a constant
  check in the trials. The runner rejects both. Coverage and a successful
  temporal run still cannot detect a wrong abstraction, assumptions that
  imply the answer or an unreachable antecedent inside a formula. Compare
  controls and code. Use a fresh review of tool output before changing the
  pinned version, especially the [message IDs](https://github.com/tlaplus/tlaplus/blob/v1.8.0/tlatools/org.lamport.tlatools/src/tlc2/output/EC.java).

## 4.15 reliability checks, 2026-12-27

Run `python -B -m unittest discover -s validation` at the package root.
The 4.15 suite had 24 tests. It needs Python and SQLite from its standard
library. The skill itself still runs without SQLite.

- The 4.14 checker accepted `("idle", "idle")` as the collection of starts,
  then reported one state and zero transitions as complete. Wrap each
  initial state in a nonempty list, for example `[("idle", "idle")]`.
  Callers that supplied tuples as the outer container must migrate. The
  bundled model also rejects missing phases and wrong state shapes.
- If the first state over the storage cap breaks the rule, the checker
  returns the counterexample without storing another key. Otherwise it
  reports a limit. It never credits an unexamined transition.
- The SQLite replay reads each write from the other connection. For a
  one-seat policy, counts 0, 1, 2 diverge at the second write. Counts
  0, 1, 1 match that run. A Boolean success flag cannot stand in for a count.
  The policy compares actual effects, independently of the scheduling model.
- The tests caught all 32 deliberate faults tried in isolated copies,
  including an extra edge, zero and Boolean limits, missing start validation
  and ignoring witness checks on equal arrivals. This is a one-off sample.
- An independent check compared first mismatch locations across 41,472
  traces of four observations on all directed graphs with three vertices.
  All agreed. The four-vertex shortest-path comparison also passed again.
- Run `python -B formal-verification/scripts/example.py --format plain`
  for the four actions or select `--format mermaid` for the diagram source.
  The rendered example showed five states linked in order. It illustrates
  one failure path and omits the other schedules.

The entry instructions are unchanged. No additional tool or check is
required on ordinary tasks. The figures below for timings and text size
describe the earlier revision.

## 4.13 checker observations

Run `python -B -m unittest validation.test_finite` from the package root.
Eleven tests passed on Windows with Python 3.14.4. The suite compares the checker
with an independent reachability calculation for all 512 directed graphs
on three vertices, each with three choices of forbidden vertex. It also
checks unequal path lengths, multiple starts, missing witnesses, limits,
invalid input and the reservation example. A separate one-off check used
Floyd-Warshall distances for all 65,536 directed graphs with four vertices
and fixed start 0. All 262,144 comparisons matched for reachability and
shortest failure length.

The checker now rejects implicit Boolean use because even a failing result
was truthy. Duplicate starts count once against the limit. The checker
inspects all starts before exploring real transitions and checks incoming
values even if they compare equal, such as positive and negative zero.
The model must still represent all differences that affect future behavior.
Scratch changes that skipped the invariant, treated a limit as success,
replaced the queue with a stack or skipped equal arrivals each caused test
failures. The unequal-path test was added after the stack change escaped the
original tests.

Run `python -B formal-verification/scripts/example.py` for the demonstration.
The sequential schedule passes even with the fault. One controlled overlap
already exposes it. An independent enumeration finds double booking in four
of six legal orders of two reads and two writes. These are counts, not
probabilities. The checker finds a four-step failure. The atomic alternative
has three reachable states and two transitions. A regression for the known
overlap can use one example. A claim about every ordering needs full coverage
within the specified model. Neither establishes database behavior.

A separate test replays that trace on two SQLite 3.50.4 connections to a
temporary file. Both read an empty seat before writing. The unguarded case
accepted two writes and a fresh connection read two reservations. Checking
availability in the update itself accepted one write and the reader found
one reservation. Removing the guard made the test fail. This covers the
controlled schedule on this fixture. It cannot certify a production database
or a different isolation level.

Local timing was about 9 microseconds per pair of models in a warm interpreter
(median of five batches of 10,000 pairs using Python timeit). This excludes
startup, specification, review and agent costs. It only characterizes this
tiny example.

## Direct tests versus a proof

Consider a single reservation with nonnegative capacity, seats held between
zero and capacity, and a positive request. Accept only requests that fit
the remaining seats. Can acceptance ever exceed capacity?

- Direct Python checks compared the guard with the resulting total for
  capacities 0 through 12, every legal held count and requests 1 through 13.
  All 1,183 combinations agreed. Choose this if these are the entire domain
  and the test calls the actual rule. The experiment used a fixture.
- To cover **all** such integers, [the optional Z3 example](reservation.smt2)
  first checks that acceptance is possible. It then asks for overbooking,
  and repeats with a faulty guard that ignores held seats. Z3 4.15.4
  returned `sat`, `unsat`, `sat`. Its counterexample had one seat, one
  already held and one requested. Direct arithmetic confirmed the fault.
  This checks the rule alone. It assumes a single up-to-date state.
  Concurrent requests need separate evidence.
- Reproduce with `z3 -T:5 validation/reservation.smt2` where the CLI is
  available. Check all three answers and the final witness. Here the
  Python binding ran the file in a temporary environment. No solver is
  required to use the skill or run its Python tests.

Median warm time was about 0.06 ms for the finite table and 0.89 ms for
the three equivalent solver queries via the Python API. Five batches
used 100 tables or ten solver runs each. Importing Z3 took about 120 ms
in the measured run. These local times exclude downloads and specification
work. The checks answer different questions. The numbers are examples,
not thresholds.

## Agent decisions and cost

The first two independent skill trials produced these decisions.

| Input | Observed choice |
| --- | --- |
| Tooltip with current screenshot and passing build | Reuse both |
| Two workers start one job after separate observations | Executed a model and found a four-step violation |
| Twelve shipping bands and an approved table | Enumerate the real implementation |
| Current sample, previous proof, all finite lists required | Rerun the existing proof on the candidate |
| Passing policy model and HTTP rejection status | Add a storage comparison through the endpoint test |
| Required proof times out | Leave the universal claim open |

Only the worker model ran in these initial trials. The other decisions
were planning exercises. A repeat using a separate fixture checked that
exhausted budgets and an unreachable witness could not produce a pass.
A cost trial selected two four-second checks over a twelve-second alternative
and kept eventual completion open. The guide now distinguishes progress
from safety and tells agents to continue with other claims if one is blocked.

Compare plans across all open claims. For example, with equal overhead
and sequential execution, one five-second check covering two claims beats
two three-second checks. If it takes ten seconds, choose the pair. Count a
required check once and use any adequate evidence it supplies for free.
These times illustrate a choice. They are not measured costs.

The entry file measured 579 tokens and the separate guide 895 tokens with
tiktoken 0.12.0, o200k_base, LF text. Reading just the entry file skips the
guide on conventional tasks. These are raw text counts. Actual billing,
context caching and savings on production tasks remain unmeasured.

## Evaluate cost on actual changes

For comparable work, use existing run logs and usage records. Compare the
extra input and output tokens, elapsed time, added dependencies and recurring
edits with the previous sufficient method. Include rework and missed defects.
If ordinary checks catch the same failures and meet the same claim for less,
keep them. Retain a model when it closes a repeatable gap at acceptable cost.
Avoid counting a weaker check as a saving or running two full plans by default.
