"""Breadth-first safety check for small, trusted, explicit transition systems."""
from collections import deque
from typing import NamedTuple


class Result(NamedTuple):
    status: str
    states: int
    edges: int
    path: tuple = ()


def holds(predicate, state):
    value = predicate(state)
    if type(value) is not bool:
        raise TypeError("Model predicates must return bool")
    return value


def check(starts, successors, invariant, *, witness=None,
          max_states=10000, max_edges=100000):
    """Explore distinct states. Only 'complete' establishes model safety.

    Supply a finite list of initial states, immutable hashable states with
    exact equality, and pure terminating functions. Include all relevant
    history in state. Limits bound graph size, not callback execution time.
    """
    if not isinstance(starts, (list, tuple)) or not starts:
        raise ValueError("Provide a nonempty list or tuple of initial states")
    if any(type(n) is not int or n < 1 for n in (max_states, max_edges)):
        raise ValueError("Limits must be positive integers")
    if len(starts) > max_states:
        return Result("limit", 0, 0)
    root = object()
    parent = dict.fromkeys(starts, root)
    queue = deque(parent)
    edges = 0
    seen_witness = witness is None
    while queue:
        state = queue.popleft()
        if not holds(invariant, state):
            path = []
            while state is not root:
                path.append(state)
                state = parent[state]
            return Result("violation", len(parent), edges, tuple(reversed(path)))
        if not seen_witness and holds(witness, state):
            seen_witness = True
        for nxt in successors(state):
            if edges == max_edges:
                return Result("limit", len(parent), edges)
            edges += 1
            if nxt in parent:
                continue
            if len(parent) == max_states:
                return Result("limit", len(parent), edges)
            parent[nxt] = state
            queue.append(nxt)
    return Result("complete" if seen_witness else "unreached", len(parent), edges)
