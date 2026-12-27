# Version 4.16 - 2026-12-27

- Added optional [TLA+ and TLC](formal-verification/references/tla.md)
  for protocol progress and deadlocks. Keep simpler sufficient checks.
  No change to routing, required gates or the default Python runtime.
- Added a lost-reply model, a local runner pinned to TLC 1.8.0, and
  [validation](validation/formal-verification.md) against the reservation
  example and the retry loop. Java and the JAR are external and optional.
- Independent checks prompted three safeguards. Check supplied settings
  in a generated module, reject common sampling operators and distinguish
  stuttering from a loop back to a prior state in the result.
- Regenerated MANIFEST.json for the skill, examples, tests and notes.

# Version 4.15 - 2026-12-27

- The finite checker requires a nonempty list of initial states. Wrap a
  single tuple in a list. It now reports a known violation at the state cap.
- Added optional trace comparison, a plain-language or Mermaid view of the
  reservation failure, and guidance on linking a model to the checked code.
- Extended [validation](validation/formal-verification.md) and regenerated
  MANIFEST.json. No additional runtime dependency or workflow change.

# Version 4.14 - 2026-12-27

Owner-requested change: a claude.ai account can load this repository as a
plugin and sync it from GitHub, so cloud sessions can use the Dev System.

- Added `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json`.
  They point at the existing skill folders; nothing is duplicated. The plugin
  has no `version`, so in Claude Code each commit counts as an update.
- Added `adapters/claude-plugin/` with the `dev`, `release` and
  `housekeeping` entries. They match the command adapters, with paths relative
  to the package. The `dev` and `housekeeping` entries do not set
  `disable-model-invocation`, because in a project chat Claude opens the entry
  itself; their descriptions limit use to an owner request.
- No change to routing, skills, workflow or the install on the owner's PC.
  `/warm` and the filled machine setup are not part of the plugin.

# Version 4.13 - 2026-12-26

- Added the optional [formal-verification skill](formal-verification/SKILL.md)
  to select the least costly sufficient evidence for a claim. It includes a
  small Python safety checker and worked examples. No new mandatory checks,
  routing, installation or release changes.
- Added [research and validation](validation/formal-verification.md) and
  regression tests with a SQLite replay and an optional solver example.
  Regenerated MANIFEST.json for 4.13.
- Fixed the README installation check to use `--check` without rewriting
  the manifest. Both overviews now refer to the recorded package version.

# Version 4.12 - 2026-12-22

Owner-requested change: Claude agents come before Codex.

- workflow/daily-workflow.md section 2: new "Provider order" rule. In a pool
  that has both, a Claude agent is used first and Codex second (builders,
  investigation, non-author review). Codex is used when no Claude model of that
  pool can take the task, or when the owner asks. Tiers are unchanged.
- MANIFEST.json regenerated, version 4.12.

# Version 4.11 - 2026-12-21

Owner-requested change: the housekeeping sweep also tidies old chats.

- release-housekeeping/references/housekeeping-sweep.md: new last part G. The
  sweep lists every non-archived host session of the repository with no
  activity for more than 7 days, each with a brief summary of the work done
  (several tasks separated by semicolons), and archives only the ones the owner
  confirms. Excluded: the session the sweep runs in, mid-turn, pinned, and
  sessions that own NOT_MERGED, KEPT or uncommitted work. Section 2 (find) and
  section 5 (clean) and section 6 (report) updated to match.
- README.vi.md: the housekeeping list gets the new step.
- adapters unchanged. MANIFEST.json regenerated, version 4.11.

# Version 4.10.1 - 2026-11-25

Owner-requested change, after /ship stopped at the PR: Claude Code 2.1.330 has
a built-in /ship (commit, push, PR, watch CI, never merge) that takes the name,
so the Dev System command no longer ran.

- adapters/claude/ship.md renamed to adapters/claude/release.md; the command
  is now /release. Its steps are unchanged; the description adds "release".
- adapters/README.md: names release.md and warns not to install a command whose
  name a host built-in already uses. README.vi.md: /ship -> /release.
- Installed copy on this machine: ~/.claude/commands/release.md added,
  ~/.claude/commands/ship.md removed.

# Version 4.10 - 2026-11-25

Owner-requested change, after a lead session in LH B2B found no filled
project-setup.md and chose the builder model and the test environment itself.
Cause: the machine-wide /dev adapter reads the Dev System `workflow/` folder, so
the only project-setup.md the lead found was the blank template, and no rule
said what to do when the filled copy is missing.

- New workflow/machine-setup.md: the machine facts moved out of
  project-setup.md (host capabilities, model pools, source qualification,
  keep-warm). Filled once per machine at `local/machine-setup.md` in the Dev
  System folder; `local/` is git-ignored. Lead only.
- workflow/project-setup.md: now only one repository's facts. The filled copy
  is `docs/agent-workflow/project-setup.md` in the repository, for the
  repository-local and the machine-wide install alike.
- dev-router.md 1 "Setup files": if either filled copy is missing, the lead says
  so and fills it from evidence (daily-workflow.md 3) before the first builder
  dispatch or test run. project-setup.md is a separate first commit in the
  change's worktree. The lead does not choose a model, source or test
  environment that the filled files do not record.
- Pointers updated: daily-workflow.md 2, 3, 4, 7a and file list; dev-router.md
  3c; keep-warm.md; long-context-pricing.md; prompts.md; adapters/README.md;
  adapters/codex/source-qualification.md; README.md; INSTALL-HANDOFF.md 6, 7.

# Version 4.9 - 2026-11-22

Owner-requested changes, after the owner saw builders lose the spec more often
since 4.8.1 (diagnosis in the lead session: the spec was buried under lead-only
rules in the worker's context):

- daily-workflow.md 6: reverses the 4.8.1 rule that a Claude sub-agent brief
  requires /dev. No worker reads dev-router.md or daily-workflow.md; it reads
  dev-guardrails SKILL.md and the references its task needs.
- daily-workflow.md 6: the brief copies the full text of every AC of the task,
  not only the AC IDs. The worker restates the ACs first and returns one line per
  AC (met / not met / not checked, with evidence); a missing AC is a finding.
- daily-workflow.md 7a moved to workflow/keep-warm.md, and the GPT long-context
  prices in section 2 moved to workflow/long-context-pricing.md. daily-workflow.md
  keeps a short pointer for each, so only the lead reads them, and only when
  needed. References updated in adapters/claude/warm.md, README.md,
  project-setup.md and tools/watch-codex-job.sh.

Also in this version (first recorded as Unreleased on 2026-11-20):

Owner-requested addition:

- daily-workflow.md 2 (now long-context-pricing.md): "Long-context surcharge for GPT models". Above 272K input
  tokens the whole request costs 2x on input and cache and 1.5x on output
  (Sol 6.2 and Terra 6.1 figures, checked on OpenAI's pages on 2026-11-20). It
  also records what OpenAI does not state and which providers were not checked.
- daily-workflow.md 2: Sol 6.2 Medium removed from the Tier 3 labels.

# Version 4.8.1 - 2026-11-19

Owner-requested addition:

- daily-workflow.md 6: a Claude sub-agent brief always requires the /dev
  workflow. A worker on a lower model tier than main messages main before going
  on whenever a decision or uncertainty is not settled by the spec: context,
  question, options and its recommendation, under 400 words.
- daily-workflow.md 7a: Claude sub-agents need no watcher (they message main and
  the host reports when they end).

# Version 4.8 - 2026-11-19

Owner-requested changes, discussed with the owner before writing (lead session on
LH-ERP J206, after a Codex run whose progress checks cost mostly context re-reads):

- daily-workflow.md 7a: while a builder is in flight, watch by event. A watcher
  script polls the cheap signals every 5 minutes without the model and wakes the
  lead only on a new commit, job finished/failed, a limit or sign-in error, or a
  40-minute heartbeat (replaces the 50-minute tick while it runs). It prints only
  what is new since the last wake-up. Each progress line names its source
  ("the builder's log says ...", "commit ...") and marks unverified claims.
- tools/watch-codex-job.sh: the watcher for Codex jobs launched through the
  Claude Code plugin.
- adapters/claude/warm.md: use the watcher instead of ticks while a Codex builder runs.
- dev-guardrails references/verification.md: "Independent checks". Rerunning the
  builder's tests is a provenance check only. Changes that produce or move figures
  need (a) a reconciliation of key totals by a separate computation and (b) a read
  of the assertions against the ACs; key rules need (c) a mutation spot check.
- daily-workflow.md 8: points to those checks, and main reads the builder's whole
  progress log once and compares it with the final report.

# Version 4.7.1 - 2026-11-18

Owner-requested label update:

- daily-workflow.md 2: Sol 6.1 labels in Tier 2 and Tier 3 now read Sol 6.2
  (gpt-6.2-sol is listed by the active Codex account). Labels only; the
  actual model ID is still resolved per run under project-setup.md.

# Version 4.7 - 2026-11-16

Owner-requested addition, designed with the owner before writing:

- workflow/project-setup.md: "Source qualification". When a pool can be served
  by several sources (accounts, keys, providers), each is checked from evidence
  the runtime reports on that machine: QUALIFIED only if it lists the exact
  model ID bound to the pool at the requested effort; otherwise SKIP (no model
  or no credit) or UNKNOWN, which does not qualify. The brief names model and
  effort explicitly so a weaker host default cannot be used. If no source
  qualifies, stop and report; no lowering of the tier. Switching the signed-in
  source needs the owner's one-time permission recorded on that machine. New
  host-capability line: how this machine switches the model source, or none.
- adapters/codex/source-qualification.md: where Codex reports the model list,
  default model and credit state, and what never to print. Machine-neutral: no
  account-switching tool is named in the shared files.

# Version 4.6 - 2026-11-15

Owner-requested addition, designed with the owner before writing:

- release-housekeeping/references/housekeeping-sweep.md: the cleanup part of a
  release with no release, started by the owner (/housekeeping) for the open
  folder's repository only. Read-only plan first, grouped into parts; the owner
  approves part by part. Cleanable only when every commit is in origin/main
  (ancestry, or a merged PR whose head is the branch tip) and it is not the
  main worktree. Other obstacles (uncommitted files, ignored data, an open PR)
  are resolved with the owner one step at a time. The host session that owns a
  cleaned worktree or local branch is archived with it, without a separate
  question (not the running session, not one mid-turn). Branches on origin stay
  their own part B, never deleted as a side effect. No memory of earlier answers
  between sweeps.
- release-housekeeping SKILL.md: mode and reference row. dev-router.md points
  to it. Optional adapters: /housekeeping (Claude Code), $housekeeping (Codex).
- Clicking through screens happens only for a change with a user interface,
  and only before release in the owner check (verification.md). After deploy
  only the deployment check runs (deploy-and-migrate.md); no click-through on
  production.

# Version 4.5 - 2026-11-15

Owner-requested edits from a review of 4.4, made by hand:

- Who may run on a default (dev-guardrails SKILL.md card 4, daily-workflow.md
  14): only a low-risk detail inside approved scope or a fallback approved in
  advance. Money, access, data integrity, product policy, outside effects and
  material scope stay "recommended, waiting for approval" even when the code is
  reversible; only independent work continues.
- Owner feedback (verification.md): a missing approved criterion is NEEDS_WORK,
  never deferred because the candidate is "no worse than today". Table of four
  feedback kinds.
- Baseline not green (planning-handoff.md, tdd.md): three cases instead of an
  automatic stop; a test already failing on the assigned bug is the RED.
- QUICK_FIX hand-off (dev-router.md 3c): same standard as 3a/3b, the minimum
  the new session must be told, statuses READY_FOR_REVIEW / BLOCKED /
  NEEDS_OWNER_CHECK, and the lead reads the diff and evidence instead of
  "re-runs nothing"; tiny edits may stay with the lead.
- Kept worktree (cleanup.md): switch it to the next branch before deleting
  the old one, or keep the old branch on purpose.
- Keep-warm (daily-workflow.md 7a): saving the cache never keeps an unsuitable
  model or effort, and never outranks a stop.
- tools/regen_manifest.py: `--check` verifies without writing; regeneration
  refuses to write on a missing file or broken link. INSTALL-HANDOFF.md step 1
  says a failed check stops the install.

Six scenarios were run; see VALIDATION.md.

# Version 4.4 - 2026-11-15

Owner-requested edits, made by hand, after measuring where the pilot's tokens
went (POOR-MAN-MODE-ANALYSIS-2026-11-15.vi.md, not part of the package):

- dev-router.md 3c: a QUICK_FIX that meets five conditions runs in a fresh
  low-cost session that reports back to the orchestrating session, with the
  result in the first 400 characters of its report. 3a and 3b are unchanged.
- daily-workflow.md 2: Terra 6.1 xHigh added to the Tier 3 labels; pick the
  model for a role by the context it will reach, because some models cost more
  past a context threshold.
- project-setup.md: lines for the hand-off model and the context thresholds.

Internal links were checked and MANIFEST.json regenerated. Section 3c has not
been run. The measurement scripts are in tools/usage/, outside the manifest.

# Version 4.3 - 2026-11-15

Owner-requested addition, made by hand:

- daily-workflow.md 7a: owner-enabled keep-warm for the lead session. One
  wake-up shortly before the prompt cache expires, which is also the progress
  check of work in flight; it ends by what the lead waits for (work finished or
  a watch ceiling; quiet hours or the owner's word), not by a count. The owner
  turns it on and off in plain words in any language. Section 7 now names this
  as the one scheduled activity the runbook creates.
- daily-workflow.md 12: what to do when the session is left to go cold.
- project-setup.md: four lines for the cache lifetime, the wake-up tool,
  quiet hours and the watch ceiling.

Correction to 4.2, same day:

- dev-guardrails/SKILL.md core card item 8 said "Main re-runs the evidence
  itself", which contradicted "Reuse authentic evidence" in verification.md and
  daily-workflow.md 8. It now says main inspects the evidence (assertions, raw
  output, end state) and re-runs only when the candidate or environment
  changed, no raw output exists, or nobody ran the check.
- verification.md: the repository's mandatory pre-deploy checks need a recorded
  run on the candidate before READY_FOR_PR; the builder or a low-cost runner
  may run them, main reads the output.

The Claude Code command that implements keep-warm (`/warm`) lives in the user's
commands folder, not in this package. Internal links were checked and
MANIFEST.json regenerated; structural checks, installer and ZIP archives were
not rerun or rebuilt. The cost reasoning behind the rule is an estimate from
list prices; how a subscription plan counts cached tokens was not measured.

# Version 4.2 - 2026-11-15

Edits from the pilot on LH-ERP (four real changes and one quick fix, see
PILOT-REVIEW-2026-11-14.vi.md, which is not part of the package). All are short
paragraphs in existing files; none adds a mechanical gate.

- dev-guardrails/SKILL.md: a 13-line core card at the top; numbers in reports
  are copied from command output.
- discovery.md: a sentence about current behavior carries its source.
- planning-handoff.md: trace a relaxed gate one step downstream; each task says
  where its evidence runs; what the builder does when the assignment is wrong,
  and a non-green baseline is a stop.
- verification.md: look at the end state and re-assert fixed values after every
  step; repository-mandated pre-deploy checks run by main before READY_FOR_PR
  with the exact command recorded; contents of the owner-check invitation; main
  walks the click path first; owner feedback is routed like a new request.
- daily-workflow.md: shared log files written once by main; environments ready
  before the first task; main micro-fix of about five lines; owner report opens
  with pending decisions and their defaults.
- dev-router.md: builder pool matched to the lane; routing of mid-flight
  requests and of pre-existing defects found while building.
- deploy-and-migrate.md: verify the deployed state independently of the script.
- pr-and-merge.md: confirm an outward step before the step that depends on it.
- project-setup.md, worktree.md: link the repository's own runbook and follow
  its worktree convention instead of filling templates.
- cleanup.md: keep the test environment when a follow-up on the same area has
  been requested.

Made by hand. Internal links were checked and MANIFEST.json regenerated; the
structural checks, extraction tests, installer and ZIP archives were not rerun
or rebuilt. No scenario was added to validation/agent-scenarios.json.

# Version 4.1 - 2026-11-14

Owner-requested edits to 4.0, made by hand in this folder:

- QUICK_FIX gains a no-logic edit path (dev-router.md 3a) for wording, docs and
  spacing: a short branch instead of a worktree, the commit message as the only
  record, one fitting check, and no need to load other workflow files.
- Local commits on the change branch are part of building. The candidate is a
  commit SHA; the dirty-tree hash fingerprint is removed. Push, PR, merge and
  deploy still need separate authority.
- Changes that do not affect each other may run in parallel without separate
  approval, each in its own worktree (daily-workflow.md section 1).
- Owner check: a change the owner can see or use needs the owner's recorded OK,
  after seeing the candidate running, before READY_FOR_PR (verification.md).
- Adds the owner status report (daily-workflow.md section 14).
- Adds four authored scenarios (20 in total). None has been run with a model.

The single-file installer and ZIP archives built for 4.0 were not rebuilt.
The 4.0 folder is kept as dev-system-v4.0-original.zip, outside the manifest.

# Version 4.0 - 2026-11-14

Updates the complete v3 distribution with two related owner requests:

- Adds the external /dev scope router: QUICK_FIX / STANDARD / LARGE, with risk and
  uncertainty independent of size and model tier. Adds promotion rules, micro
  contracts, session/milestone boundaries and checkpoint resume semantics.
- Adds thin host adapters: Claude Code /dev command; Codex $dev skill entry.
  All actual lane/delegation policy remains in workflow, not dev-guardrails.
- Avoids duplicate approval for explicit, clear authorized fixes. Keeps worktrees,
  meaningful TDD/evidence, required checks and risk review in every lane.
- Separates logical test data cleanup, container lifecycle and storage retention.
  Keeps reusable environments, volumes, schema/history/seed data and startup
  recipes. Preserves active shared services and blocks unsafe broad resets.
- Records exact retention identities and readiness; allows COMPLETE when expected
  retained assets remain. Genuine unmet required cleanup is still pending.
- Rebuilds both method skills, thin Codex adapter, complete archive and one-file
  portable installer. No user repo, real deployment, database or Docker is touched.

Earlier v3 introduced dedicated worktrees, release-housekeeping, safe main parity,
scoped cleanup and the self-contained installer. Those safeguards remain unless
explicitly tightened above. The retrospective reverify-project skill is unchanged.
