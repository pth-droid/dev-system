"""Two requests for the last seat. Run with python -B example.py."""
from finite import check


def moves(state, atomic):
    # Each request starts idle, may observe availability, then reserves.
    for i, phase in enumerate(state):
        if phase == "idle" and "held" not in state:
            new = "held" if atomic else "checked"
        elif phase == "checked":
            new = "held"
        else:
            continue
        yield state[:i] + (new,) + state[i+1:]


def explore(atomic):
    return check([("idle", "idle")], lambda s: moves(s, atomic),
                 lambda s: s.count("held") <= 1, witness=lambda s: "held" in s)


if __name__ == "__main__":
    for atomic, expected in [(False, "violation"), (True, "complete")]:
        result = explore(atomic)
        print("atomic =", atomic, result)
        if result.status != expected:
            raise SystemExit(1)
