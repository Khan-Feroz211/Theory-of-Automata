"""Input validation for automaton definitions and simulation inputs."""

from automata import Automaton


def validate_automaton(data: dict) -> list[str]:
    """
    Validate an automaton definition dictionary.

    Returns a list of all error messages found. An empty list means the
    definition is valid.
    """
    errors: list[str] = []

    states: list = data.get("states", [])
    alphabet: list = data.get("alphabet", [])
    start_state = data.get("start_state", "")
    accept_states: list = data.get("accept_states", [])
    transitions: dict = data.get("transitions", {})

    # 1. States list must be non-empty
    if not states:
        errors.append("State set must not be empty.")

    # 2. Alphabet must be non-empty
    if not alphabet:
        errors.append("Alphabet must not be empty.")

    # Build a set for O(1) membership checks (only when states is non-empty)
    states_set = set(states)
    alphabet_set = set(alphabet)

    # 5. No duplicate state names
    if len(states) != len(states_set):
        seen: set[str] = set()
        for name in states:
            if name in seen:
                errors.append(f"Duplicate state name: '{name}'.")
            else:
                seen.add(name)

    # 3. start_state must be in states (only meaningful when states is non-empty)
    if states and start_state not in states_set:
        errors.append(f"Start state '{start_state}' is not in the state set.")

    # 4. Each accept state must be in states
    if states:
        for acc in accept_states:
            if acc not in states_set:
                errors.append(f"Accept state '{acc}' is not in the state set.")

    # 6, 7, 8. Validate transitions
    for src, sym_map in transitions.items():
        # 6. Source state must be in states
        if states and src not in states_set:
            errors.append(
                f"Transition source state '{src}' is not in the state set."
            )

        if not isinstance(sym_map, dict):
            continue

        for symbol, target in sym_map.items():
            # 8. Symbol must be in alphabet OR be "eps" (epsilon)
            if alphabet and symbol != "eps" and symbol not in alphabet_set:
                errors.append(
                    f"Transition symbol '{symbol}' is not in the alphabet."
                )

            # 7. Target state(s) must be in states
            if states:
                # NFA targets may be a list/set of states; DFA target is a string
                if isinstance(target, (list, set, frozenset)):
                    for t in target:
                        if t not in states_set:
                            errors.append(
                                f"Transition target state '{t}' is not in the state set."
                            )
                else:
                    if target not in states_set:
                        errors.append(
                            f"Transition target state '{target}' is not in the state set."
                        )

    return errors


def validate_simulation_input(automaton: Automaton, input_string: str) -> list[str]:
    """
    Validate that every character in *input_string* is a member of the
    automaton's alphabet.

    Returns a list of error messages (empty list = valid).
    """
    errors: list[str] = []
    for c in input_string:
        if c not in automaton.alphabet:
            errors.append(f"Input symbol '{c}' is not in the alphabet.")
    return errors
