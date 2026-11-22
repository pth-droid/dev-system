# Keep the lead session warm while it waits (owner-enabled)

Moved out of daily-workflow.md section 7a in version 4.9. Only the lead reads
this file, and only when keep-warm is enabled. Workers never read it. Section
numbers below refer to daily-workflow.md.

This is an owner instruction, not a host default. On a host whose prompt cache
expires (about one hour in Claude Code), a lead that resumes after the expiry
writes its whole context again at the full write price; one request before the
expiry costs a cache read, a small fraction of that. It applies only when
project-setup.md records keep-warm as enabled or the owner turns it on, and the
host has a wake-up tool. Otherwise skip this section.

When the lead ends a turn to wait, it arms ONE wake-up shortly before the cache
expires (50 minutes in Claude Code), and each wake-up arms the next one. This
fixed cadence keeps any two requests closer together than the cache lifetime,
so real turns in between need no re-arming. Never keep two wake-ups.

While a builder is in flight and the host can run a background command that
wakes the lead when it ends, watch by event instead of by a fixed tick. Most of
the cost of a check is the lead reading its whole context again, not the
signals it reads, so wake the model only when there is something to say.
- A watcher script (Codex jobs launched through the Claude Code plugin:
  `tools/watch-codex-job.sh`) polls the cheap signals every 5 minutes without
  the model. It ends, which wakes the lead, only on: a new commit in the
  builder's worktree, the job finished or failed, a usage-limit or sign-in
  error line in its log, or a heartbeat after 40 minutes without any of these.
  The heartbeat stays under the cache lifetime, so it replaces the 50-minute
  tick while the watcher runs. Never keep a watcher and a tick at once.
- The watcher keeps a cursor (a state file) and prints only what is new since
  the last wake-up: new progress lines, new commits, the change in the count
  of failed commands, the latest rate-limit line. Set the cursor to the current
  counts before the first run.
- Do not read the builder's session rollout or transcript, except to diagnose
  an error the watcher reported.
- A Claude sub-agent needs no watcher: it messages main itself (questions,
  section 6) and the host reports when it ends.

A wake-up is also the progress check. Do exactly this, then stop:
- Read the cheap signals of work in flight: the builder's newest commit, the
  last lines of its log or report file, the host's status of the agent. Never
  read its transcript.
- Send the checks and the next wake-up in one message, then answer in one line
  (time, what was checked, what changed). Every extra request and every word
  written here is read again on all later steps.
- Name the source of every claim in that line: "the builder's log says ...",
  "commit ...". Mark what main has not checked itself as unverified. A builder
  sends nothing on its own; never write "the builder reports" as if it were a
  checked fact.
- Act only when the work finished (start the review), stood still across two
  consecutive checks or asked a question (report it, stop watching), or a usage
  limit was hit (save state, section 10).

What ends keep-warm depends on what the lead waits for. Do not count wake-ups.

| Waiting for | Keep warm until |
| --- | --- |
| A builder or runner in flight | It finishes, stands still across two checks, or the watch ceiling passes (default 5 hours). Quiet hours do not end this. |
| The owner | Quiet hours begin (default 23:00-07:00 local), or the owner turns it off. |

It also ends when the change is released or the session is about to be replaced
by a new one.

The owner controls it in plain words, in any language, or with the host's short
command when one is installed:
- on: "keep warm", "keep the session warm", "bật giữ ấm";
- off: "stop keep-warm", "stop warming", "let it go cold", "tắt giữ ấm";
- until a time: "keep warm until 22:00", "giữ ấm tới 22:00";
- status: "is keep-warm on?", "giữ ấm đang bật không?".

An override lasts for the session. A bare "stop", "pause" or "nghỉ" is not a
keep-warm command; ask when unsure. Say in one line every time the state
changes and why ("keep-warm on until 23:00", "keep-warm off: builder finished").

Changing the model or the effort level in the middle of a lead session starts
the cache over (on the Claude API either one does), so do not change them for
no reason, and keep the wake-up prompt to one short line. Saving the cache is
never a reason to keep an unsuitable model or effort: when the work needs more
capability, quality comes first; switch now, or at a session boundary if the
change can wait without harming the result. Keep-warm also never outranks a
stop instruction from the owner.
