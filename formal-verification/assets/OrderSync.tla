---------------------------- MODULE OrderSync ----------------------------
EXTENDS Naturals

\* One logical order. The first reply can be lost. Later replies arrive.
CONSTANTS Dedupe, AckExisting
VARIABLES phase, copies
vars == <<phase, copies>>
Init == phase = "new" /\ copies = 0

Accept == /\ phase = "new"
          /\ copies' = 1
          /\ phase' = "done"

LoseReply == /\ phase = "new"
             /\ copies' = 1
             /\ phase' = "retry"

Retry == /\ phase = "retry"
         /\ copies' = IF Dedupe THEN copies ELSE copies + 1
         /\ phase' = IF Dedupe /\ ~AckExisting THEN "wait" ELSE "done"

Wake == /\ phase = "wait"
        /\ phase' = "retry"
        /\ UNCHANGED copies

\* Acknowledged orders may stay done. No other phase is terminal.
Done == phase = "done" /\ UNCHANGED vars
Next == Accept \/ LoseReply \/ Retry \/ Wake \/ Done

\* An enabled worker eventually takes a step. No guaranteed outcome is assumed.
Spec == Init /\ [][Next]_vars /\ WF_vars(Next)
Safe == copies <= 1 /\ (phase = "done" => copies = 1)
EventuallyDone == <>(phase = "done")
=============================================================================
