------------------------------ MODULE Seat ------------------------------
EXTENDS FiniteSets, Naturals
CONSTANT Atomic
VARIABLES checked, held
vars == <<checked, held>>
Requests == {"A", "B"}
Init == checked = {} /\ held = {}

Read == /\ ~Atomic /\ held = {}
        /\ \E r \in Requests \ checked : checked' = checked \cup {r}
        /\ UNCHANGED held

Book == /\ \E r \in Requests \ held :
              /\ IF Atomic THEN held = {} ELSE r \in checked
              /\ held' = held \cup {r}
        /\ UNCHANGED checked

Done == held # {} /\ checked \subseteq held /\ UNCHANGED vars
Next == Read \/ Book \/ Done
Spec == Init /\ [][Next]_vars
AtMostOne == Cardinality(held) <= 1
=============================================================================
