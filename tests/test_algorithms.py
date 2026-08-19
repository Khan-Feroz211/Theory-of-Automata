"""Unit and property tests for algorithms module (epsilon-closure, DFA/NFA simulation, subset construction)."""

import pytest
from hypothesis import given, settings, strategies as st

from automata import Automaton, SimulationResult
from algorithms import (
    epsilon_closure,
    nfa_simulate,
    dfa_simulate,
    nfa_to_dfa,
)


class TestEpsilonClosure:
    """Tests for epsilon-closure function."""

    def test_epsilon_closure_empty_set(self):
        """Epsilon-closure of empty set is empty."""
        nfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a", "b"},
            transitions={"q0": {"eps": {"q1"}}, "q1": {}},
            start_state="q0",
            accept_states={"q1"},
            is_dfa=False,
        )
        result = epsilon_closure(nfa, set())
        assert result == frozenset()

    def test_epsilon_closure_single_state_no_eps(self):
        """Epsilon-closure of a state with no epsilon transitions returns itself."""
        nfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a"},
            transitions={"q0": {"a": {"q1"}}, "q1": {}},
            start_state="q0",
            accept_states={"q1"},
            is_dfa=False,
        )
        result = epsilon_closure(nfa, {"q0"})
        assert result == frozenset({"q0"})

    def test_epsilon_closure_chain(self):
        """Epsilon-closure follows epsilon-transition chain."""
        nfa = Automaton(
            states={"q0", "q1", "q2"},
            alphabet={"a"},
            transitions={
                "q0": {"eps": {"q1"}},
                "q1": {"eps": {"q2"}},
                "q2": {},
            },
            start_state="q0",
            accept_states={"q2"},
            is_dfa=False,
        )
        result = epsilon_closure(nfa, {"q0"})
        assert result == frozenset({"q0", "q1", "q2"})

    def test_epsilon_closure_multiple_paths(self):
        """Epsilon-closure handles multiple epsilon-transition paths."""
        nfa = Automaton(
            states={"q0", "q1", "q2", "q3"},
            alphabet={"a"},
            transitions={
                "q0": {"eps": {"q1", "q2"}},
                "q1": {"eps": {"q3"}},
                "q2": {},
                "q3": {},
            },
            start_state="q0",
            accept_states={"q3"},
            is_dfa=False,
        )
        result = epsilon_closure(nfa, {"q0"})
        assert result == frozenset({"q0", "q1", "q2", "q3"})

    def test_epsilon_closure_idempotence(self):
        """Epsilon-closure of epsilon-closure equals epsilon-closure (idempotence)."""
        nfa = Automaton(
            states={"q0", "q1", "q2"},
            alphabet={"a"},
            transitions={
                "q0": {"eps": {"q1"}},
                "q1": {"eps": {"q2"}},
                "q2": {},
            },
            start_state="q0",
            accept_states={"q2"},
            is_dfa=False,
        )
        first = epsilon_closure(nfa, {"q0"})
        second = epsilon_closure(nfa, first)
        assert first == second


class TestDFASimulation:
    """Tests for DFA simulation."""

    def test_dfa_simulate_accept_simple(self):
        """DFA accepts valid string."""
        dfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a"},
            transitions={"q0": {"a": "q1"}, "q1": {}},
            start_state="q0",
            accept_states={"q1"},
            is_dfa=True,
        )
        result = dfa_simulate(dfa, "a")
        assert result.accepted is True
        assert result.path == ["q0", "q1"]

    def test_dfa_simulate_reject_missing_transition(self):
        """DFA rejects when transition is missing (dead state)."""
        dfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a", "b"},
            transitions={"q0": {"a": "q1"}, "q1": {}},
            start_state="q0",
            accept_states={"q1"},
            is_dfa=True,
        )
        result = dfa_simulate(dfa, "b")
        assert result.accepted is False

    def test_dfa_simulate_path_construction(self):
        """DFA path includes all states visited."""
        dfa = Automaton(
            states={"q0", "q1", "q2"},
            alphabet={"a", "b"},
            transitions={
                "q0": {"a": "q1"},
                "q1": {"b": "q2"},
                "q2": {},
            },
            start_state="q0",
            accept_states={"q2"},
            is_dfa=True,
        )
        result = dfa_simulate(dfa, "ab")
        assert result.path == ["q0", "q1", "q2"]
        assert result.accepted is True

    def test_dfa_simulate_empty_string(self):
        """DFA with empty input string."""
        dfa = Automaton(
            states={"q0"},
            alphabet={"a"},
            transitions={"q0": {}},
            start_state="q0",
            accept_states={"q0"},
            is_dfa=True,
        )
        result = dfa_simulate(dfa, "")
        assert result.path == ["q0"]
        assert result.accepted is True

    def test_dfa_simulate_non_accept_state(self):
        """DFA rejects if final state is not accept state."""
        dfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a"},
            transitions={"q0": {"a": "q1"}, "q1": {}},
            start_state="q0",
            accept_states=set(),
            is_dfa=True,
        )
        result = dfa_simulate(dfa, "a")
        assert result.accepted is False


class TestNFASimulation:
    """Tests for NFA simulation."""

    def test_nfa_simulate_accept_simple(self):
        """NFA accepts valid string."""
        nfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a"},
            transitions={"q0": {"a": {"q1"}}, "q1": {}},
            start_state="q0",
            accept_states={"q1"},
            is_dfa=False,
        )
        result = nfa_simulate(nfa, "a")
        assert result.accepted is True

    def test_nfa_simulate_nondeterminism(self):
        """NFA handles nondeterministic transitions."""
        nfa = Automaton(
            states={"q0", "q1", "q2"},
            alphabet={"a"},
            transitions={
                "q0": {"a": {"q1", "q2"}},
                "q1": {},
                "q2": {},
            },
            start_state="q0",
            accept_states={"q1"},
            is_dfa=False,
        )
        result = nfa_simulate(nfa, "a")
        # Should accept because one branch leads to q1 (accept state)
        assert result.accepted is True

    def test_nfa_simulate_epsilon_transitions(self):
        """NFA handles epsilon-transitions correctly."""
        nfa = Automaton(
            states={"q0", "q1", "q2"},
            alphabet={"a"},
            transitions={
                "q0": {"eps": {"q1"}},
                "q1": {"a": {"q2"}},
                "q2": {},
            },
            start_state="q0",
            accept_states={"q2"},
            is_dfa=False,
        )
        result = nfa_simulate(nfa, "a")
        assert result.accepted is True

    def test_nfa_simulate_reject(self):
        """NFA rejects when no path leads to accept state."""
        nfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a"},
            transitions={"q0": {"a": {"q1"}}, "q1": {}},
            start_state="q0",
            accept_states={"q0"},
            is_dfa=False,
        )
        result = nfa_simulate(nfa, "a")
        assert result.accepted is False

    def test_nfa_simulate_empty_string(self):
        """NFA with empty input and epsilon to accept state."""
        nfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a"},
            transitions={"q0": {"eps": {"q1"}}, "q1": {}},
            start_state="q0",
            accept_states={"q1"},
            is_dfa=False,
        )
        result = nfa_simulate(nfa, "")
        assert result.accepted is True


class TestSubsetConstruction:
    """Tests for NFA-to-DFA subset construction."""

    def test_nfa_to_dfa_simple(self):
        """Subset construction creates valid DFA from simple NFA."""
        nfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a"},
            transitions={"q0": {"a": {"q1"}}, "q1": {}},
            start_state="q0",
            accept_states={"q1"},
            is_dfa=False,
        )
        result = nfa_to_dfa(nfa)
        assert result.dfa.is_dfa is True
        assert result.dfa.start_state == "D0"
        # DFA should have at least 2 states (one for {q0}, one for {q1})
        assert len(result.dfa.states) >= 2

    def test_nfa_to_dfa_language_preservation(self):
        """NFA and resulting DFA accept same language."""
        nfa = Automaton(
            states={"q0", "q1", "q2"},
            alphabet={"a", "b"},
            transitions={
                "q0": {"a": {"q0", "q1"}},
                "q1": {"b": {"q2"}},
                "q2": {},
            },
            start_state="q0",
            accept_states={"q2"},
            is_dfa=False,
        )
        result = nfa_to_dfa(nfa)
        
        # Test a string that should be accepted
        nfa_result = nfa_simulate(nfa, "ab")
        dfa_result = dfa_simulate(result.dfa, "ab")
        assert nfa_result.accepted == dfa_result.accepted

    def test_nfa_to_dfa_epsilon_transitions(self):
        """Subset construction handles epsilon-transitions correctly."""
        nfa = Automaton(
            states={"q0", "q1", "q2"},
            alphabet={"a"},
            transitions={
                "q0": {"eps": {"q1"}},
                "q1": {"a": {"q2"}},
                "q2": {},
            },
            start_state="q0",
            accept_states={"q2"},
            is_dfa=False,
        )
        result = nfa_to_dfa(nfa)
        dfa_result = dfa_simulate(result.dfa, "a")
        nfa_result = nfa_simulate(nfa, "a")
        assert nfa_result.accepted == dfa_result.accepted == True

    def test_nfa_to_dfa_completeness(self):
        """DFA from subset construction is complete (all states have transitions for all symbols)."""
        nfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a", "b"},
            transitions={
                "q0": {"a": {"q1"}},
                "q1": {},
            },
            start_state="q0",
            accept_states={"q1"},
            is_dfa=False,
        )
        result = nfa_to_dfa(nfa)
        dfa = result.dfa
        
        # Check that every state has exactly one transition per symbol
        for state in dfa.states:
            for symbol in dfa.alphabet:
                assert symbol in dfa.transitions.get(state, {}), \
                    f"State {state} missing transition for symbol {symbol}"

    def test_nfa_to_dfa_nondeterminism(self):
        """Subset construction resolves nondeterminism."""
        nfa = Automaton(
            states={"q0", "q1", "q2"},
            alphabet={"a"},
            transitions={
                "q0": {"a": {"q1", "q2"}},
                "q1": {},
                "q2": {},
            },
            start_state="q0",
            accept_states={"q1"},
            is_dfa=False,
        )
        result = nfa_to_dfa(nfa)
        # DFA should be deterministic (no state with multiple targets for same symbol)
        for state, sym_map in result.dfa.transitions.items():
            for symbol, target in sym_map.items():
                # DFA targets must be strings (not sets)
                assert isinstance(target, str), f"DFA state {state} symbol {symbol} target is not a string"


class TestDFAMinimization:
    """Tests for DFA minimization (table-filling algorithm)."""

    def test_minimize_dfa_single_state(self):
        """Minimizing DFA with single state returns it as-is."""
        from algorithms import minimize_dfa
        
        dfa = Automaton(
            states={"q0"},
            alphabet={"a"},
            transitions={"q0": {"a": "q0"}},
            start_state="q0",
            accept_states={"q0"},
            is_dfa=True,
        )
        result = minimize_dfa(dfa)
        assert result.already_minimal is True

    def test_minimize_dfa_nfa_input(self):
        """Minimization returns error for NFA input."""
        from algorithms import minimize_dfa
        
        nfa = Automaton(
            states={"q0", "q1"},
            alphabet={"a"},
            transitions={"q0": {"a": {"q1"}}, "q1": {}},
            start_state="q0",
            accept_states={"q1"},
            is_dfa=False,
        )
        result = minimize_dfa(nfa)
        assert result.error is not None
        assert "DFA" in result.error


# Integration tests to verify all modules work together
class TestIntegration:
    """Integration tests verifying modules work together."""

    def test_nfa_to_dfa_to_minimize_pipeline(self):
        """Complete pipeline: NFA → DFA → minimize."""
        from algorithms import minimize_dfa
        
        # Create a nondeterministic NFA
        nfa = Automaton(
            states={"q0", "q1", "q2"},
            alphabet={"a", "b"},
            transitions={
                "q0": {"a": {"q0", "q1"}},
                "q1": {"b": {"q2"}},
                "q2": {},
            },
            start_state="q0",
            accept_states={"q2"},
            is_dfa=False,
        )
        
        # Convert to DFA
        conversion = nfa_to_dfa(nfa)
        dfa = conversion.dfa
        
        # Minimize
        minimization = minimize_dfa(dfa)
        minimized = minimization.minimized_dfa
        
        # Test that language is preserved through pipeline
        test_strings = ["ab", "aab", "aaab", "b", ""]
        for s in test_strings:
            nfa_accepts = nfa_simulate(nfa, s).accepted
            dfa_accepts = dfa_simulate(dfa, s).accepted
            minimized_accepts = dfa_simulate(minimized, s).accepted
            
            assert nfa_accepts == dfa_accepts == minimized_accepts, \
                f"Language not preserved for string '{s}'"
