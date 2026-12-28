# Check a protocol with TLA+ and TLC

## When the extra work pays for itself

Use the [selection rule](../SKILL.md) per claim. Reuse an adequate project
model and its checked configuration first. A retry alone is a weak reason
to introduce a model.

| Open question | Smallest useful check |
| --- | --- |
| Did one lost response cause two writes? | Replay that order on the real handler. Read the committed rows by key. |
| Can two workers both reserve the last item? | Force the race. For all orders of a small safety model, try [finite.py](../scripts/finite.py). |
| After recovery, can a job retry forever or two services wait on each other? | Model dispatch, loss, recovery and acknowledgement. Check progress and deadlocks with TLC if the bounded protocol fits. |
| Does a job finish within 30 seconds? | Measure the service under the stated load and clock. Eventual progress gives no deadline. |

At design time, model a risky decision if finding a flaw early justifies
the setup. During implementation, turn a counterexample into a regression.
On review, rerun when a relevant rule, assumption, step or bound changes.
Keep ordinary UI, value and storage checks on their existing paths.

## Optional local run

Only run trusted models. Use a disposable copy of the skill or absolute
paths. Supply a verified Java runtime (tested with Java 21) via `--java`,
`JAVA_HOME` or PATH. Point `TLA2TOOLS_JAR` or `--jar` at `tla2tools.jar`
from [release 1.8.0](https://github.com/tlaplus/tlaplus/releases/tag/v1.8.0).
The [runner](../scripts/tlc.py) checks SHA-256
`660e7b331afbf57249801377f8352d12d953c838bf94e1dedd6b4c42bc6766c8`.
It uses standard Python and downloads nothing. If unavailable, keep the
progress claim open and run cheaper applicable checks.

From the copied skill, use a new evidence directory for each run.

`python -B scripts/tlc.py assets/OrderSync.tla --set Dedupe=TRUE --set AckExisting=TRUE --invariant Safe --property EventuallyDone --reach LoseReply --reach Retry --out good`

[OrderSync](../assets/OrderSync.tla) covers one order, a possible lost
first reply, working later delivery and a worker that gets to run.
Check these controls when adapting the example. Change `--out` each time.

- Both constants false. A retry makes a second copy. Expect an invariant failure.
- Only `Dedupe` true. One copy remains. The worker cycles through retry and
  wake forever. Expect a temporal failure. Checking safety alone misses it.
- Both true. The duplicate is acknowledged. Expect three distinct states.
  Remove worker fairness in a scratch copy to see a worker never scheduled.

## Model and evidence checklist

1. Name the rule independently. Bound the actors, keys, retries and failures.
   Model a loop for repeated retries. A retry cap can hide an infinite loop.
   Map each action to real code. Split at transaction and interruption points.
   Assign every next-state variable or use `UNCHANGED`. Enumerate possible
   values with `\in`. A single choice or random sample can hide a bug.
   The runner rejects common sampling and early-stop names even in comments.
2. Use one standalone `Module.tla` with `Spec`, standard modules and simple
   names. Set Boolean or natural constants with `--set Name=value`.
   The generated `*_Settings.tla` checks those names and values. Confirm
   the settings actually affect the rule. TLC can also override definitions.
   Declare valid terminal states explicitly like `Done`. A self-loop on
   every state can hide deadlocks. Keep the default deadlock check.
3. Use `--invariant` for state rules and at most one `--property` for a
   temporal obligation. Add `--reach` for each necessary named action.
   Counts show separate executions. Check a trace for a required sequence.
   The runner creates the config. For custom setups inspect filters,
   constraints and symmetry before crediting coverage.
4. Justify fairness from the scheduler. Weak fairness requires progress
   while continuously enabled. Fairness of a group can still starve a
   member. Never assume the desired outcome. Try a known fault without
   changing the assumptions. Review [liveness](https://lamport.azurewebsites.net/tla/tutorial/session9.html).
5. Default [TLC](https://docs.tlapl.us/using:tlc:start) budget is one worker,
   256 MiB Java heap and 30 seconds (`--timeout`). This does not bound total
   RAM or disk. Start small. Preserve the suspected behavior when shrinking.
6. Read `result.json`, the saved model, `Run.cfg` and `tlc.log`. Only
   `complete` (exit 0) supports the checks in this finite model under its
   assumptions. Inspect `trace.json` on `violation` (1), including the loop
   or stuttering step. Use `loop` in the result and confirm in the log.
   A stuttering trace can repeat the preceding action name in JSON.
   Treat `unreached`, `limit`, setup or tool errors (2)
   and missing evidence as inconclusive. Never infer success from JVM exit alone.
7. Link the evidence, exact revisions and assumptions in the current record.
   [Replay](method.md) critical steps, including durable effects. Record any
   gap between model and code. A finite replay cannot exclude infinite retries.
