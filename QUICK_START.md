# Quick Start Guide — Automata Lab

## Installation

### 1. Install Python 3.10+
Download from [python.org](https://www.python.org/downloads/)

### 2. Install Dependencies
```bash
cd "d:\TOA pbl\api"
pip install -r requirements.txt
```

This installs:
- **Flask 3.0.3** - Web framework
- **Hypothesis 6.100.0** - Property-based testing
- **Pytest 8.2.2** - Test runner
- **Pytest-Flask 1.3.0** - Flask test support

### 3. Run the App
```bash
cd "d:\TOA pbl\api"
python index.py
```

Then open: **http://localhost:5000**

---

## Project Structure

```
d:\TOA pbl\
├── api/                      # Backend (Flask + algorithms)
│   ├── index.py             # Flask app & API routes
│   ├── automata.py          # Data models
│   ├── algorithms.py        # Core algorithms
│   ├── regex_parser.py      # Thompson's construction
│   ├── validator.py         # Input validation
│   ├── presets.py           # Example automata
│   ├── storage.py           # Persistence layer
│   └── requirements.txt     # Python dependencies
├── templates/               # HTML templates
│   ├── base.html           # Base layout (navbar + two-panel)
│   ├── index.html          # Simulate page
│   ├── convert.html        # NFA→DFA page
│   ├── minimize.html       # Minimization page
│   └── regex.html          # Regex→NFA page
├── static/
│   ├── css/
│   │   └── style.css       # Premium design system
│   └── js/
│       ├── graph.js        # vis.js rendering
│       ├── simulate.js     # Simulation step-through
│       ├── convert.js      # Conversion UI
│       ├── minimize.js     # Minimization UI
│       └── regex.js        # Regex builder UI
├── tests/                  # Property-based tests
│   ├── strategies.py       # Hypothesis generators
│   ├── test_algorithms.py
│   ├── test_regex_parser.py
│   ├── test_validator.py
│   └── test_api.py
├── README.md               # Full documentation
├── QUICK_START.md          # This file
└── vercel.json            # Deployment config
```

---

## Four Core Tools

### 1. **Simulate** (`/`)
- Input an automaton or load a preset
- Step through execution with live highlighting
- Auto-play for presentations
- Supports DFA and NFA with epsilon-transitions

**Example**:
- Preset: "Ends with 01"
- Input: `0101`
- Expected: ✓ ACCEPTED

### 2. **Convert** (`/convert`)
- Transform NFA to DFA using subset construction
- See derivation table showing each DFA state generation
- Compare graphs side-by-side

**Example**:
- Input: NFA for `(a|b)*abb`
- Output: Deterministic DFA + 4-state conversion table

### 3. **Minimize** (`/minimize`)
- Reduce DFA using table-filling algorithm
- View distinguishability matrix
- See equivalence classes

**Example**:
- Preset: "Minimizable" (5 states)
- Output: Minimized to 3 states

### 4. **Regex** (`/regex`)
- Build NFA from regular expression
- Uses Thompson's construction
- Shows state/transition counts

**Example**:
- Input: `(a|b)*abb`
- Output: NFA with 9 states, 12 transitions

---

## Five Preset Automata

| Preset | Type | Purpose |
|--------|------|---------|
| **Ends with 01** | DFA | Accepts strings ending in "01" (3 states) |
| **Ends with ab or ba** | NFA | Accepts strings ending in "ab" or "ba" (with epsilon-transitions) |
| **Even 0s & 1s** | DFA | Accepts strings with even count of each (4 states) |
| **(a\|b)*abb** | NFA | Classic regex example (4 states, no epsilon) |
| **Minimizable** | DFA | Demonstrates minimization (5 → 3 states) |

Load any preset from the dropdown on each page.

---

## API Endpoints

### `/api/simulate` (POST)
```json
{
  "automaton": {
    "states": ["q0", "q1", "q2"],
    "alphabet": ["0", "1"],
    "start_state": "q0",
    "accept_states": ["q2"],
    "is_dfa": true,
    "transitions": [
      {"from": "q0", "symbol": "0", "to": "q1"},
      {"from": "q1", "symbol": "1", "to": "q2"}
    ]
  },
  "input": "01"
}
```

**Response**:
```json
{
  "accepted": true,
  "path": ["q0", "q1", "q2"],
  "steps": [...]
}
```

### `/api/convert/nfa-to-dfa` (POST)
Same automaton schema → returns DFA + conversion table

### `/api/minimize` (POST)
DFA schema → returns minimized DFA + equivalence classes

### `/api/regex-to-nfa` (POST)
```json
{"regex": "(a|b)*abb"}
```

### `/api/presets` (GET)
List all 5 presets with metadata

### `/api/presets/<id>` (GET)
Get specific preset automaton as JSON

---

## Running Tests

```bash
cd "d:\TOA pbl"

# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_algorithms.py -v

# Run with coverage
pytest tests/ -v --cov=api
```

All tests use **Hypothesis** for property-based testing with 200+ examples per property.

---

## Design Philosophy: "Laboratory Workbench"

The UI is built with obsessive attention to:

- **Minimal Visual Noise**: Only essential elements visible
- **Mathematical Rigor**: 8px grid spacing, monospace fonts for code, precise colors
- **Tactile Feedback**: Buttons scale 0.98 on click, focus states have rings, active states highlight in Amber
- **Professional Polish**: Slate/Teal/Amber palette (no generic web blues), subtle borders, glass morphism

### Colors Explained

| Color | Usage |
|-------|-------|
| **Slate-950** | Dark left sidebar (authority, control) |
| **Slate-200** | Light input backgrounds |
| **Teal-600** | Primary actions, active states |
| **Amber-500** | Execution flow highlighting |
| **Green** | ✓ Accepted strings |
| **Red** | ✗ Rejected strings |

### Layout

- **Left Sidebar**: 380px fixed, dark mode, contains all controls
- **Right Panel**: Fluid width, white background, contains vis.js graph
- **Responsive**: Single column on screens < 900px

---

## Common Tasks

### Load a Preset
1. Go to Simulate page (`/`)
2. Click "Load Preset" dropdown
3. Select "Ends with 01"
4. Graph renders automatically
5. Enter input string: `0101`
6. Click "Simulate"

### Create Custom Automaton
1. Enter states: `q0, q1, q2`
2. Enter alphabet: `0, 1`
3. Enter start state: `q0`
4. Enter accept states: `q2`
5. Check "DFA" if deterministic
6. Click "Update Table" to auto-generate transition table
7. Fill in the transition table (e.g., q0 + 0 → q1)
8. Enter input string
9. Click "Simulate"

### Convert NFA to DFA
1. Go to `/convert`
2. Load a preset NFA or enter manually
3. Make sure alphabet includes "eps" if using epsilon-transitions
4. Click "Convert to DFA"
5. View side-by-side graphs + derivation table

### Minimize a DFA
1. Go to `/minimize`
2. Load "Minimizable" preset (demonstrates well)
3. Click "Minimize"
4. View original vs. minimized graphs
5. Inspect distinguishability matrix and equivalence classes

### Test a Regex
1. Go to `/regex`
2. Enter: `(a|b)*abb`
3. Click "Build NFA"
4. View Thompson's NFA graph with state/transition counts

---

## Troubleshooting

### Port 5000 already in use
```bash
# Kill the process using port 5000
# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Then restart:
python index.py
```

### Module import errors
```bash
# Ensure you're in the right directory
cd "d:\TOA pbl\api"

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Tests failing
```bash
# Run with verbose output
pytest tests/ -v -s

# Run single test for debugging
pytest tests/test_algorithms.py::test_dfa_simulation_determinism -v
```

---

## Keyboard Shortcuts (Future)

Not yet implemented, but planned:
- `Space`: Next Step
- `Enter`: Simulate
- `R`: Reset
- `A`: Auto Play
- `C`: Convert (on /convert page)

---

## Next Steps

1. **Navigate to http://localhost:5000**
2. **Load a preset** from the dropdown
3. **Try the four tools**: Simulate, Convert, Minimize, Regex
4. **Run tests**: `pytest tests/ -v`
5. **Read the full README.md** for theory and API details

---

## Support

- See `README.md` for full documentation
- See individual template files for UI structure
- See `api/` modules for algorithm details
- Run tests with `-v -s` flags for debugging

**Happy simulating!** 🤖
