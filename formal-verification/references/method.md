# Check a formal claim

State the rule independently of the implementation. Give a valid example and
a forbidden example. Record what can happen initially, what changes, what
must always hold and what the abstraction leaves out. Show the interesting
case is reachable. A rule about successful writes can pass trivially if
writes are impossible. Reuse valid sensitivity checks. For a new or doubtful
model, try a known bad variant in isolation and confirm detection. Keep any
required code mutation check separate unless the same run covers both.

## Small safety model

Use the project's maintained checker first if it fits. Otherwise the optional
[Python checker](../scripts/finite.py) needs only the standard library.
Run the [example](../scripts/example.py) from the skill directory with
`python -B scripts/example.py`. Exit zero means both expected outcomes were
observed, including the deliberately broken case.

Two requests compete for one seat. Both can check before either writes.
The split model admits two holders. An indivisible reservation prevents
that trace. Rejected attempts leave the state unchanged and are omitted.
There are no cancellations, retries or crashes. This says nothing about
eventual service. On real code, force both requests to contend, inspect
both responses and count durable reservations in a safe test database.
Verify the storage operation really is atomic under the deployed isolation
level. A sequential test cannot settle this question.

For a new model, adapt the example in a trusted scratch area. Import
`check` from the skill's scripts directory. Do not edit installed files.

- Supply all initial states in a list. Use immutable tuples with fixed field
  types. States equal in Python must agree on the rule, witness and all
  future behavior. Encode meaningful distinctions such as signed zero with
  explicit tags. Include relevant history, pending work, failures and retries.
  Split steps wherever another actor can intervene. State bounds and
  justify any omitted events.
- Generate every possible next state with a pure, terminating function.
  Supply a Boolean invariant and a witness predicate for the risky situation.
  Check each necessary witness separately if one observation cannot cover all.
- Estimate the product of field sizes and branching before running. Set
  `max_states` and `max_edges` within available memory and time. Defaults
  of 10,000 states and 100,000 edges are protective limits, not confidence
  thresholds. Use an external timeout for slow callbacks. Execute reviewed
  local code only.
- Read `result.status`. Using a result as a Boolean raises an error.
  Only `complete` means the queue emptied, every reachable state satisfied
  the invariant and any supplied witness was reached. The checker expands
  each distinct state once. It checks safety. For eventual progress, use a
  liveness check under explicit scheduling assumptions. A terminal state
  alone says nothing about whether a deadlock was intended.
  `violation` gives a shortest state path. Check whether it is feasible
  in code before reporting a product defect. `unreached`, `limit`, errors
  and timeouts give no positive assurance. In automated tests fail on
  any unexpected result, including missing output.

## Solver or deductive proof

Use this route for an exact, stable claim where it saves effort or the
required guarantee rules out sampling. Match types, overflow, rounding,
nulls, side effects and concurrency. For a solver, first find a valid input
under the assumptions, including one that triggers the rule. Then ask
whether the assumptions and the negated rule can both hold.

- Satisfiable means inspect a counterexample. Unsatisfiable excludes such
  an input under the encoding. An inconsistent premise invalidates the check.
- For program proofs, inspect preconditions, postconditions, loop invariants,
  termination obligations, unchecked assumptions and excluded paths.
  Record tool version, parameters and exact verified units.
- Unknown, skipped obligations and resource exhaustion remain open. Keep
  narrower valid evidence separate. If a proof is required, retain that
  gap even when tests pass.
- Trace the real caller. Check that it uses the verified code, supplies the
  required inputs and preserves the result. For a separate model or hand
  translation, compare each relevant step with the implementation. Revisit
  the comparison when semantics change.
