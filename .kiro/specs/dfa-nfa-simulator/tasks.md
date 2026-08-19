# Implementation Plan: DFA/NFA Visual Simulator

## Overview

Implement a Flask web application that provides four automata-theory tools: DFA/NFA string simulation, NFA-to-DFA subset construction, DFA minimization (table-filling), and Regex-to-NFA (Thompson's construction). The backend is pure Python; the frontend uses vis.js for graph visualization. All computation is stateless per-request; no database is used.

---

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create the following files/directories: `app.py`, `automata.py`, `algorithms.py`, `regex_parser.py`, `validator.py`, `presets.py`, `templates/` (with `base.html`, `index.html`, `convert.html`, `minimize.html`, `regex.html`), `static/css/style.css`, `static/js/graph.js`, `static/js/simulate.js`, `static/js/convert.js`, `static/js/minimize.js`, `static/js/regex.js`, `tests/__init__.py`, `tests/strategies.py`, `tests/test_algorithms.py`, `tests/test_regex_parser.py`, `tests/test_validator.py`, `tests/test_api.py`, `requirements.txt`
  - Populate `requirements.txt` with pinned versions: `flask==3.0.3`, `hypothesis==6.100.0`, `pytest==8.2.2`, `pytest-flask==1.3.0`
  - _Requirements: 8.1-8.9_

- [x] 2. Implement core data models (`automata.py`)
  - [x] 2.1 Implement `Automaton`, `SimulationResult`, `ConversionResult`, `MinimizationResult`, `RegexNFAResult` dataclasses as specified in the design document
  - [x] 2.2 Implement a helper `automaton_to_dict(a: Automaton) -> dict` that serializes an `Automaton` to the JSON schema defined in the design
  - [x] 2.3 Implement `automaton_from_dict(d: dict) -> Automaton` that deserializes an automaton JSON object (handling both DFA single-state and NFA list-of-states transition values)
  - _Requirements: 1.1, 1.6, 1.8_

- [x] 3. Implement input validation (`validator.py`)
  - [x] 3.1 Implement `validate_automaton(data: dict) -> list[str]` that checks: non-empty states, non-empty alphabet, start state in states, all accept states in states, all transition source/target states in states, all transition symbols in alphabet (excluding "eps"), no duplicate state names. Return all errors as a list.
  - [x] 3.2 Implement `validate_simulation_input(automaton: Automaton, input_string: str) -> list[str]` that checks each character of the input string is in the automaton's alphabet
  - _Requirements: 1.1-1.7, 10.1-10.6_

  - [ ]* 3.3 Write property tests for validator in `tests/test_validator.py`
    - **Property 9: Validation Rejects Invalid Automata**
    - Test: for any automaton definition with start_state not in states, verify non-empty error list
    - Test: for any automaton definition with accept_state not in states, verify non-empty error list
    - Test: for any automaton definition with transition referencing unknown state, verify non-empty error list
    - Use Hypothesis `@given` with `max_examples=200`
    - **Validates: Requirements 1.2, 1.3, 1.4, 1.5, 1.7, 10.1-10.5**

- [x] 4. Implement epsilon-closure and NFA simulation (`algorithms.py`)
  - [x] 4.1 Implement `epsilon_closure(nfa: Automaton, states: set[str]) -> frozenset[str]` using BFS over "eps" transitions as described in the design pseudocode
  - [x] 4.2 Implement `nfa_simulate(nfa: Automaton, input_string: str) -> SimulationResult` that initializes with epsilon-closure of start state, steps through the string computing union + epsilon-closure at each step, records `step_log`, and sets `accepted` based on whether the final active set intersects `accept_states`
  - _Requirements: 3.1-3.6_

  - [ ]* 4.3 Write property tests for epsilon-closure in `tests/test_algorithms.py`
    - **Property 3: epsilon-closure Idempotence**
    - Test: for any NFA and any state set S, `epsilon_closure(epsilon_closure(S)) == epsilon_closure(S)`
    - Use Hypothesis custom strategy `st_nfa()` from `tests/strategies.py`
    - Tag: `Feature: dfa-nfa-simulator, Property 3: epsilon closure idempotence`
    - `@settings(max_examples=300)`
    - **Validates: Requirements 3.1, 4.1**

- [x] 5. Implement DFA simulation (`algorithms.py`)
  - [x] 5.1 Implement `dfa_simulate(dfa: Automaton, input_string: str) -> SimulationResult` that initializes current state to `start_state`, iterates over each symbol applying the transition function, handles missing transitions as an implicit dead state (REJECTED), records the full path, and sets `accepted` based on whether the final state is in `accept_states`
  - _Requirements: 2.1-2.6_

  - [ ]* 5.2 Write property tests for DFA simulation in `tests/test_algorithms.py`
    - **Property 1: DFA Simulation Determinism**
    - Test: for any DFA and valid string of length n, `path[0] == start_state`, `len(path) == n+1`, and `accepted == (path[-1] in accept_states)`
    - Use `st_dfa()` strategy and `st.text(alphabet, max_size=20)`
    - Tag: `Feature: dfa-nfa-simulator, Property 1: DFA simulation determinism`
    - `@settings(max_examples=200)`
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.5**

- [x] 6. Implement subset construction NFA-to-DFA (`algorithms.py`)
  - [x] 6.1 Implement `nfa_to_dfa(nfa: Automaton) -> ConversionResult` following the design pseudocode: start with `epsilon_closure({start_state})` as D0, use a worklist, for each unprocessed subset and each symbol (excluding "eps") compute the reachable subset, assign DFA state names, mark accept states when NFA subset contains any NFA accept state, accumulate the conversion table incrementally (one row per processed DFA state), and build the final `Automaton` object
  - _Requirements: 4.1-4.6, 4.9_

  - [ ]* 6.2 Write property tests for subset construction in `tests/test_algorithms.py`
    - **Property 2: NFA Accepts Iff DFA Accepts (Language Equivalence)**
    - Test: for any NFA and input string w, `nfa_simulate(nfa, w).accepted == dfa_simulate(nfa_to_dfa(nfa).dfa, w).accepted`
    - Tag: `Feature: dfa-nfa-simulator, Property 2: NFA-DFA language equivalence`
    - `@settings(max_examples=200)`
    - **Validates: Requirements 3.3, 4.2, 4.5**

  - [ ]* 6.3 Write property tests for subset construction completeness in `tests/test_algorithms.py`
    - **Property 4: Subset Construction Completeness**
    - Test: for any NFA, every DFA state in the conversion result has exactly one outgoing transition per alphabet symbol (using dead state for missing transitions)
    - Tag: `Feature: dfa-nfa-simulator, Property 4: subset construction completeness`
    - `@settings(max_examples=200)`
    - **Validates: Requirements 4.2, 4.3**

- [x] 7. Checkpoint - run all algorithm tests so far
  - Ensure all tests in `tests/test_algorithms.py` and `tests/test_validator.py` pass
  - Run: `pytest tests/test_algorithms.py tests/test_validator.py -v`
  - Ask the user if questions arise before continuing.

- [ ] 8. Implement DFA minimization table-filling algorithm (`algorithms.py`)
  - [x] 8.1 Implement `minimize_dfa(dfa: Automaton) -> MinimizationResult` following the table-filling design:
    - Step 1: Initialize `table` as `{(p,q): False}` for all state pairs (p < q lexicographically); mark `True` for all (accept, non-accept) pairs
    - Step 2: Iterate until no changes - unconditionally mark `(p,q)` if any symbol leads to an already-marked pair
    - Step 3: Build equivalence classes from unmarked pairs using union-find; merge states
    - Step 4: Build minimized `Automaton` with one representative per equivalence class
    - Return `already_minimal=True` when no pairs were merged
  - [ ] 8.2 Add guard in `minimize_dfa`: if `automaton.is_dfa == False`, return `MinimizationResult` with `error="Please convert to DFA before minimizing."`
  - _Requirements: 5.1-5.9_

  - [ ]* 8.3 Write property tests for DFA minimization in `tests/test_algorithms.py`
    - **Property 5: Minimized DFA Language Equivalence**
    - Test: for any DFA and input string w, `dfa_simulate(dfa, w).accepted == dfa_simulate(minimize_dfa(dfa).minimized_dfa, w).accepted`
    - Tag: `Feature: dfa-nfa-simulator, Property 5: minimized DFA language equivalence`
    - `@settings(max_examples=200)`
    - **Validates: Requirements 5.4, 5.5**

  - [ ]* 8.4 Write property tests for minimization idempotence in `tests/test_algorithms.py`
    - **Property 6: Minimization Idempotence**
    - Test: for any DFA, minimizing the result of `minimize_dfa(dfa)` produces the same state count and acceptance behavior as `minimize_dfa(dfa)`
    - Tag: `Feature: dfa-nfa-simulator, Property 6: minimization idempotence`
    - `@settings(max_examples=200)`
    - **Validates: Requirements 5.3, 5.6**

- [x] 9. Implement Thompson's Construction regex-to-NFA (`regex_parser.py`)
  - [x] 9.1 Implement a tokenizer `tokenize(regex: str) -> list` that produces tokens for: literals (single chars), `|`, `*`, `+`, `?`, `(`, `)`, `eps`
  - [x] 9.2 Implement a recursive descent parser with functions `parse_expr`, `parse_concat`, `parse_quantified`, `parse_atom` that produce `NFAFragment` objects (dataclass with `start: str`, `accept: str`, `states: set`, `transitions: dict`)
  - [x] 9.3 Implement NFA fragment builders: `build_literal(ch)`, `build_concat(a, b)`, `build_union(a, b)`, `build_star(a)` using epsilon-transitions as specified in the design; implement `build_plus(a)` as concat(a, star(a)) and `build_optional(a)` as union(a, epsilon)
  - [x] 9.4 Implement `regex_to_nfa(regex: str) -> RegexNFAResult` that tokenizes the regex, parses it, and returns the resulting `Automaton`; return descriptive parse errors for invalid syntax
  - _Requirements: 6.1-6.9_

  - [ ]* 9.5 Write property tests for Thompson's construction in `tests/test_regex_parser.py`
    - **Property 7: Thompson's NFA Round-Trip Equivalence**
    - Test: for simple regexes over {a, b} (literals, concat, union, star), the NFA produced by Thompson's construction accepts a string iff the string matches the regex semantically - use Python's `re` module as ground truth
    - Test: for any valid regex, the NFA has exactly 1 start state and 1 accept state
    - Tag: `Feature: dfa-nfa-simulator, Property 7: Thompson NFA acceptance`
    - `@settings(max_examples=200)`
    - **Validates: Requirements 6.2, 6.4, 6.5, 6.6**

  - [ ]* 9.6 Write pipeline property test in `tests/test_regex_parser.py`
    - **Property 8: Regex-to-NFA-to-DFA Language Preservation**
    - Test: for any regex r and string w, `nfa_simulate(regex_to_nfa(r).nfa, w).accepted == dfa_simulate(nfa_to_dfa(regex_to_nfa(r).nfa).dfa, w).accepted`
    - Tag: `Feature: dfa-nfa-simulator, Property 8: regex-NFA-DFA pipeline`
    - `@settings(max_examples=200)`
    - **Validates: Requirements 6.2, 4.2, 4.5**

- [x] 10. Implement Hypothesis custom strategies (`tests/strategies.py`)
  - Implement `st_dfa(alphabet=["a","b"], max_states=6)` - generates complete DFAs with random transitions
  - Implement `st_nfa(alphabet=["a","b"], max_states=5)` - generates NFAs with random transitions including some epsilon-transitions
  - Implement `st_simple_regex(max_depth=3)` - generates simple regexes over {a, b} using literals, concat, |, *
  - Implement `st_invalid_automaton_definition()` - generates automaton dicts with at least one of: start_state outside states, accept_state outside states, transition to unknown state
  - _Requirements: all property test tasks above_

- [ ] 11. Checkpoint - run all algorithm and regex parser tests
  - Run: `pytest tests/test_algorithms.py tests/test_regex_parser.py tests/test_validator.py -v`
  - Ask the user if questions arise before continuing.

- [ ] 12. Implement preset automata (`presets.py`)
  - [ ] 12.1 Define 5 preset `Automaton` instances as Python dictionaries keyed by ID:
    - `"ends_01"`: DFA over {0,1} accepting strings ending in "01" (3 states)
    - `"ends_ab_ba"`: NFA with epsilon-transitions accepting strings ending in "ab" or "ba" over {a,b}
    - `"even_zeros_ones"`: DFA over {0,1} accepting strings with even count of 0s and even count of 1s (4 states)
    - `"abb_nfa"`: NFA for (a|b)*abb over {a,b} (4 states, no epsilon-transitions)
    - `"minimizable"`: DFA with redundant states designed to demonstrate minimization (5+ states collapsing to 3)
  - [ ] 12.2 Implement `get_preset(preset_id: str) -> Automaton | None` and `list_presets() -> list[dict]`
  - _Requirements: 7.1-7.5_

- [ ] 13. Implement Flask API routes (`app.py`)
  - [ ] 13.1 Implement `POST /api/simulate`: parse request JSON, call `validate_automaton` + `validate_simulation_input`, dispatch to `dfa_simulate` or `nfa_simulate` based on `is_dfa`, serialize result to JSON, handle errors returning `{"error": "..."}` - never expose stack traces
  - [ ] 13.2 Implement `POST /api/convert/nfa-to-dfa`: validate NFA definition, call `nfa_to_dfa`, return DFA + table as JSON
  - [ ] 13.3 Implement `POST /api/minimize`: validate DFA definition, check `is_dfa == True` (else return error), call `minimize_dfa`, return minimized DFA + distinguishability table + equivalence classes
  - [ ] 13.4 Implement `POST /api/regex-to-nfa`: parse `regex` field from JSON, call `regex_to_nfa`, return NFA as JSON
  - [ ] 13.5 Implement `GET /api/presets`: call `list_presets()`, return JSON array
  - [ ] 13.6 Implement `GET /api/presets/<preset_id>`: call `get_preset(preset_id)`, return automaton JSON or HTTP 404
  - [ ] 13.7 Register `@app.errorhandler(400)` returning `{"message": "Bad request"}` with `Content-Type: application/json`
  - [ ] 13.8 Add Flask routes `GET /`, `GET /convert`, `GET /minimize`, `GET /regex` that render the corresponding HTML templates
  - _Requirements: 8.1-8.9_

  - [ ]* 13.9 Write API integration tests in `tests/test_api.py`
    - Test each endpoint with valid input - assert HTTP 200 and correct response shape
    - Test each endpoint with malformed JSON - assert HTTP 400
    - Test `/api/simulate` with DFA and NFA examples from the acceptance test table (5 accept + 5 reject per type)
    - Test `/api/minimize` with NFA input - assert error response
    - Test `/api/presets` returns 5+ presets; test `/api/presets/<id>` for each preset
    - _Requirements: 8.1-8.9, 7.3-7.5_

- [ ] 14. Implement HTML templates and base layout
  - [ ] 14.1 Create `templates/base.html` with: navbar links (Simulate, NFA-to-DFA, Minimize, Regex-to-NFA), vis.js CDN script tag, `static/css/style.css` link, and a `{% block content %}` placeholder
  - [ ] 14.2 Create `templates/index.html` (extends base) with: automaton definition form (states, alphabet, start state, accept states, transition table, is_dfa checkbox), preset loader dropdown, input string field, "Simulate" button, step controls (Next Step, Auto Play, Reset), graph container `<div id="graph">`, result banner `<div id="result">`
  - [ ] 14.3 Create `templates/convert.html` with: NFA definition form, "Convert" button, two graph containers (NFA and DFA side-by-side), subset construction table container
  - [ ] 14.4 Create `templates/minimize.html` with: DFA definition form, "Minimize" button, two graph containers (original and minimized), distinguishability table container
  - [ ] 14.5 Create `templates/regex.html` with: regex input field, operator reference guide, "Build NFA" button, graph container, state/transition count summary
  - _Requirements: 9.3, 9.6_

- [ ] 15. Implement frontend graph rendering (`static/js/graph.js`)
  - [ ] 15.1 Implement `buildVisNetwork(containerId, automaton)` that converts an `Automaton` JSON to vis.js `nodes` and `edges`: start state gets an arrow marker, accept states use `shape: "doublecircle"`, all states use `shape: "circle"`, multi-symbol transitions on the same edge pair are merged into a single edge with comma-separated labels
  - [ ] 15.2 Implement `highlightStates(network, stateList, color)` that updates node colors for a list of state names
  - [ ] 15.3 Implement `clearHighlights(network)` that resets all nodes to default color
  - _Requirements: 9.1, 9.2, 2.7, 3.7_

- [ ] 16. Implement simulation step-through frontend (`static/js/simulate.js`)
  - [ ] 16.1 On "Simulate" button click: POST to `/api/simulate` with automaton definition and input string; on success store `steps` array and render initial graph
  - [ ] 16.2 Implement "Next Step" button: call `highlightStates` for the current step's active state(s), advance step counter, display current symbol being consumed
  - [ ] 16.3 Implement "Auto Play": cycle through all steps with a 600ms `setInterval` delay, then show result banner
  - [ ] 16.4 On simulation complete: show green ACCEPTED or red REJECTED banner in `#result`; display the full path as a sequence of state badges
  - [ ] 16.5 Implement preset loader: on preset selection, GET `/api/presets/<id>`, populate form fields, re-render graph
  - [ ] 16.6 On API error response: display error message inline below the relevant form field
  - _Requirements: 2.7, 2.8, 9.5, 9.7, 9.8_

- [ ] 17. Implement NFA-to-DFA conversion frontend (`static/js/convert.js`)
  - [ ] 17.1 On "Convert" button click: POST to `/api/convert/nfa-to-dfa`; on success render NFA graph on left and DFA graph on right using `buildVisNetwork`
  - [ ] 17.2 Render the subset construction table: create an HTML table with columns DFA State, NFA Subset, and one column per alphabet symbol; populate from `table` array in API response
  - _Requirements: 4.7, 4.8_

- [ ] 18. Implement minimization frontend (`static/js/minimize.js`)
  - [ ] 18.1 On "Minimize" button click: POST to `/api/minimize`; on success render original DFA on left, minimized DFA on right
  - [ ] 18.2 Render the distinguishability table as a triangular HTML table with state pairs as rows and a checkmark (marked) or X (unmarked) indicator
  - [ ] 18.3 Display equivalence classes as a list and a banner indicating whether the DFA was "Already minimal" or "Reduced from N to M states"
  - _Requirements: 5.7, 5.8_

- [ ] 19. Implement regex-to-NFA frontend (`static/js/regex.js`)
  - [ ] 19.1 On "Build NFA" button click: POST to `/api/regex-to-nfa`; on success render the Thompson's NFA graph using `buildVisNetwork`
  - [ ] 19.2 Display state count and transition count below the graph
  - [ ] 19.3 Display parse errors inline below the regex input field
  - _Requirements: 6.8, 9.8_

- [ ] 20. Implement `static/css/style.css`
  - Style the navbar, two-panel layout (form left, graph right), transition table editor (add/remove rows), ACCEPTED (green) / REJECTED (red) result banner, step controls, and responsive layout for smaller screens
  - _Requirements: 9.3, 9.4, 9.7_

- [ ] 21. Implement dynamic transition table editor in the automaton form
  - Add JavaScript (inline in templates or in a shared `form.js`) that: when states or alphabet inputs change, regenerates the transition table rows and columns; for NFA tables, each cell is a multi-value text input (comma-separated states); for DFA tables, each cell is a single-value text input
  - _Requirements: 9.4_

- [ ] 22. Final checkpoint - run full test suite and verify all endpoints
  - Run: `pytest tests/ -v`
  - Manually verify each of the 5 preset automata loads correctly in the UI
  - Confirm `flask run` starts without errors
  - Ask the user if questions arise before concluding.

---

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster MVP
- The Hypothesis strategies in `tests/strategies.py` (task 10) should be implemented before the property tests that depend on them - complete task 10 early if running property tests
- Each property test references a design document property by number and requirements clause for full traceability
- All algorithm modules (`automata.py`, `algorithms.py`, `regex_parser.py`) are pure Python with no Flask dependency and can be tested independently with `pytest` without starting the Flask server
- Start `flask run` manually from the project root - do not run it as a background process during development

## Task Dependency Graph

```json
{
  "waves": [
    {"wave": 1, "tasks": ["1"]},
    {"wave": 2, "tasks": ["2"]},
    {"wave": 3, "tasks": ["3", "4", "5", "6"]},
    {"wave": 4, "tasks": ["7", "10"]},
    {"wave": 5, "tasks": ["8", "9"]},
    {"wave": 6, "tasks": ["11"]},
    {"wave": 7, "tasks": ["12"]},
    {"wave": 8, "tasks": ["13"]},
    {"wave": 9, "tasks": ["14"]},
    {"wave": 10, "tasks": ["15", "20", "21"]},
    {"wave": 11, "tasks": ["16", "17", "18", "19"]},
    {"wave": 12, "tasks": ["22"]}
  ]
}
```
