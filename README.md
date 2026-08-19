# Automata Lab: DFA/NFA Visual Simulator

A precision instrument for computer science students. Laboratory-grade visualization and manipulation of finite automata using theory-driven algorithms.

## Overview

**Automata Lab** is a Flask-based web application designed for rigorous study of:
- **DFA/NFA String Simulation**: Step-through visualization of automaton execution
- **Subset Construction**: Real-time NFA-to-DFA conversion with derivation tables
- **DFA Minimization**: Table-filling algorithm with distinguishability visualization
- **Thompson's Construction**: Regex-to-NFA transformation

The interface follows a "laboratory workbench" philosophy: minimal visual noise, mathematical precision, and tactile interaction patterns.

---

## Features

### 1. **Simulation** (`/`)
- Input an automaton definition or select a preset
- Step through string processing with live state highlighting
- Auto-play mode for presentation
- Supports both DFA and NFA (with epsilon-transitions)
- Visual execution path display

### 2. **NFA-to-DFA Conversion** (`/convert`)
- Subset construction algorithm
- Live derivation table showing DFA state generation
- Side-by-side visualization of original NFA and resulting DFA
- Language equivalence guaranteed

### 3. **DFA Minimization** (`/minimize`)
- Table-filling algorithm
- Distinguishability matrix visualization
- Equivalence class grouping
- Detects already-minimal automata

### 4. **Regex-to-NFA** (`/regex`)
- Thompson's construction algorithm
- Support for operators: `|` (union), `*` (Kleene star), `+` (positive closure), `?` (optional), `()` (grouping)
- NFA visualization with state/transition counts

---

## Architecture

### Backend (Pure Python)

```
api/
  ├── automata.py        # Data models: Automaton, SimulationResult, etc.
  ├── algorithms.py      # Core algorithms: epsilon_closure, dfa_simulate, nfa_to_dfa, minimize_dfa
  ├── regex_parser.py    # Thompson's construction: tokenizer, parser, NFA builders
  ├── validator.py       # Input validation: automaton schema, simulation input
  ├── presets.py         # 5 example automata for quick-loading
  └── index.py           # Flask app and API routes
```

### Frontend (Vanilla JS + Vis.js)

```
static/
  ├── css/style.css      # Premium laboratory design system
  ├── js/
  │   ├── graph.js       # vis.js network rendering
  │   ├── simulate.js    # DFA/NFA step-through logic
  │   ├── convert.js     # NFA-to-DFA conversion UI
  │   ├── minimize.js    # Minimization UI
  │   └── regex.js       # Regex-to-NFA UI
```

### Testing (Hypothesis Property-Based)

```
tests/
  ├── strategies.py            # Hypothesis custom generators
  ├── test_algorithms.py       # Core algorithm correctness (8 properties)
  ├── test_regex_parser.py     # Regex parsing & Thompson's construction
  ├── test_validator.py        # Input validation
  └── test_api.py              # Flask endpoint integration tests
```

---

## Installation & Setup

### Prerequisites
- Python 3.10+
- pip

### Steps

1. **Clone and navigate**:
   ```bash
   cd d:\TOA pbl
   ```

2. **Install dependencies**:
   ```bash
   pip install -r api/requirements.txt
   ```

3. **Run the Flask app**:
   ```bash
   cd api
   python index.py
   ```
   Opens at `http://localhost:5000`

4. **Run tests** (optional):
   ```bash
   pytest tests/ -v
   ```

---

## Design Philosophy

### The "Laboratory Workbench" Aesthetic

Every design choice reflects this principle:

- **Minimal Visual Noise**: Only essential information is visible; state is shown through interaction
- **Mathematical Rigor**: Grid-aligned spacing (8px), monospace fonts for state/transition labels, precise color semantics
- **Tactile Feedback**: Buttons scale on click, focus states have subtle rings, active states highlighted in amber
- **Professional Polish**: Premium Slate/Teal/Amber palette (no generic web blues), subtle shadows, glass morphism never muddy

### Color Semantics

| Color | Meaning |
|-------|---------|
| **Slate-950 (Dark)** | Primary panel background, mathematical authority |
| **Slate-200 (Light)** | Secondary surfaces, input backgrounds |
| **Teal-600** | Primary actions, active states, accents |
| **Amber-500** | State change highlight, execution flow |
| **Green (Accepted)** | ✓ String accepted |
| **Red (Rejected)** | ✗ String rejected |

### Layout

- **Left Sidebar (380px)**: Fixed control cockpit in dark mode
- **Right Panel**: White background for graph contrast
- **8px Spacing Grid**: All padding/margins use multiples of 8px
- **Typography**: Tight letter-spacing (-0.02em) for premium feel

---

## API Reference

### Endpoints

#### `POST /api/simulate`
Simulate string processing on an automaton.

**Request**:
```json
{
  "states": ["q0", "q1", "q2"],
  "alphabet": ["0", "1"],
  "start_state": "q0",
  "accept_states": ["q2"],
  "is_dfa": true,
  "transitions": [
    {"from": "q0", "symbol": "0", "to": "q1"},
    {"from": "q1", "symbol": "1", "to": "q2"}
  ],
  "input_string": "01"
}
```

**Response**:
```json
{
  "accepted": true,
  "path": ["q0", "q1", "q2"],
  "step_log": [
    {"state": "q0", "symbol": null, "active_states": ["q0"]},
    {"state": "q1", "symbol": "0", "active_states": ["q1"]},
    {"state": "q2", "symbol": "1", "active_states": ["q2"]}
  ]
}
```

#### `POST /api/convert/nfa-to-dfa`
Convert an NFA to DFA using subset construction.

**Request**: Same automaton schema as `/api/simulate`

**Response**:
```json
{
  "dfa": {
    "states": ["q0", "q1", "q2"],
    "alphabet": ["0", "1"],
    "start_state": "q0",
    "accept_states": ["q2"],
    "is_dfa": true,
    "transitions": [...]
  },
  "table": [
    {"dfa_state": "q0", "nfa_subset": "q0", "a": "q1", "b": "q0"},
    ...
  ]
}
```

#### `POST /api/minimize`
Minimize a DFA using table-filling algorithm.

**Request**: DFA automaton schema

**Response**:
```json
{
  "minimized_dfa": {...},
  "already_minimal": false,
  "equivalence_classes": [["q0", "q1"], ["q2"]],
  "distinguishability_table": {...}
}
```

#### `POST /api/regex-to-nfa`
Convert regex to NFA using Thompson's construction.

**Request**:
```json
{"regex": "a|b*"}
```

**Response**:
```json
{
  "nfa": {
    "states": [...],
    "alphabet": ["a", "b"],
    "start_state": "s0",
    "accept_states": ["s8"],
    "is_dfa": false,
    "transitions": [...]
  },
  "state_count": 9,
  "transition_count": 12
}
```

#### `GET /api/presets`
List all preset automata.

**Response**:
```json
[
  {"id": "ends_01", "name": "Ends with 01", "description": "DFA accepting strings ending in '01'"},
  ...
]
```

#### `GET /api/presets/<preset_id>`
Get a specific preset automaton.

**Response**: Automaton JSON

---

## Correctness Properties (Property-Based Testing)

Implemented using Hypothesis with 200+ examples each:

1. **DFA Simulation Determinism**: Path length = input length + 1, final state determines acceptance
2. **NFA-DFA Language Equivalence**: NFA and converted DFA accept identical strings
3. **Epsilon-Closure Idempotence**: Applying epsilon-closure twice = applying once
4. **Subset Construction Completeness**: Every DFA state has transitions for all symbols
5. **Minimized DFA Language Equivalence**: Original and minimized DFA accept identical strings
6. **Minimization Idempotence**: Minimizing twice = minimizing once
7. **Thompson's NFA Acceptance**: NFA accepts strings matching the regex pattern
8. **Regex-NFA-DFA Pipeline**: Regex → NFA → DFA preserves language

All properties are tagged for traceability and use custom Hypothesis strategies (`tests/strategies.py`).

---

## Presets

Five carefully designed example automata:

| ID | Name | Type | Description |
|----|------|------|-------------|
| `ends_01` | Ends with 01 | DFA | 3 states, accepts strings ending in "01" |
| `ends_ab_ba` | Ends with ab or ba | NFA | With epsilon-transitions, over {a,b} |
| `even_zeros_ones` | Even 0s & 1s | DFA | 4 states, accepts strings with even count of each |
| `abb_nfa` | (a\|b)*abb | NFA | 4 states, no epsilon-transitions |
| `minimizable` | Redundant states | DFA | Demonstrates minimization (5 → 3 states) |

Load via dropdown on the Simulate page.

---

## Keyboard Shortcuts (Future)

- `Space`: Next Step
- `Enter`: Simulate
- `R`: Reset
- `A`: Auto Play

---

## Browser Compatibility

- Chrome/Edge (recommended)
- Firefox
- Safari (tested on 15+)
- Mobile: Responsive (single-column on <900px)

---

## Performance Notes

- All computation is **stateless** and **per-request**
- No database; no session state
- DFA minimization: O(n²) time for n states (practical for ≤50 states)
- NFA simulation: O(n·m) for n states, m input length
- Regex parsing: O(r) for regex length r

Suitable for classroom use with automata up to ~100 states.

---

## Development Roadmap

### Completed (Wave 1-7)
- ✅ Core algorithms (simulate, subset construction, minimization)
- ✅ Thompson's construction regex parser
- ✅ Input validation and error handling
- ✅ Hypothesis test strategies and property tests

### Current (Wave 8-12)
- Presets loading and API
- Flask routes and JSON API
- HTML templates and premium CSS redesign ← **YOU ARE HERE**
- Frontend JavaScript (simulate, convert, minimize, regex pages)
- Full test coverage

### Future Enhancements
- Keyboard shortcuts
- State/transition import/export (JSON, PNG)
- Minimization step-by-step visualization
- LaTeX rendering for formal notation
- Multi-language support

---

## FAQ

**Q: Can I export automata as JSON?**  
A: Not yet, but the API already returns JSON. Copy from DevTools Network tab and save.

**Q: What's the maximum automaton size?**  
A: Practical limit ~100 states. Minimization is O(n²), so large automata may take a few seconds.

**Q: Why no database?**  
A: By design! Stateless architecture means no deployment overhead, perfect for educational use.

**Q: Can I use epsilon (ε) transitions in DFA?**  
A: No; DFA mode requires deterministic transitions. Convert NFA-to-DFA first.

**Q: How accurate is the Thompson construction?**  
A: Mathematically precise. Tested against Python's `re` module for semantic equivalence.

---

## Contributing

Issues and PRs welcome. Testing is mandatory—add a property test for any new algorithm.

## License

Educational use. See LICENSE file.

## Citation

If you use this in academic work:

```
@software{automata_lab_2024,
  title={Automata Lab: Visual Simulator for Finite Automata},
  author={TOA Project},
  year={2024},
  url={https://github.com/...}
}
```

---

## Contact & Support

For questions about the tool, theory, or bugs:
- Open an issue on the repository
- Lab tutors available during office hours

**Last Updated**: August 2024  
**Status**: Stable (MVP complete)
