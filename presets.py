"""Built-in preset automata for classroom demo."""

from __future__ import annotations

from automata import Automaton, automaton_to_dict

# ---------------------------------------------------------------------------
# 1. DFA: strings over {0,1} ending in "01"
# ---------------------------------------------------------------------------
_ends_01 = Automaton(
    states={"q0", "q1", "q2"},
    alphabet={"0", "1"},
    transitions={
        "q0": {"0": "q1", "1": "q0"},
        "q1": {"0": "q1", "1": "q2"},
        "q2": {"0": "q1", "1": "q0"},
    },
    start_state="q0",
    accept_states={"q2"},
    is_dfa=True,
)

# ---------------------------------------------------------------------------
# 2. NFA: strings over {a,b} ending in "ab" or "ba"
#    q0 loops on a,b and nondeterministically branches to:
#      branch "ab": q0 -a-> q1 -b-> q2 (accept)
#      branch "ba": q0 -b-> q3 -a-> q4 (accept)
# ---------------------------------------------------------------------------
_ends_ab_ba = Automaton(
    states={"q0", "q1", "q2", "q3", "q4"},
    alphabet={"a", "b"},
    transitions={
        "q0": {"a": {"q0", "q1"}, "b": {"q0", "q3"}},
        "q1": {"b": {"q2"}},
        "q2": {},
        "q3": {"a": {"q4"}},
        "q4": {},
    },
    start_state="q0",
    accept_states={"q2", "q4"},
    is_dfa=False,
)

# ---------------------------------------------------------------------------
# 3. DFA: strings over {0,1} with even count of 0s AND even count of 1s
#    State name encodes (parity_of_0s, parity_of_1s): q00 = (even, even)
# ---------------------------------------------------------------------------
_even_zeros_ones = Automaton(
    states={"q00", "q10", "q01", "q11"},
    alphabet={"0", "1"},
    transitions={
        "q00": {"0": "q10", "1": "q01"},
        "q10": {"0": "q00", "1": "q11"},
        "q01": {"0": "q11", "1": "q00"},
        "q11": {"0": "q01", "1": "q10"},
    },
    start_state="q00",
    accept_states={"q00"},
    is_dfa=True,
)

# ---------------------------------------------------------------------------
# 4. NFA: (a|b)*abb over {a,b}  (4 states, no epsilon)
# ---------------------------------------------------------------------------
_abb_nfa = Automaton(
    states={"q0", "q1", "q2", "q3"},
    alphabet={"a", "b"},
    transitions={
        "q0": {"a": {"q0", "q1"}, "b": {"q0"}},
        "q1": {"b": {"q2"}},
        "q2": {"b": {"q3"}},
        "q3": {},
    },
    start_state="q0",
    accept_states={"q3"},
    is_dfa=False,
)

# ---------------------------------------------------------------------------
# 5. DFA: minimization demo — 5 states collapse to 3
#    q0 ≡ q1  (both non-accept, same next-state behaviour)
#    q3 ≡ q4  (both accept,     same next-state behaviour)
#    q2 is unique (accept state that keeps looping on 'a')
# ---------------------------------------------------------------------------
_minimizable = Automaton(
    states={"q0", "q1", "q2", "q3", "q4"},
    alphabet={"a", "b"},
    transitions={
        "q0": {"a": "q2", "b": "q1"},
        "q1": {"a": "q2", "b": "q0"},
        "q2": {"a": "q2", "b": "q3"},
        "q3": {"a": "q2", "b": "q4"},
        "q4": {"a": "q2", "b": "q3"},
    },
    start_state="q0",
    accept_states={"q2", "q3"},
    is_dfa=True,
)

# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------
PRESETS: dict[str, Automaton] = {
    "ends_01": _ends_01,
    "ends_ab_ba": _ends_ab_ba,
    "even_zeros_ones": _even_zeros_ones,
    "abb_nfa": _abb_nfa,
    "minimizable": _minimizable,
}

PRESET_META: list[dict] = [
    {
        "id": "ends_01",
        "name": "DFA: Strings ending in '01'",
        "description": "Deterministic Finite Automaton over {0,1} that accepts strings ending with '01'. Uses 3 states to track partial matches.",
    },
    {
        "id": "ends_ab_ba",
        "name": "NFA: Strings ending in 'ab' or 'ba'",
        "description": "Nondeterministic Finite Automaton over {a,b} that accepts strings ending with either 'ab' or 'ba'. Demonstrates nondeterminism and epsilon-transitions.",
    },
    {
        "id": "even_zeros_ones",
        "name": "DFA: Even number of 0s and 1s",
        "description": "Deterministic Finite Automaton over {0,1} that accepts strings with an even count of both 0s AND 1s. Uses 4 states to track parity.",
    },
    {
        "id": "abb_nfa",
        "name": "NFA: (a|b)*abb",
        "description": "Nondeterministic Finite Automaton over {a,b} that accepts strings matching the regex (a|b)*abb. Demonstrates pattern matching without epsilon-transitions.",
    },
    {
        "id": "minimizable",
        "name": "DFA: Minimization demo (5→3 states)",
        "description": "Deterministic Finite Automaton with 5 redundant states that can be minimized to 3 equivalent states. Perfect for demonstrating the table-filling minimization algorithm.",
    },
]


def get_preset(preset_id: str) -> dict | None:
    """Return automaton_to_dict() output for the given preset id, or None."""
    automaton = PRESETS.get(preset_id)
    if automaton is None:
        return None
    return automaton_to_dict(automaton)


def list_presets() -> list[dict]:
    """Return the PRESET_META list."""
    return PRESET_META
