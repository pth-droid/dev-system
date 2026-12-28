# Check a formal claim

Define the rule independently of the code. Give an allowed and a forbidden
example. Name the initial conditions, possible actions and omissions.

- Inspect the active configuration. Confirm the intended rule ran and the
  interesting case is reachable. A rule about writes can pass if none occur.
  For a new or doubtful model, try a known fault in isolation. Reuse valid
  sensitivity checks. Keep required code mutations unless already covered.
- For a reused model, compare the rule, bounds, assumptions and relevant
  code with the last checked revision. If a domain cutoff could hide the
  suspected fault, try one more actor or retry within budget. Increasing
  a search limit cannot enlarge an underspecified model.
- In the existing evidence row, link the rule and bounds, model and source
  paths at the compared commits, command, result and replay or gap. Recheck
  affected mappings after changes. A prior match covers only its inputs.

## Small safety model

Prefer a suitable maintained checker. The optional [Python checker](../scripts/finite.py)
uses only the standard library. Run `python -B scripts/example.py` from the
skill folder. Success requires both a double booking in the split model and
a complete check of the atomic alternative. Use `--format plain` or
`--format mermaid` to explain the failing order. Two requests compete for
one seat. The example omits cancellations, retries, crashes and failed
attempts that leave state unchanged.

Adapt [the example](../scripts/example.py) in a trusted scratch area.

- Pass `[("idle", "idle")]` for one two-field state. The outer list must
  be nonempty. Use immutable, hashable states with fixed field types.
  Validate shape and values. Equal states must agree on predicates and
  future behavior. Tag distinctions like signed zero. Include relevant
  history and pending work.
- Generate every next state with pure terminating functions. Split steps
  where another actor can intervene. Supply a Boolean invariant and a
  witness for the risky situation. Check distinct necessary witnesses.
- Estimate the state space first. Defaults cap stored states at 10,000 and
  examined transitions at 100,000 including repeats. An unsafe arrival can
  be reported before storing it. Use an external timeout for slow callbacks.
- Inspect `result.status` explicitly. Only `complete` means the queue emptied,
  the invariant held and any supplied witness was reached. A `violation`
  gives a shortest path. Treat `unreached`, `limit`, errors, missing output
  and timeouts as inconclusive. Fail tests on unexpected results.
- For stuck states, distinguish intended termination from a missing action.
  Eventual progress needs a liveness check with explicit scheduling assumptions.
  For progress, protocol deadlocks or an existing spec, consider [TLC](tla.md).
  A known retry order often needs only a regression on real code.

## Compare with the implementation

Replay critical orders in a safe fixture. Inspect responses and durable
effects under the applicable isolation level. For the reverse direction,
map actual observations to model states at the same step boundaries. Keep
only necessary fields. Never copy predicted values into observations.
For retries, compare durable effects for the same key. Two identical
responses can hide a duplicate write.

Use `check_trace([0], {0: [1], 1: [1]}.get, observed)` for the example's
one-seat count policy. Include the initial count and each post-write count.
An unchanged count needs an explicit allowed transition. Check types
including tuple fields. A Boolean success flag cannot serve as a count.

- `[0, 1, 2]` returns `mismatch` at index 2. Inspect the code, mapping and
  rule before declaring a defect. Index 0 denotes an invalid start.
- `[0, 1, 1]` returns `matched` for this run alone. Check the invariant
  separately. A permissive model can accept a faulty run.
- `limit` identifies the first undecided index. The edge budget is shared
  across steps. An incomplete log cannot establish a full scenario.

## Solver or deductive proof

Match types, overflow, rounding, nulls, side effects and concurrency.
Find an input satisfying the premises that triggers the rule. Then check
the premises with the negated rule. Inspect any satisfying counterexample.
An unsatisfiable query excludes violations only under the encoding.

Check contracts, loop invariants, termination, unchecked assumptions and
excluded paths. Record verified units, version and options. Unknown or
skipped obligations stay open. Trace callers and compare translated steps
with the code. Passing tests cannot satisfy a required proof.
