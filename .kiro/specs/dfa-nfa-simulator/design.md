# Design Document: DFA/NFA Visual Simulator

## Overview

The DFA/NFA Visual Simulator is a single-page Flask web application that provides four core automata-theory tools: DFA/NFA string simulation with step-through animation, NFA→DFA conversion via subset construction, DFA minimization via the table-filling (Myhill-Nerode) algorithm, and Regex→NFA conversion via Thompson's construction. All computation is handled by a Python backend; the frontend uses vanilla JS + vis.js to render interactive automaton graphs.

The application is built for a university classroom demo environment. It runs with `flask run` from a single `app.py` entry point and requires no database — all state is in-memory per request.

---

## Architecture

```
┌──────────────────────────────────────────────────────┐
│                      Browser                         │
│  ┌──────────┐  ┌───────────┐  ┌────────────────────┐ │
│  │ Sim Page │  │ Conv Page │  │  Min / Regex Pages │ │
│  └────┬─────┘  └─────┬─────┘  └────────┬───────────┘ │
│       │              │                 │              │
│       └──────────────┼─────────────────┘              │
│                      │ fetch() REST calls             │
└──────────────────────┼─────────────────────────────── ┘
                       │ HTTP JSON
┌──────────────────────▼─────────────────────────────── ┐
│               Flask app (app.py)                      │
│  ┌────────────────────────────────────────────────┐   │
│  │                  API Routes                    │   │
│  │  POST /api/simulate                            │   │
│  │  POST /api/convert/nfa-to-dfa                  │   │
│  │  POST /api/minimize                            │   │
│  │  POST /api/regex-to-nfa                        │   │
│  │  GET  /api/presets                             │   │
│  │  GET  /api/presets/<id>                        │   │
│  └──────────────┬─────────────────────────────────┘   │
│                 │                                     │
│  ┌──────────────▼─────────────────────────────────┐   │
│  │              Algorithm Layer                   │   │
│  │  automata.py  – DFA/NFA data models & sim      │   │
│  │  algorithms.py – subset construction,          │   │
│  │                  table-filling, epsilon closure │   │
│  │  regex_parser.py – Thompson's construction     │   │
│  │  presets.py    – built-in preset definitions   │   │
│  │  validator.py  – input validation              │   │
│  └────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────── ┘
```

### Key Design Decisions

- **No ORM / database**: All computation is stateless per-request. This simplifies deployment and aligns with the project scope.
- **Algorithm layer is pure Python**: No Flask context dependencies inside `automata.py`, `algorithms.py`, or `regex_parser.py` — making them fully unit-testable.
- **vis.js for graphs**: Provides interactive pan/zoom out-of-the-box with a simple JSON node/edge API; no build step required.
- **Single HTML file per page** served by Flask's `render_template`, with inline JS for simplicity.

---

## Components and Interfaces

### Backend Modules

#### `automata.py` — Core Data Models

```python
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
    error: str | None

@dataclass
class ConversionResult:
    dfa: Automaton
    table: list[dict]         # [{dfa_state, nfa_subset, transitions: {sym: dfa_state}}]
    error: str | None

@dataclass
class MinimizationResult:
    minimized_dfa: Automaton
    table: dict               # {(p,q): bool} — distinguishability table
    equivalence_classes: list[set[str]]
    already_minimal: bool
    error: str | None

@dataclass
class RegexNFAResult:
    nfa: Automaton
    error: str | None
```

#### `validator.py` — Input Validation

```python
def validate_automaton(data: dict) -> list[str]:
    """Returns list of error messages; empty list means valid."""

def validate_simulation_input(automaton: Automaton, input_string: str) -> list[str]:
    """Validates input string symbols against automaton alphabet."""
```

#### `algorithms.py` — Algorithm Implementations

```python
def epsilon_closure(nfa: Automaton, states: set[str]) -> frozenset[str]:
    """BFS/DFS to find all states reachable via ε-transitions only."""

def nfa_simulate(nfa: Automaton, input_string: str) -> SimulationResult:
    """Runs NFA simulation with epsilon closure tracking."""

def dfa_simulate(dfa: Automaton, input_string: str) -> SimulationResult:
    """Runs DFA simulation, tracking state sequence."""

def nfa_to_dfa(nfa: Automaton) -> ConversionResult:
    """Subset construction algorithm. Returns DFA + incremental table."""

def minimize_dfa(dfa: Automaton) -> MinimizationResult:
    """Table-filling algorithm. Returns minimized DFA + table."""
```

#### `regex_parser.py` — Thompson's Construction

```python
def regex_to_nfa(regex: str) -> RegexNFAResult:
    """
    Parses regex using recursive descent, builds NFA via Thompson's construction.
    Supports: literals, concatenation, |, *, +, ?, (), eps
    """

def parse_regex(tokens: list) -> NFAFragment:
    """Recursive descent parser producing NFA fragments."""
```

Internal `NFAFragment` represents a partial NFA with a designated start and accept state.

#### `presets.py` — Built-in Examples

Returns `Automaton` instances for 5 preset scenarios (see Requirement 7).

#### `app.py` — Flask Entry Point

Registers all routes, applies input parsing, calls validator, calls algorithm layer, serializes results to JSON.

---

### REST API

All request/response bodies are JSON.

#### `POST /api/simulate`

**Request:**
```json
{
  "automaton": {
    "states": ["q0","q1","q2"],
    "alphabet": ["0","1"],
    "transitions": {"q0": {"0": "q0", "1": "q1"}, "q1": {"0": "q2", "1": "q0"}, "q2": {"0": "q1", "1": "q2"}},
    "start_state": "q0",
    "accept_states": ["q2"],
    "is_dfa": true
  },
  "input": "0110"
}
```

**Response (success):**
```json
{
  "accepted": true,
  "path": ["q0", "q0", "q1", "q0", ...],
  "steps": [{"step": 0, "current": "q0", "symbol": "0", "next": "q0"}, ...]
}
```

**Response (error):**
```json
{"error": "Accept state 'q9' is not in the state set."}
```

#### `POST /api/convert/nfa-to-dfa`

**Request:** `{"automaton": { ... NFA definition ... }}`

**Response:**
```json
{
  "dfa": { ... DFA automaton ... },
  "table": [
    {"dfa_state": "D0", "nfa_subset": ["q0","q1"], "transitions": {"a": "D1", "b": "D2"}},
    ...
  ]
}
```

#### `POST /api/minimize`

**Request:** `{"automaton": { ... DFA definition ... }}`

**Response:**
```json
{
  "minimized_dfa": { ... },
  "table": {"q0,q1": false, "q0,q2": true, ...},
  "equivalence_classes": [["q0","q3"], ["q1"], ["q2"]],
  "already_minimal": false
}
```

#### `POST /api/regex-to-nfa`

**Request:** `{"regex": "(a|b)*abb"}`

**Response:**
```json
{
  "nfa": { ... NFA definition ... }
}
```

#### `GET /api/presets`

**Response:**
```json
{"presets": [{"id": "ends_01", "name": "DFA: strings ending in 01"}, ...]}
```

#### `GET /api/presets/<id>`

**Response:** Full `Automaton` JSON object.

---

## Data Models

### Automaton JSON Schema

```json
{
  "states": ["string"],
  "alphabet": ["string"],
  "transitions": {
    "<state>": {
      "<symbol>": "<state_or_list_of_states>"
    }
  },
  "start_state": "string",
  "accept_states": ["string"],
  "is_dfa": true
}
```

- For DFA transitions: `{"q0": {"0": "q1"}}` — value is a single state string.
- For NFA transitions: `{"q0": {"a": ["q1","q2"], "eps": ["q3"]}}` — value is a list of states.
- The symbol `"eps"` is reserved for ε-transitions in NFAs.

### vis.js Graph Schema (Frontend)

```js
{
  nodes: [
    { id: "q0", label: "q0", color: {...}, shape: "circle" },
    ...
  ],
  edges: [
    { from: "q0", to: "q1", label: "0", arrows: "to" },
    ...
  ]
}
```

Accept states use `shape: "doublecircle"`. Start state has an extra invisible "start" node with an edge to it.

---

## Frontend Pages

### Page Layout

All pages share a common navbar with links to the four tools and a preset loader.

```
┌──────────────────────────────────────────────────┐
│ NavBar: [Simulate] [NFA→DFA] [Minimize] [Regex]  │
├──────────────────────────────────────────────────┤
│ Left Panel: Automaton Form + Controls            │
│ Right Panel: vis.js Graph + Result Tables        │
└──────────────────────────────────────────────────┘
```

### Simulation Page (`/`)

- Automaton definition form (states, alphabet, start, accept, transition table)
- Preset loader dropdown
- Input string field + "Simulate" button
- Step-by-step controls: "Next Step" / "Auto Play" / "Reset"
- Graph panel: highlights active state(s) at each step
- Result banner: green ACCEPTED / red REJECTED

### NFA→DFA Page (`/convert`)

- NFA definition form (same as simulation form, `is_dfa: false`)
- "Convert" button
- Left graph: original NFA
- Right graph: resulting DFA
- Subset construction table below graphs

### Minimization Page (`/minimize`)

- DFA definition form
- "Minimize" button
- Left graph: original DFA
- Right graph: minimized DFA
- Distinguishability table

### Regex→NFA Page (`/regex`)

- Regex input field with operator reference (|, *, +, ?, parentheses, eps)
- "Build NFA" button
- Graph: Thompson's NFA
- State/transition count summary

---

## Algorithm Implementations

### ε-closure

```
epsilon_closure(states):
  stack = list(states)
  closure = set(states)
  while stack:
    s = stack.pop()
    for t in transitions[s].get("eps", []):
      if t not in closure:
        closure.add(t)
        stack.append(t)
  return frozenset(closure)
```

### DFA Simulation

```
dfa_simulate(dfa, input_string):
  current = dfa.start_state
  path = [current]
  for symbol in input_string:
    if symbol not in dfa.alphabet:
      return error "symbol not in alphabet"
    next_state = dfa.transitions.get(current, {}).get(symbol)
    if next_state is None:
      return REJECTED, path  # implicit dead state
    current = next_state
    path.append(current)
  return (current in dfa.accept_states), path
```

### NFA Simulation

```
nfa_simulate(nfa, input_string):
  current_set = epsilon_closure({nfa.start_state})
  step_log = [current_set]
  for symbol in input_string:
    next_set = set()
    for state in current_set:
      for t in transitions[state].get(symbol, []):
        next_set.add(t)
    current_set = epsilon_closure(next_set)
    step_log.append(current_set)
  accepted = bool(current_set & nfa.accept_states)
  return accepted, step_log
```

### Subset Construction (NFA→DFA)

```
nfa_to_dfa(nfa):
  initial = epsilon_closure({nfa.start_state})
  dfa_states = {initial: "D0"}
  worklist = [initial]
  table = []
  counter = 0
  while worklist:
    current_subset = worklist.pop(0)
    row = {symbol: None for symbol in nfa.alphabet}
    for symbol in nfa.alphabet - {"eps"}:
      reachable = set()
      for s in current_subset:
        reachable |= set(transitions[s].get(symbol, []))
      next_subset = epsilon_closure(reachable)
      if next_subset not in dfa_states:
        counter += 1
        dfa_states[next_subset] = f"D{counter}"
        worklist.append(next_subset)
      row[symbol] = dfa_states[next_subset]
    table.append({
      "dfa_state": dfa_states[current_subset],
      "nfa_subset": sorted(current_subset),
      "transitions": row
    })
  # build DFA Automaton from dfa_states and table
  ...
  return ConversionResult(dfa, table)
```

### Table-Filling (DFA Minimization)

```
minimize_dfa(dfa):
  states = list(dfa.states)
  # Step 1: mark (accept, non-accept) pairs
  table = {(p,q): False for p,q in combinations(states,2)}
  for (p,q) in table:
    if (p in accept) != (q in accept):
      table[(p,q)] = True
  # Step 2: iterate
  changed = True
  while changed:
    changed = False
    for (p,q) in table:
      if not table[(p,q)]:
        for symbol in alphabet:
          dp = transitions[p].get(symbol)
          dq = transitions[q].get(symbol)
          if dp and dq:
            pair = tuple(sorted([dp,dq]))
            if table.get(pair, False):
              table[(p,q)] = True
              changed = True
              break
  # Step 3: merge equivalence classes
  ...
  return MinimizationResult(...)
```

### Thompson's Construction

NFA fragments are composed bottom-up from the regex AST:

| Regex construct | NFA fragment |
|---|---|
| Literal `a` | Two states, one transition on `a` |
| `A·B` (concat) | ε-transition from A's accept to B's start |
| `A\|B` (union) | New start→A, B with ε; new accept from A, B with ε |
| `A*` | New start/accept, ε-loops |
| `A+` | A followed by A* |
| `A?` | A\|ε |
| `eps` | Two states with single ε-transition |

State naming: sequential integers `q0, q1, q2, ...` globally incremented during construction.

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: DFA Simulation Determinism

*For any* valid DFA and any input string over its alphabet, the simulation SHALL produce exactly one path of length `len(input) + 1` states, and the accepted/rejected result is determined solely by whether the last state in that path is an accept state.

**Validates: Requirements 2.1, 2.2, 2.3, 2.5**

---

### Property 2: NFA Accepts Iff DFA Accepts (Language Equivalence)

*For any* NFA and any input string, the NFA simulation SHALL return ACCEPTED if and only if the DFA produced by subset construction on that NFA also returns ACCEPTED for the same string.

**Validates: Requirements 3.3, 4.2, 4.5**

---

### Property 3: ε-closure Idempotence

*For any* NFA and any set of states S, applying ε-closure twice SHALL produce the same result as applying it once: `ε_closure(ε_closure(S)) == ε_closure(S)`.

**Validates: Requirements 3.1, 4.1**

---

### Property 4: Subset Construction Completeness

*For any* NFA, every DFA state produced by subset construction SHALL have exactly one outgoing transition per alphabet symbol (treating unreachable subsets as the dead-state `∅`), satisfying the DFA determinism requirement.

**Validates: Requirements 4.2, 4.3**

---

### Property 5: Minimized DFA Language Equivalence

*For any* DFA, the minimized DFA produced by table-filling SHALL accept exactly the same strings as the original DFA.

**Validates: Requirements 5.4, 5.5**

---

### Property 6: Minimization Idempotence

*For any* DFA D, minimizing D and then minimizing the result SHALL produce the same automaton as minimizing D once (i.e., minimization is idempotent).

**Validates: Requirements 5.3, 5.4**

---

### Property 7: Thompson's NFA Round-Trip Equivalence

*For any* regular expression, the NFA built by Thompson's construction SHALL accept a string w if and only if w matches the regular expression semantically. Specifically, running `nfa_simulate(regex_to_nfa(regex), w)` SHALL return ACCEPTED iff `w` is in the language of `regex`.

**Validates: Requirements 6.2, 6.4, 6.5, 6.6**

---

### Property 8: Regex→NFA→DFA Language Preservation

*For any* regular expression `r` and any string `w`, converting `r` to an NFA via Thompson's construction and then converting that NFA to a DFA via subset construction SHALL yield a DFA that accepts `w` if and only if the NFA accepts `w`. This property transitively combines Properties 2 and 7 as a pipeline correctness check.

**Validates: Requirements 6.2, 4.2, 4.5**

---

### Property 9: Validation Rejects Invalid Automata

*For any* automaton definition where the start state is not a member of the state set, OR an accept state is not a member of the state set, OR a transition references an unknown state or symbol, THE Simulator SHALL return a non-empty error list and SHALL NOT proceed to simulation or conversion.

**Validates: Requirements 1.2, 1.3, 1.4, 1.5, 10.1-10.5**

---

## Error Handling

| Scenario | HTTP Status | Response Shape |
|---|---|---|
| Missing required field | 400 | `{"message": "..."}` |
| Validation error (bad state/symbol) | 200 | `{"error": "..."}` |
| NFA submitted to minimize endpoint | 200 | `{"error": "Please convert to DFA first"}` |
| Invalid regex syntax | 200 | `{"error": "Parse error at position N: ..."}` |
| Unexpected exception | 200 | `{"error": "Internal error. Please try again."}` |

All responses are `Content-Type: application/json`. Stack traces are never returned to the client.

Flask's `@app.errorhandler(400)` is used for malformed JSON. All algorithm errors are caught within route handlers.

---

## Testing Strategy

### Dual Testing Approach

Two complementary test layers are used:

1. **Unit tests** (pytest) — test specific examples, edge cases, and error conditions for each algorithm and API route.
2. **Property-based tests** (Hypothesis) — verify universal properties across randomly generated automata and strings.

### Unit Test Cases

Each feature requires 5 accept + 5 reject test cases:

**DFA Simulation:**
| # | Automaton | Input | Expected |
|---|---|---|---|
| A1 | Ends in "01" DFA | "01" | ACCEPT |
| A2 | Ends in "01" DFA | "1001" | ACCEPT |
| A3 | Even 0s & 1s | "0011" | ACCEPT |
| A4 | Even 0s & 1s | "00" | ACCEPT |
| A5 | Any DFA | "" (empty) — start is accept | ACCEPT |
| R1 | Ends in "01" DFA | "10" | REJECT |
| R2 | Ends in "01" DFA | "" | REJECT |
| R3 | Even 0s & 1s | "01" | REJECT |
| R4 | Even 0s & 1s | "1" | REJECT |
| R5 | Any DFA | "xyz" (symbol not in alphabet) | REJECT/ERROR |

*(Similar tables for NFA simulation, subset construction outputs, minimization, and Thompson's NFA.)*

### Property-Based Tests (Hypothesis)

Each correctness property maps to one Hypothesis test:

```python
# Feature: dfa-nfa-simulator, Property 1: DFA Simulation Determinism
@given(dfa=st_dfa(), input_string=st.text(alphabet, min_size=0, max_size=20))
@settings(max_examples=200)
def test_dfa_simulation_determinism(dfa, input_string): ...

# Feature: dfa-nfa-simulator, Property 2: NFA Accepts Iff DFA Accepts
@given(nfa=st_nfa(), input_string=st.text(alphabet, min_size=0, max_size=15))
@settings(max_examples=200)
def test_nfa_dfa_language_equivalence(nfa, input_string): ...

# Feature: dfa-nfa-simulator, Property 3: ε-closure Idempotence
@given(nfa=st_nfa(), states=st.frozensets(st.sampled_from(...)))
@settings(max_examples=300)
def test_epsilon_closure_idempotence(nfa, states): ...

# Feature: dfa-nfa-simulator, Property 4: Subset Construction Completeness
@given(nfa=st_nfa())
@settings(max_examples=200)
def test_subset_construction_completeness(nfa): ...

# Feature: dfa-nfa-simulator, Property 5: Minimized DFA Language Equivalence
@given(dfa=st_dfa(), input_string=st.text(alphabet, min_size=0, max_size=15))
@settings(max_examples=200)
def test_minimized_dfa_language_equivalence(dfa, input_string): ...

# Feature: dfa-nfa-simulator, Property 6: Minimization Idempotence
@given(dfa=st_dfa())
@settings(max_examples=200)
def test_minimization_idempotence(dfa): ...

# Feature: dfa-nfa-simulator, Property 7: Thompson's NFA Round-Trip
@given(regex=st_simple_regex(), word=st.text(st.sampled_from("ab"), max_size=10))
@settings(max_examples=200)
def test_thompson_nfa_acceptance(regex, word): ...

# Feature: dfa-nfa-simulator, Property 8: Regex→NFA→DFA Language Preservation
@given(regex=st_simple_regex(), word=st.text(st.sampled_from("ab"), max_size=10))
@settings(max_examples=200)
def test_regex_nfa_dfa_pipeline(regex, word): ...

# Feature: dfa-nfa-simulator, Property 9: Validation Rejects Invalid Automata
@given(defn=st_invalid_automaton_definition())
@settings(max_examples=200)
def test_validation_rejects_invalid(defn): ...
```

Custom strategies (`st_dfa`, `st_nfa`, `st_simple_regex`) generate structurally valid random automata and simple regexes over `{a, b}`.

### Test File Structure

```
tests/
  test_algorithms.py      # Unit + property tests for automata.py, algorithms.py
  test_regex_parser.py    # Unit + property tests for regex_parser.py
  test_validator.py       # Unit tests for validator.py
  test_api.py             # Flask test client integration tests for all endpoints
  strategies.py           # Hypothesis custom strategies (st_dfa, st_nfa, etc.)
```

Run with: `pytest tests/ -v`
