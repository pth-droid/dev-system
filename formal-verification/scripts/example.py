"""Two requests for the last seat. Run with python -B example.py."""
from finite import check


def moves(state, atomic):
    if not isinstance(state, tuple) or len(state) != 2 or any(
            phase not in ("idle", "checked", "held") for phase in state):
        raise ValueError("Expected a pair of valid request phases")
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


def explain(path, *, mermaid=False):
    """Show just the failing schedule, with fixed labels and no raw payloads."""
    lines = ['flowchart TD', '    s0["One seat available"]'] if mermaid else []
    actions = {"checked": "sees one free seat", "held": "books the seat"}
    for i, (before, after) in enumerate(zip(path, path[1:])):
        actor, = [j for j in range(2) if before[j] != after[j]]
        step = "AB"[actor] + " " + actions[after[actor]]
        if after.count("held") > 1:
            step += ". Two bookings for one seat"
        lines.append(f'    s{i} --> s{i+1}["{step}"]' if mermaid else step)
    return "\n".join(lines)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("raw", "plain", "mermaid"), default="raw")
    output = parser.parse_args().format
    split, atomic = explore(False), explore(True)
    if split.status != "violation" or atomic.status != "complete":
        raise SystemExit(f"Unexpected results: {split.status}, {atomic.status}")
    if output == "raw":
        print("atomic = False", split)
        print("atomic = True", atomic)
    else:
        print(explain(split.path, mermaid=output == "mermaid"))
