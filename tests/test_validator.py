"""Unit tests for input validation module."""

import pytest

from automata import Automaton
from validator import validate_automaton, validate_simulation_input


class TestValidateAutomaton:
    """Tests for automaton definition validation."""

    def test_valid_automaton(self):
        """Valid automaton definition returns no errors."""
        data = {
            "states": ["q0", "q1"],
            "alphabet": ["a", "b"],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {
                "q0": {"a": "q1"},
                "q1": {"b": "q0"},
            },
            "is_dfa": True,
        }
        errors = validate_automaton(data)
        assert errors == []

    def test_empty_states(self):
        """Empty states set produces error."""
        data = {
            "states": [],
            "alphabet": ["a"],
            "start_state": "q0",
            "accept_states": [],
            "transitions": {},
            "is_dfa": True,
        }
        errors = validate_automaton(data)
        assert any("State set must not be empty" in e for e in errors)

    def test_empty_alphabet(self):
        """Empty alphabet produces error."""
        data = {
            "states": ["q0"],
            "alphabet": [],
            "start_state": "q0",
            "accept_states": [],
            "transitions": {},
            "is_dfa": True,
        }
        errors = validate_automaton(data)
        assert any("Alphabet must not be empty" in e for e in errors)

    def test_start_state_not_in_states(self):
        """Start state not in states produces error."""
        data = {
            "states": ["q0", "q1"],
            "alphabet": ["a"],
            "start_state": "q2",
            "accept_states": ["q1"],
            "transitions": {},
            "is_dfa": True,
        }
        errors = validate_automaton(data)
        assert any("Start state" in e and "not in the state set" in e for e in errors)

    def test_accept_state_not_in_states(self):
        """Accept state not in states produces error."""
        data = {
            "states": ["q0", "q1"],
            "alphabet": ["a"],
            "start_state": "q0",
            "accept_states": ["q2"],
            "transitions": {},
            "is_dfa": True,
        }
        errors = validate_automaton(data)
        assert any("Accept state" in e and "not in the state set" in e for e in errors)

    def test_transition_source_not_in_states(self):
        """Transition source state not in states produces error."""
        data = {
            "states": ["q0", "q1"],
            "alphabet": ["a"],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {
                "q2": {"a": "q1"},
            },
            "is_dfa": True,
        }
        errors = validate_automaton(data)
        assert any("source state" in e and "not in the state set" in e for e in errors)

    def test_transition_target_not_in_states(self):
        """Transition target state not in states produces error."""
        data = {
            "states": ["q0", "q1"],
            "alphabet": ["a"],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {
                "q0": {"a": "q2"},
            },
            "is_dfa": True,
        }
        errors = validate_automaton(data)
        assert any("target state" in e and "not in the state set" in e for e in errors)

    def test_transition_symbol_not_in_alphabet(self):
        """Transition symbol not in alphabet produces error."""
        data = {
            "states": ["q0", "q1"],
            "alphabet": ["a"],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {
                "q0": {"b": "q1"},
            },
            "is_dfa": True,
        }
        errors = validate_automaton(data)
        assert any("symbol" in e and "not in the alphabet" in e for e in errors)

    def test_epsilon_transition_allowed(self):
        """Epsilon transitions are allowed even if 'eps' not in alphabet."""
        data = {
            "states": ["q0", "q1"],
            "alphabet": ["a"],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {
                "q0": {"eps": {"q1"}},
            },
            "is_dfa": False,
        }
        errors = validate_automaton(data)
        # Should not have error about "eps" symbol
        assert not any("eps" in e and "not in the alphabet" in e for e in errors)

    def test_duplicate_state_names(self):
        """Duplicate state names produce error."""
        data = {
            "states": ["q0", "q1", "q0"],
            "alphabet": ["a"],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {},
            "is_dfa": True,
        }
        errors = validate_automaton(data)
        assert any("Duplicate state name" in e for e in errors)

    def test_nfa_with_set_targets(self):
        """NFA transitions with set targets are validated correctly."""
        data = {
            "states": ["q0", "q1", "q2"],
            "alphabet": ["a"],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {
                "q0": {"a": ["q1", "q2"]},
            },
            "is_dfa": False,
        }
        errors = validate_automaton(data)
        assert errors == []

    def test_nfa_invalid_target_in_set(self):
        """NFA with invalid state in target set produces error."""
        data = {
            "states": ["q0", "q1"],
            "alphabet": ["a"],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {
                "q0": {"a": ["q1", "q2"]},
            },
            "is_dfa": False,
        }
        errors = validate_automaton(data)
        assert any("q2" in e and "not in the state set" in e for e in errors)

    def test_multiple_errors(self):
        """Multiple errors are all reported."""
        data = {
            "states": [],
            "alphabet": [],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {},
            "is_dfa": True,
        }
        errors = validate_automaton(data)
        assert len(errors) >= 2  # At least empty states and empty alphabet


class TestValidateSimulationInput:
    """Tests for simulation input validation."""

    def test_valid_input_string(self):
        """Valid input string returns no errors."""
        automaton = Automaton(
            states={"q0", "q1"},
            alphabet={"a", "b"},
            transitions={"q0": {"a": "q1"}, "q1": {}},
            start_state="q0",
            accept_states={"q1"},
            is_dfa=True,
        )
        errors = validate_simulation_input(automaton, "ab")
        assert errors == []

    def test_empty_input_string(self):
        """Empty input string is valid."""
        automaton = Automaton(
            states={"q0"},
            alphabet={"a"},
            transitions={"q0": {}},
            start_state="q0",
            accept_states={"q0"},
            is_dfa=True,
        )
        errors = validate_simulation_input(automaton, "")
        assert errors == []

    def test_symbol_not_in_alphabet(self):
        """Symbol not in alphabet produces error."""
        automaton = Automaton(
            states={"q0", "q1"},
            alphabet={"a"},
            transitions={"q0": {"a": "q1"}, "q1": {}},
            start_state="q0",
            accept_states={"q1"},
            is_dfa=True,
        )
        errors = validate_simulation_input(automaton, "b")
        assert any("b" in e and "not in the alphabet" in e for e in errors)

    def test_multiple_invalid_symbols(self):
        """Multiple invalid symbols produce multiple errors."""
        automaton = Automaton(
            states={"q0"},
            alphabet={"a"},
            transitions={"q0": {}},
            start_state="q0",
            accept_states={"q0"},
            is_dfa=True,
        )
        errors = validate_simulation_input(automaton, "bcd")
        assert len(errors) == 3  # One error per invalid symbol


class TestValidationIntegration:
    """Integration tests for validation."""

    def test_validate_then_simulate_success(self):
        """Valid automaton and input pass validation."""
        from algorithms import dfa_simulate
        
        data = {
            "states": ["q0", "q1"],
            "alphabet": ["a"],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {"q0": {"a": "q1"}, "q1": {}},
            "is_dfa": True,
        }
        
        automaton_errors = validate_automaton(data)
        assert automaton_errors == []
        
        from automata import automaton_from_dict
        automaton = automaton_from_dict(data)
        
        input_errors = validate_simulation_input(automaton, "a")
        assert input_errors == []
        
        result = dfa_simulate(automaton, "a")
        assert result.accepted is True
