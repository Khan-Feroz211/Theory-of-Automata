# Implementation Checklist — Automata Lab

Use this checklist to track progress on remaining work.

---

## Backend ✅ (100% Complete)

### Algorithms & Core Logic
- [x] Epsilon-closure
- [x] NFA simulation
- [x] DFA simulation
- [x] Subset construction (NFA→DFA)
- [x] DFA minimization (table-filling)
- [x] Thompson's construction (regex→NFA)

### Input Validation
- [x] Automaton schema validation
- [x] Simulation input validation
- [x] Error messages

### Data Models
- [x] Automaton dataclass
- [x] SimulationResult dataclass
- [x] ConversionResult dataclass
- [x] MinimizationResult dataclass
- [x] RegexNFAResult dataclass
- [x] Serialization (to_dict)
- [x] Deserialization (from_dict)

### API Routes
- [x] `POST /api/simulate`
- [x] `POST /api/convert/nfa-to-dfa`
- [x] `POST /api/minimize`
- [x] `POST /api/regex-to-nfa`
- [x] `GET /api/presets`
- [x] `GET /api/presets/<id>`
- [x] Error handling (400, 404)

### Presets
- [x] Ends with 01 (DFA)
- [x] Ends with ab or ba (NFA)
- [x] Even 0s & 1s (DFA)
- [x] (a|b)*abb (NFA)
- [x] Minimizable (DFA)

### Testing
- [x] Property-based tests (Hypothesis)
- [x] Algorithm tests
- [x] Validator tests
- [x] Regex parser tests
- [x] API integration tests

---

## Frontend HTML/CSS ✅ (100% Complete)

### Templates
- [x] base.html (navbar + layout)
- [x] index.html (Simulate page)
- [x] convert.html (Convert page)
- [x] minimize.html (Minimize page)
- [x] regex.html (Regex page)

### CSS Design System
- [x] Color variables (Slate/Teal/Amber/Green/Red)
- [x] Spacing grid (8px multiples)
- [x] Typography (fonts, weights, sizing)
- [x] Navbar styling
- [x] Two-panel layout
- [x] Form styling
- [x] Button styling
- [x] Graph containers
- [x] Result banners
- [x] Path displays
- [x] Table styling
- [x] Error/success messages
- [x] Responsive breakpoints
- [x] Scrollbar styling
- [x] Animations/transitions
- [x] Micro-interactions

### Layout & Structure
- [x] Navbar with navigation
- [x] Dark sidebar (380px fixed)
- [x] Light main panel (fluid)
- [x] Form sections with grouping
- [x] Graph containers positioned
- [x] Result areas ready
- [x] Responsive (<900px single column)

---

## Frontend JavaScript ⏳ (Structure Ready, Logic Needed)

### Page: Simulate (index.html)
**File**: `static/js/simulate.js`

#### Load Presets
- [ ] Load preset dropdown on page load
  - [ ] GET `/api/presets`
  - [ ] Populate select options
- [ ] Preset selection handler
  - [ ] GET `/api/presets/<id>`
  - [ ] Populate form fields with preset data
  - [ ] Render graph

#### Manual Input
- [ ] Parse form inputs (states, alphabet, etc.)
- [ ] Validate inputs (non-empty, no duplicates)
- [ ] Error display below form fields

#### Transition Table
- [ ] "Update Table" button handler
  - [ ] Generate table rows/columns
  - [ ] Create input elements for transitions
  - [ ] Store transitions for serialization
- [ ] NFA vs DFA mode
  - [ ] DFA: Single-value cells
  - [ ] NFA: Multi-value cells (comma-separated)

#### Simulation
- [ ] "Simulate" button handler
  - [ ] Serialize automaton from form + table
  - [ ] POST `/api/simulate`
  - [ ] Display result (accepted/rejected)
  - [ ] Show execution path as badges
  - [ ] Enable step controls
- [ ] Error handling
  - [ ] Display validation errors
  - [ ] Display network errors

#### Step-Through
- [ ] "Next Step" button
  - [ ] Highlight current state(s)
  - [ ] Update step counter
  - [ ] Display symbol being read
  - [ ] Show current active state set
  - [ ] Disable when finished
- [ ] "Auto Play" button
  - [ ] Cycle through all steps
  - [ ] 300ms delay between steps
  - [ ] Show final result
- [ ] "Reset" button
  - [ ] Clear highlights
  - [ ] Reset counter
  - [ ] Hide results
  - [ ] Disable step controls

#### Graph Visualization
- [ ] Call `buildVisNetwork('graph', automaton)` on preset load
- [ ] Re-render on form change (debounced)
- [ ] Highlight states during simulation
- [ ] Clear highlights on reset

---

### Page: Convert (convert.html)
**File**: `static/js/convert.js`

#### Load Presets
- [ ] Load preset dropdown (NFA presets only)
- [ ] Populate form on selection
- [ ] Render NFA graph

#### Manual Input
- [ ] Parse form inputs
- [ ] Validate NFA definition
- [ ] Support epsilon (eps) in alphabet

#### Conversion
- [ ] "Convert to DFA" button
  - [ ] POST `/api/convert/nfa-to-dfa`
  - [ ] Render NFA graph (left)
  - [ ] Render DFA graph (right)
  - [ ] Generate subset construction table
  - [ ] Show conversion summary

#### Subset Construction Table
- [ ] Header row (DFA State, NFA Subset, each alphabet symbol)
- [ ] Data rows
  - [ ] DFA state name
  - [ ] NFA subset as {q0, q1, ...}
  - [ ] Target DFA state for each symbol
- [ ] Styling with algo-table class

#### Side-by-Side Graphs
- [ ] NFA on left with label
- [ ] DFA on right with label
- [ ] Both fully functional
- [ ] Same graph rendering as simulate.js

---

### Page: Minimize (minimize.html)
**File**: `static/js/minimize.js`

#### Load Presets
- [ ] Load preset dropdown (DFA presets)
- [ ] Populate form on selection
- [ ] Render original DFA graph

#### Manual Input
- [ ] Parse DFA from form
- [ ] Validate (must be DFA, not NFA)
- [ ] Show error if NFA

#### Minimization
- [ ] "Minimize" button
  - [ ] POST `/api/minimize`
  - [ ] Check for "already_minimal" flag
  - [ ] Render original DFA (left)
  - [ ] Render minimized DFA (right)
  - [ ] Generate distinguishability matrix
  - [ ] Display equivalence classes
  - [ ] Show reduction summary

#### Distinguishability Matrix
- [ ] Triangular table (upper triangle only)
- [ ] State pairs as rows
- [ ] Marked (✗) vs unmarked (✓)
- [ ] Color coding (red=marked, green=unmarked)

#### Equivalence Classes
- [ ] Display as list
- [ ] Format: {q0, q1}, {q2}, etc.
- [ ] Show reduction: "5 states → 3 states"
- [ ] Handle "already minimal" case

---

### Page: Regex (regex.html)
**File**: `static/js/regex.js`

#### Regex Input
- [ ] Input validation
  - [ ] Check for unclosed parentheses
  - [ ] Check for valid operators
  - [ ] Error display below input
- [ ] Supported operators: `|`, `*`, `+`, `?`, `()`, `eps`

#### Build NFA
- [ ] "Build NFA" button
  - [ ] POST `/api/regex-to-nfa`
  - [ ] Check for error in response
  - [ ] Display parse errors
- [ ] Render Thompson's NFA
  - [ ] Use `buildVisNetwork('regex-graph', nfa)`
  - [ ] Show states as circles
  - [ ] Show transitions as arrows
  - [ ] Start state with arrow
  - [ ] Accept state as double-circle

#### Statistics
- [ ] Display state count
- [ ] Display transition count
- [ ] Update after each build

#### Error Handling
- [ ] Display parse errors inline
- [ ] Clear errors on retry
- [ ] Suggest fixes if possible

---

## Common Tasks (All Pages)

### Utilities Needed
- [ ] `getAutomatonFromForm()` - Parse form into Automaton object
- [ ] `getTransitionsFromTable()` - Extract transitions from HTML table
- [ ] `parseStringInput(str)` - Parse comma-separated values
- [ ] `showError(message)` - Display error message
- [ ] `showSuccess(message)` - Display success message
- [ ] `debounce(func, delay)` - Debounce function calls

### Form Handling (All Pages)
- [ ] Populate dropdown selects
- [ ] Parse text inputs
- [ ] Validate transitions table
- [ ] Serialize to JSON
- [ ] Handle empty/null values

### Error Handling (All Pages)
- [ ] Network errors (show message)
- [ ] Validation errors (highlight field)
- [ ] API errors (show error message)
- [ ] Empty inputs (disable button)

### State Management (Simulate Page)
- [ ] Store `window.simulationSteps`
- [ ] Store `window.currentStep`
- [ ] Store `window.network` (vis.js instance)
- [ ] Store `window.lastResult`

---

## Testing Checklist

### Manual Testing
- [ ] Load Simulate page
  - [ ] Load each preset
  - [ ] Manual input works
  - [ ] Simulate button works
  - [ ] Step-through works (Next, Auto, Reset)
  - [ ] Error handling works (invalid input)

- [ ] Load Convert page
  - [ ] Load NFA preset
  - [ ] Convert button works
  - [ ] Both graphs render
  - [ ] Table displays correctly

- [ ] Load Minimize page
  - [ ] Load DFA preset (minimizable)
  - [ ] Minimize button works
  - [ ] Graphs render
  - [ ] Matrix displays
  - [ ] Equivalence classes show correctly

- [ ] Load Regex page
  - [ ] Input validation works
  - [ ] Build NFA button works
  - [ ] Graph renders
  - [ ] Stats display

### Browser Testing
- [ ] Chrome/Edge
- [ ] Firefox
- [ ] Safari
- [ ] Mobile (phone/tablet)
- [ ] Responsive (<900px)

### Accessibility Testing
- [ ] Keyboard navigation (Tab through form)
- [ ] Focus indicators visible
- [ ] Color contrast sufficient
- [ ] Labels associated with inputs
- [ ] Error messages readable

---

## Performance Checklist

### Optimization
- [ ] No unnecessary API calls
- [ ] Debounce input handlers
- [ ] Lazy load presets
- [ ] Efficient vis.js rendering
- [ ] Clear old network instances

### Metrics
- [ ] Page load time < 2s
- [ ] API response time < 500ms
- [ ] Graph render time < 1s
- [ ] Smooth animations (60 fps)

---

## Deployment Checklist

### Before Deploy
- [ ] All tests pass
- [ ] No console errors
- [ ] All 4 pages functional
- [ ] All 5 presets work
- [ ] Responsive on mobile
- [ ] Error handling tested

### Deploy Steps
- [ ] `git add .`
- [ ] `git commit -m "Complete frontend implementation"`
- [ ] `git push`
- [ ] Verify on Vercel

---

## Documentation Checklist

### Already Complete ✅
- [x] README.md - Full documentation
- [x] QUICK_START.md - Installation & usage
- [x] IMPLEMENTATION_STATUS.md - Progress tracking
- [x] DESIGN_PHILOSOPHY.md - Design rationale
- [x] CODE_EXAMPLES.md - Code reference
- [x] SESSION_SUMMARY.md - Session recap
- [x] This checklist

### Code Comments
- [ ] Add comments to simulate.js
- [ ] Add comments to convert.js
- [ ] Add comments to minimize.js
- [ ] Add comments to regex.js

---

## Final Review Checklist

- [ ] All JavaScript implemented
- [ ] All tests passing
- [ ] All presets working
- [ ] All pages responsive
- [ ] All accessibility standards met
- [ ] All documentation complete
- [ ] Code comments added
- [ ] No console errors
- [ ] Performance optimized
- [ ] Ready for production

---

## Time Estimate

| Task | Hours |
|------|-------|
| `simulate.js` | 2-3 |
| `convert.js` | 2-3 |
| `minimize.js` | 2-3 |
| `regex.js` | 1-2 |
| Testing | 2-3 |
| **Total** | **9-14** |

---

## Success Criteria

- [x] Backend: All algorithms working ✅
- [x] API: All endpoints functional ✅
- [x] CSS: Premium design applied ✅
- [ ] JavaScript: All interactivity implemented ⏳
- [ ] Testing: Manual verification complete ⏳
- [ ] Deployment: Live and working ⏳

**Current Status**: 70% complete (backend + UI framework done, frontend JS in progress)

---

## Notes

- Start with `simulate.js` (most complex, teaches patterns for others)
- Reference `static/js/graph.js` for patterns already established
- Test API calls in browser console first
- Use CSS variables, never hardcoded colors
- Follow 8px grid for all spacing
- Check accessibility (keyboard, contrast, labels)

Good luck! 🚀
