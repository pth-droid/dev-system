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


def _validate(starts, *limits):
    if not isinstance(starts, list) or not starts:
        raise ValueError("Pass a nonempty list of initial states, e.g. [start]")
    if any(type(n) is not int or n < 1 for n in limits):
        raise ValueError("Limits must be positive integers")


def check(starts, successors, invariant, *, witness=None,
          max_states=10000, max_edges=100000):
    """Explore distinct states. Only 'complete' establishes model safety.

    Supply a finite list of initial states, immutable hashable states with
    exact equality, and pure terminating functions. Equal states must have
    equivalent predicates and successors. Include all relevant history.
    States count stored keys. Check an arrival that exceeds storage before
    returning limit. Edges cap transitions examined, including repetitions.
    Neither limit bounds callback execution time.
    """
    _validate(starts, max_states, max_edges)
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
            fresh = state not in parent
            full = fresh and len(parent) == max_states
            if fresh and not full:
                parent[state] = source
                queue.append(state)
            # Inspect every representation, but expand each distinct state once.
            if not holds(invariant, state):
                path = [state]
                while source is not root:
                    path.append(source)
                    source = parent[source]
                return Result("violation", len(parent), edges, tuple(reversed(path)))
            if full:
                return Result("limit", len(parent), edges)
            if not seen_witness and holds(witness, state):
                seen_witness = True
    return Result("complete" if seen_witness else "unreached", len(parent), edges)


class TraceResult(NamedTuple):
    status: str
    index: int

    def __bool__(self):
        raise TypeError("Read result.status. A matched trace covers only the observed steps.")


def _same(expected, observed):
    # A success flag (True) is not a count (1), including within tuple fields.
    if type(expected) is not type(observed):
        return False
    if isinstance(expected, tuple):
        return len(expected) == len(observed) and all(
            _same(a, b) for a, b in zip(expected, observed))
    return expected == observed


def check_trace(starts, successors, observed, *, max_edges=100000):
    """Compare observed steps with the model. Check types including tuple fields.

    Index zero is the initial observation. Return the first mismatch, the
    first undecided index if the search is limited, or the last matched index.
    """
    _validate(starts, max_edges)
    if not isinstance(observed, list) or len(observed) < 2:
        raise ValueError("Supply a list with the starting state and at least one step")
    if not any(_same(start, observed[0]) for start in starts):
        return TraceResult("mismatch", 0)
    for index in range(1, len(observed)):
        for candidate in successors(observed[index - 1]):
            if max_edges == 0:
                return TraceResult("limit", index)
            max_edges -= 1
            if _same(candidate, observed[index]):
                break
        else:
            return TraceResult("mismatch", index)
    return TraceResult("matched", len(observed) - 1)
