"""Hypothesis custom strategies for DFA/NFA/Regex generation."""

from hypothesis import strategies as st
from typing import Callable
import random


@st.composite
def st_dfa(draw, alphabet=None, max_states=6):
    """
    Generate a complete DFA with random transitions.
    
    A complete DFA has:
    - A set of states (q0, q1, ..., qN)
    - A complete transition table (all states have transitions for all symbols)
    - A randomly selected start state
    - A randomly selected set of accept states (may be empty or contain any states)
    
    Args:
        alphabet: List of symbols (default: ["a", "b"])
        max_states: Maximum number of states to generate (default: 6, minimum: 2)
    
    Returns:
        Automaton dict with is_dfa=True
    """
    if alphabet is None:
        alphabet = ["a", "b"]
    
    # Ensure we have at least 2 states
    num_states = draw(st.integers(min_value=2, max_value=max(2, max_states)))
    states = [f"q{i}" for i in range(num_states)]
    
    # Pick a random start state
    start_state = draw(st.sampled_from(states))
    
    # Pick random accept states (can be empty, but typically non-empty for useful tests)
    accept_states = draw(st.lists(
        st.sampled_from(states),
        unique=True,
        min_size=1,
        max_size=num_states
    ))
    
    # Build complete transition table: every state must have a transition for every symbol
    transitions = {}
    for state in states:
        transitions[state] = {}
        for symbol in alphabet:
            # For DFA, target is a single state (string, not a set)
            target = draw(st.sampled_from(states))
            transitions[state][symbol] = target
    
    return {
        "states": states,
        "alphabet": alphabet,
        "transitions": transitions,
        "start_state": start_state,
        "accept_states": accept_states,
        "is_dfa": True
    }


@st.composite
def st_nfa(draw, alphabet=None, max_states=5):
    """
    Generate an NFA with random transitions including epsilon-transitions.
    
    An NFA has:
    - A set of states
    - Transitions that may be nondeterministic (multiple targets per symbol)
    - Epsilon transitions (represented as "eps" symbol)
    - A randomly selected start state
    - A randomly selected set of accept states
    
    Args:
        alphabet: List of symbols (default: ["a", "b"], "eps" is added for epsilon)
        max_states: Maximum number of states (default: 5, minimum: 2)
    
    Returns:
        Automaton dict with is_dfa=False
    """
    if alphabet is None:
        alphabet = ["a", "b"]
    
    # Ensure at least 2 states
    num_states = draw(st.integers(min_value=2, max_value=max(2, max_states)))
    states = [f"q{i}" for i in range(num_states)]
    
    # Pick a random start state
    start_state = draw(st.sampled_from(states))
    
    # Pick random accept states (at least 1 for useful tests)
    accept_states = draw(st.lists(
        st.sampled_from(states),
        unique=True,
        min_size=1,
        max_size=num_states
    ))
    
    # Build transition table with nondeterminism
    # For each state and symbol, randomly include 0-3 target states
    transitions = {}
    all_symbols = alphabet + ["eps"]  # Include epsilon transitions
    
    for state in states:
        transitions[state] = {}
        for symbol in all_symbols:
            # Decide whether to include a transition for this symbol
            # Most symbols should have at least some transitions, but not always
            has_transition = draw(st.booleans())
            
            if has_transition:
                # For NFA, target is a set of states (can be multiple or empty, but include at least 1)
                num_targets = draw(st.integers(min_value=1, max_value=min(3, num_states)))
                targets = draw(st.lists(
                    st.sampled_from(states),
                    unique=True,
                    min_size=num_targets,
                    max_size=num_targets
                ))
                transitions[state][symbol] = targets
    
    return {
        "states": states,
        "alphabet": alphabet,
        "transitions": transitions,
        "start_state": start_state,
        "accept_states": accept_states,
        "is_dfa": False
    }


@st.composite
def st_simple_regex(draw, max_depth=3):
    """
    Generate simple regular expressions over {a, b}.
    
    Supports: literals (a, b), concatenation (implicit), union (|), star (*), +, ?.
    
    Args:
        max_depth: Maximum depth of the expression tree (default: 3)
    
    Returns:
        A regex string over the alphabet {a, b}
    """
    # Generate a flat list of elements and combine them
    # This approach is simpler and more compatible with Hypothesis
    
    # First decide overall structure: simple term, concatenation, or union
    structure = draw(st.sampled_from(["simple", "concat", "union"]))
    
    def generate_simple_term():
        """Generate a simple term (literal or eps)."""
        base = draw(st.sampled_from(["a", "b", "eps"]))
        # Optionally add a quantifier
        quantifier = draw(st.sampled_from(["", "", "", "*", "+", "?"]))
        return base + quantifier
    
    if structure == "simple":
        return generate_simple_term()
    
    elif structure == "concat":
        # Generate 2-3 simple terms and concatenate
        num_terms = draw(st.integers(min_value=2, max_value=3))
        terms = [generate_simple_term() for _ in range(num_terms)]
        return "".join(terms)
    
    else:  # union
        # Generate two branches separated by |
        left_num = draw(st.integers(min_value=1, max_value=2))
        right_num = draw(st.integers(min_value=1, max_value=2))
        left_terms = [generate_simple_term() for _ in range(left_num)]
        right_terms = [generate_simple_term() for _ in range(right_num)]
        return "".join(left_terms) + "|" + "".join(right_terms)


@st.composite
def st_invalid_automaton_definition(draw):
    """
    Generate automaton definitions with at least one invalid property.
    
    Invalid properties include:
    - start_state not in states
    - accept_state not in states
    - transition referencing unknown state
    - transition referencing unknown symbol (excluding "eps")
    
    Returns:
        A dict representing an invalid automaton definition
    """
    # Start with a valid base
    valid_automaton = draw(st_dfa(alphabet=["a", "b"], max_states=4))
    
    # Choose what kind of invalidity to introduce
    invalidity_type = draw(st.sampled_from([
        "bad_start_state",
        "bad_accept_state",
        "bad_transition_target",
        "bad_transition_symbol"
    ]))
    
    if invalidity_type == "bad_start_state":
        # Set start_state to something not in states
        valid_automaton["start_state"] = "q_invalid"
    
    elif invalidity_type == "bad_accept_state":
        # Add an invalid state to accept_states
        valid_automaton["accept_states"].append("q_invalid")
    
    elif invalidity_type == "bad_transition_target":
        # Modify a transition to point to a non-existent state
        state = draw(st.sampled_from(list(valid_automaton["states"])))
        symbol = draw(st.sampled_from(valid_automaton["alphabet"]))
        if symbol in valid_automaton["transitions"][state]:
            valid_automaton["transitions"][state][symbol] = "q_nonexistent"
    
    elif invalidity_type == "bad_transition_symbol":
        # Add a transition with a symbol not in the alphabet (excluding "eps")
        state = draw(st.sampled_from(list(valid_automaton["states"])))
        valid_automaton["transitions"][state]["z"] = draw(st.sampled_from(valid_automaton["states"]))
    
    return valid_automaton
