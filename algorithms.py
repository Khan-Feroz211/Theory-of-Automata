from __future__ import annotations

from itertools import combinations

from automata import Automaton, SimulationResult, ConversionResult, MinimizationResult


def epsilon_closure(nfa: Automaton, states: set[str]) -> frozenset[str]:
    """BFS to find all states reachable via ε-transitions only."""
    stack = list(states)
    closure = set(states)
    while stack:
        s = stack.pop()
        for t in nfa.transitions.get(s, {}).get("eps", set()):
            if t not in closure:
                closure.add(t)
                stack.append(t)
    return frozenset(closure)


def nfa_simulate(nfa: Automaton, input_string: str) -> SimulationResult:
    """Runs NFA simulation with epsilon closure tracking."""
    current_set = epsilon_closure(nfa, {nfa.start_state})
    # path holds one entry per step (initial + after each symbol)
    all_sets = [current_set]
    steps = []

    for i, symbol in enumerate(input_string):
        # Compute union of transitions from every state in current_set
        reachable = set()
        for s in current_set:
            targets = nfa.transitions.get(s, {}).get(symbol, set())
            reachable |= set(targets)
        next_set = epsilon_closure(nfa, reachable)

        steps.append({
            "step": i,
            "current_states": sorted(list(current_set)),
            "symbol": symbol,
            "next_states": sorted(list(next_set)),
        })

        current_set = next_set
        all_sets.append(current_set)

    accepted = bool(current_set & nfa.accept_states)
    path = [sorted(list(s)) for s in all_sets]

    return SimulationResult(accepted=accepted, path=path, steps=steps)


def dfa_simulate(dfa: Automaton, input_string: str) -> SimulationResult:
    """Runs DFA simulation, tracking state sequence."""
    current = dfa.start_state
    path = [current]
    steps = []

    for i, symbol in enumerate(input_string):
        next_state = dfa.transitions.get(current, {}).get(symbol)
        if next_state is None:
            # Implicit dead state — reject immediately
            return SimulationResult(accepted=False, path=path, steps=steps)
        steps.append({
            "step": i,
            "current_states": [current],
            "symbol": symbol,
            "next_states": [next_state],
        })
        current = next_state
        path.append(current)

    accepted = current in dfa.accept_states
    return SimulationResult(accepted=accepted, path=path, steps=steps)


def nfa_to_dfa(nfa: Automaton) -> ConversionResult:
    """Subset construction algorithm. Returns DFA + incremental table."""
    initial = epsilon_closure(nfa, {nfa.start_state})
    dfa_states = {initial: "D0"}
    worklist = [initial]
    table = []
    counter = 0
    alphabet_no_eps = nfa.alphabet - {"eps"}

    while worklist:
        current_subset = worklist.pop(0)
        row = {
            "dfa_state": dfa_states[current_subset],
            "nfa_subset": sorted(current_subset),
            "transitions": {},
        }
        for symbol in sorted(alphabet_no_eps):
            reachable = set()
            for s in current_subset:
                targets = nfa.transitions.get(s, {}).get(symbol, set())
                reachable |= set(targets)
            next_subset = epsilon_closure(nfa, reachable)
            if next_subset not in dfa_states:
                counter += 1
                dfa_states[next_subset] = f"D{counter}"
                worklist.append(next_subset)
            row["transitions"][symbol] = dfa_states[next_subset]
        table.append(row)

    # Build DFA Automaton
    dfa_transition = {}
    dfa_accept = set()
    for subset, dfa_name in dfa_states.items():
        dfa_transition[dfa_name] = {}
        if subset & nfa.accept_states:
            dfa_accept.add(dfa_name)
    for row in table:
        dfa_transition[row["dfa_state"]] = row["transitions"]

    dfa = Automaton(
        states=set(dfa_states.values()),
        alphabet=alphabet_no_eps,
        transitions=dfa_transition,
        start_state="D0",
        accept_states=dfa_accept,
        is_dfa=True,
    )
    return ConversionResult(dfa=dfa, table=table)


def minimize_dfa(dfa: Automaton) -> MinimizationResult:
    """Table-filling (Myhill-Nerode) minimization algorithm."""
    # Guard: must be a DFA
    if not dfa.is_dfa:
        return MinimizationResult(
            minimized_dfa=dfa,
            table={},
            equivalence_classes=[],
            already_minimal=True,
            error="Please convert to DFA before minimizing.",
        )

    states = sorted(dfa.states)
    accept = dfa.accept_states

    # Handle trivial cases
    if len(states) <= 1:
        return MinimizationResult(
            minimized_dfa=dfa,
            table={},
            equivalence_classes=[{s} for s in states],
            already_minimal=True,
        )

    # Step 1: Initialize distinguishability table
    # table[(p,q)] = True means p and q are distinguishable
    # Only store pairs where p < q (lexicographic order)
    table: dict[tuple, bool] = {}
    for p, q in combinations(states, 2):
        pair = (p, q)
        # Mark distinguishable if exactly one is an accept state
        table[pair] = (p in accept) != (q in accept)

    # Step 2: Iterate until convergence
    changed = True
    while changed:
        changed = False
        for (p, q) in list(table.keys()):
            if table[(p, q)]:
                continue  # already marked
            for symbol in dfa.alphabet:
                dp = dfa.transitions.get(p, {}).get(symbol)
                dq = dfa.transitions.get(q, {}).get(symbol)
                if dp is None or dq is None:
                    # One goes to dead state, other doesn't → distinguishable if one is accept
                    # Treat missing transition as implicit dead state (non-accept)
                    dp_accept = (dp in accept) if dp else False
                    dq_accept = (dq in accept) if dq else False
                    if dp_accept != dq_accept:
                        table[(p, q)] = True
                        changed = True
                        break
                    continue
                if dp == dq:
                    continue  # same target, no info
                pair2 = tuple(sorted([dp, dq]))
                if pair2 in table and table[pair2]:
                    table[(p, q)] = True
                    changed = True
                    break

    # Step 3: Build equivalence classes using union-find
    parent = {s: s for s in states}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[ry] = rx

    # Merge all indistinguishable pairs
    for (p, q), marked in table.items():
        if not marked:
            union(p, q)

    # Group states by their representative
    classes: dict[str, set[str]] = {}
    for s in states:
        rep = find(s)
        classes.setdefault(rep, set()).add(s)

    equivalence_classes = list(classes.values())

    # Check if already minimal (all classes are singletons)
    already_minimal = all(len(cls) == 1 for cls in equivalence_classes)

    # Step 4: Build minimized DFA
    # Representative for each equivalence class = the class's root
    rep_map = {s: find(s) for s in states}  # state → representative

    new_states = set(classes.keys())
    new_start = rep_map[dfa.start_state]
    new_accept = {rep_map[s] for s in dfa.accept_states}

    new_transitions: dict = {rep: {} for rep in new_states}
    for s in states:
        rep = rep_map[s]
        for symbol, target in dfa.transitions.get(s, {}).items():
            new_target = rep_map.get(target, target)
            new_transitions[rep][symbol] = new_target

    minimized = Automaton(
        states=new_states,
        alphabet=dfa.alphabet,
        transitions=new_transitions,
        start_state=new_start,
        accept_states=new_accept,
        is_dfa=True,
    )

    return MinimizationResult(
        minimized_dfa=minimized,
        table=table,
        equivalence_classes=equivalence_classes,
        already_minimal=already_minimal,
    )
