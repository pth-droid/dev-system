"""Breadth-first safety check for small, trusted, explicit transition systems."""
from collections import deque
from typing import NamedTuple


class Result(NamedTuple):
    status: str
    states: int
    edges: int
    path: tuple = ()

    def __bool__(self):
        raise TypeError("Check result.status explicitly. Only 'complete' confirms model safety.")


def holds(predicate, state):
    value = predicate(state)
    if type(value) is not bool:
        raise TypeError("Model predicates must return bool")
    return value


def check(starts, successors, invariant, *, witness=None,
          max_states=10000, max_edges=100000):
    """Explore distinct states. Only 'complete' establishes model safety.

    Supply a finite list of initial states, immutable hashable states with
    exact equality, and pure terminating functions. Equal states must have
    equivalent predicates and successors. Include all relevant history.
    Limits bound graph size, not callback execution time.
    """
    if not isinstance(starts, (list, tuple)) or not starts:
        raise ValueError("Provide a nonempty list or tuple of initial states")
    if any(type(n) is not int or n < 1 for n in (max_states, max_edges)):
        raise ValueError("Limits must be positive integers")
    # A synthetic source visits every initial state before any real edge.
    root = object()
    queue = deque([root])
    parent = {}
    edges = 0
    seen_witness = witness is None
    while queue:
        source = queue.popleft()
        for state in starts if source is root else successors(source):
            if source is not root:
                if edges == max_edges:
                    return Result("limit", len(parent), edges)
                edges += 1
            if state not in parent:
                if len(parent) == max_states:
                    return Result("limit", len(parent), edges)
                parent[state] = source
                queue.append(state)
            # Inspect every representation, but expand each distinct state once.
            if not holds(invariant, state):
                path = [state]
                while source is not root:
                    path.append(source)
                    source = parent[source]
                return Result("violation", len(parent), edges, tuple(reversed(path)))
            if not seen_witness and holds(witness, state):
                seen_witness = True
    return Result("complete" if seen_witness else "unreached", len(parent), edges)
