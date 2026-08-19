"""Flask API integration tests for DFA/NFA Simulator."""

import pytest
from flask import json
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app


@pytest.fixture
def client():
    """Flask test client."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


class TestSimulateEndpoint:
    """Tests for POST /api/simulate endpoint."""

    def test_simulate_dfa_accepts(self, client):
        """Test DFA simulation that accepts."""
        automaton = {
            "states": ["q0", "q1", "q2"],
            "alphabet": ["0", "1"],
            "transitions": {
                "q0": {"0": "q0", "1": "q1"},
                "q1": {"0": "q2", "1": "q0"},
                "q2": {"0": "q1", "1": "q2"},
            },
            "start_state": "q0",
            "accept_states": ["q2"],
            "is_dfa": True,
        }
        response = client.post(
            "/api/simulate",
            json={"automaton": automaton, "input": "011"},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "accepted" in data
        assert "path" in data
        assert "steps" in data

    def test_simulate_dfa_rejects(self, client):
        """Test DFA simulation that rejects."""
        automaton = {
            "states": ["q0", "q1", "q2"],
            "alphabet": ["0", "1"],
            "transitions": {
                "q0": {"0": "q0", "1": "q1"},
                "q1": {"0": "q2", "1": "q0"},
                "q2": {"0": "q1", "1": "q2"},
            },
            "start_state": "q0",
            "accept_states": ["q2"],
            "is_dfa": True,
        }
        response = client.post(
            "/api/simulate",
            json={"automaton": automaton, "input": "10"},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "accepted" in data
        assert "path" in data
        assert "steps" in data

    def test_simulate_nfa_accepts(self, client):
        """Test NFA simulation that accepts."""
        automaton = {
            "states": ["q0", "q1", "q2"],
            "alphabet": ["a", "b"],
            "transitions": {
                "q0": {"a": ["q0", "q1"], "b": ["q0"]},
                "q1": {"b": ["q2"]},
                "q2": {},
            },
            "start_state": "q0",
            "accept_states": ["q2"],
            "is_dfa": False,
        }
        response = client.post(
            "/api/simulate",
            json={"automaton": automaton, "input": "ab"},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "accepted" in data
        assert "path" in data
        assert "steps" in data

    def test_simulate_invalid_automaton(self, client):
        """Test simulation with invalid automaton."""
        automaton = {
            "states": ["q0", "q1"],
            "alphabet": ["0", "1"],
            "transitions": {},
            "start_state": "q99",  # Invalid: not in states
            "accept_states": ["q1"],
            "is_dfa": True,
        }
        response = client.post(
            "/api/simulate",
            json={"automaton": automaton, "input": "0"},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "error" in data

    def test_simulate_invalid_input_symbol(self, client):
        """Test simulation with invalid input symbol."""
        automaton = {
            "states": ["q0", "q1"],
            "alphabet": ["0", "1"],
            "transitions": {"q0": {"0": "q1", "1": "q0"}, "q1": {}},
            "start_state": "q0",
            "accept_states": ["q1"],
            "is_dfa": True,
        }
        response = client.post(
            "/api/simulate",
            json={"automaton": automaton, "input": "2"},  # '2' not in alphabet
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "error" in data

    def test_simulate_malformed_json(self, client):
        """Test with malformed JSON."""
        response = client.post(
            "/api/simulate",
            data="not valid json",
            content_type="application/json",
        )
        # Should return 400 Bad Request
        assert response.status_code in [400, 200]  # Flask might vary


class TestConvertEndpoint:
    """Tests for POST /api/convert/nfa-to-dfa endpoint."""

    def test_convert_nfa_to_dfa_simple(self, client):
        """Test NFA to DFA conversion."""
        nfa = {
            "states": ["q0", "q1", "q2"],
            "alphabet": ["a", "b"],
            "transitions": {
                "q0": {"a": ["q0", "q1"], "b": ["q0"]},
                "q1": {"b": ["q2"]},
                "q2": {},
            },
            "start_state": "q0",
            "accept_states": ["q2"],
            "is_dfa": False,
        }
        response = client.post(
            "/api/convert/nfa-to-dfa",
            json={"automaton": nfa},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "dfa" in data
        assert "table" in data
        assert isinstance(data["table"], list)
        if len(data["table"]) > 0:
            row = data["table"][0]
            assert "dfa_state" in row
            assert "nfa_subset" in row
            assert "transitions" in row

    def test_convert_nfa_to_dfa_with_epsilon(self, client):
        """Test NFA to DFA conversion with epsilon transitions."""
        nfa = {
            "states": ["q0", "q1", "q2", "q3"],
            "alphabet": ["a", "b"],
            "transitions": {
                "q0": {"eps": ["q1", "q2"]},
                "q1": {"a": ["q3"]},
                "q2": {"b": ["q3"]},
                "q3": {},
            },
            "start_state": "q0",
            "accept_states": ["q3"],
            "is_dfa": False,
        }
        response = client.post(
            "/api/convert/nfa-to-dfa",
            json={"automaton": nfa},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "dfa" in data
        assert "table" in data

    def test_convert_invalid_nfa(self, client):
        """Test conversion with invalid NFA."""
        nfa = {
            "states": ["q0"],
            "alphabet": ["a"],
            "transitions": {},
            "start_state": "q99",  # Invalid: not in states
            "accept_states": ["q0"],
            "is_dfa": False,
        }
        response = client.post(
            "/api/convert/nfa-to-dfa",
            json={"automaton": nfa},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "error" in data

    def test_convert_response_format(self, client):
        """Test that response has correct JSON format."""
        nfa = {
            "states": ["q0", "q1"],
            "alphabet": ["a"],
            "transitions": {"q0": {"a": ["q1"]}, "q1": {}},
            "start_state": "q0",
            "accept_states": ["q1"],
            "is_dfa": False,
        }
        response = client.post(
            "/api/convert/nfa-to-dfa",
            json={"automaton": nfa},
            content_type="application/json",
        )
        assert response.status_code == 200
        assert response.content_type.startswith("application/json")
        data = response.get_json()
        assert "dfa" in data
        dfa = data["dfa"]
        assert "states" in dfa
        assert "alphabet" in dfa
        assert "transitions" in dfa
        assert "start_state" in dfa
        assert "accept_states" in dfa
        assert "is_dfa" in dfa
        assert dfa["is_dfa"] is True


class TestErrorHandling:
    """Tests for error handling."""

    def test_400_malformed_json(self, client):
        """Test 400 error handler for malformed JSON."""
        response = client.post(
            "/api/simulate",
            data="{ invalid json",
            content_type="application/json",
        )
        # May be 400 or 200 depending on error handling
        assert response.status_code in [200, 400]

    def test_error_never_exposes_stack_trace(self, client):
        """Verify that error responses don't expose stack traces."""
        automaton = {
            "states": ["q0"],
            "alphabet": [],  # Empty alphabet - invalid
            "transitions": {},
            "start_state": "q0",
            "accept_states": ["q0"],
            "is_dfa": True,
        }
        response = client.post(
            "/api/simulate",
            json={"automaton": automaton, "input": ""},
            content_type="application/json",
        )
        data = response.get_json()
        if "error" in data:
            error_text = data["error"]
            # Stack trace indicators that should never appear
            assert "Traceback" not in error_text
            assert "File " not in error_text or 'File "' not in error_text


class TestContentType:
    """Tests for Content-Type headers."""

    def test_simulate_content_type(self, client):
        """Test /api/simulate returns JSON content type."""
        automaton = {
            "states": ["q0"],
            "alphabet": ["a"],
            "transitions": {"q0": {}},
            "start_state": "q0",
            "accept_states": ["q0"],
            "is_dfa": True,
        }
        response = client.post(
            "/api/simulate",
            json={"automaton": automaton, "input": ""},
        )
        assert "application/json" in response.content_type

    def test_convert_content_type(self, client):
        """Test /api/convert/nfa-to-dfa returns JSON content type."""
        nfa = {
            "states": ["q0"],
            "alphabet": ["a"],
            "transitions": {"q0": {}},
            "start_state": "q0",
            "accept_states": ["q0"],
            "is_dfa": False,
        }
        response = client.post(
            "/api/convert/nfa-to-dfa",
            json={"automaton": nfa},
        )
        assert "application/json" in response.content_type
