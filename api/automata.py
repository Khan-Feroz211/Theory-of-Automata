from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Automaton:
    states: set[str]          # e.g. {"q0", "q1", "q2"}
    alphabet: set[str]        # e.g. {"0", "1"}
    transitions: dict         # {state: {symbol: set[state]}} for NFA
                              # {state: {symbol: state}} for DFA
    start_state: str
    accept_states: set[str]
    is_dfa: bool


@dataclass
class SimulationResult:
    accepted: bool
    path: list                # DFA: list[str]; NFA: list[set[str]]
    steps: list[dict]         # [{step, current_states, symbol, next_states}]
    error: str | None = field(default=None)


@dataclass
class ConversionResult:
    dfa: Automaton
    table: list[dict]         # [{dfa_state, nfa_subset, transitions: {sym: dfa_state}}]
    error: str | None = field(default=None)


@dataclass
class MinimizationResult:
    minimized_dfa: Automaton
    table: dict               # {(p,q): bool} — distinguishability table
    equivalence_classes: list[set[str]]
    already_minimal: bool = False
    error: str | None = field(default=None)


@dataclass
class RegexNFAResult:
    nfa: Automaton
    error: str | None = field(default=None)


def automaton_to_dict(a: Automaton) -> dict:
    """Serialize an Automaton to a JSON-compatible dictionary."""
    transitions = {}
    for state, sym_map in a.transitions.items():
        transitions[state] = {}
        for symbol, target in sym_map.items():
            if a.is_dfa:
                # DFA: target is a single state string
                transitions[state][symbol] = target
            else:
                # NFA: target may be a set or list — normalize to sorted list
                if isinstance(target, (set, frozenset)):
                    transitions[state][symbol] = sorted(target)
                elif isinstance(target, list):
                    transitions[state][symbol] = sorted(target)
                else:
                    # single string stored in NFA — wrap in list
                    transitions[state][symbol] = [target]

    return {
        "states": sorted(a.states),
        "alphabet": sorted(a.alphabet),
        "transitions": transitions,
        "start_state": a.start_state,
        "accept_states": sorted(a.accept_states),
        "is_dfa": a.is_dfa,
    }


def automaton_from_dict(d: dict) -> Automaton:
    """Deserialize an Automaton from a JSON-compatible dictionary."""
    is_dfa = d.get("is_dfa", True)

    states = set(d["states"])
    alphabet = set(d["alphabet"])
    accept_states = set(d["accept_states"])
    start_state = d["start_state"]

    transitions = {}
    for state, sym_map in d.get("transitions", {}).items():
        transitions[state] = {}
        for symbol, target in sym_map.items():
            if is_dfa:
                # DFA: target is a single state string
                transitions[state][symbol] = target
            else:
                # NFA: normalize to set[str]
                if isinstance(target, list):
                    transitions[state][symbol] = set(target)
                elif isinstance(target, set):
                    transitions[state][symbol] = target
                else:
                    # bare string — wrap in a set
                    transitions[state][symbol] = {target}

    return Automaton(
        states=states,
        alphabet=alphabet,
        transitions=transitions,
        start_state=start_state,
        accept_states=accept_states,
        is_dfa=is_dfa,
    )
