# Code Examples — Automata Lab Implementation Reference

Quick reference for implementing the remaining JavaScript and understanding the design patterns used.

---

## CSS Design System Patterns

### 1. Using Color Variables
```css
/* GOOD ✅ - Uses the design system */
.button-primary {
  background: var(--teal-600);
  color: #FFFFFF;
  border: 1px solid var(--teal-600);
}

.button-primary:hover {
  background: var(--teal-500);
}

/* BAD ❌ - Ignores the system */
.button {
  background: #0d6efd;  /* Bootstrap blue - not in our palette */
  border: 1px solid #dee2e6;
}
```

### 2. Using Spacing Grid
```css
/* GOOD ✅ - Multiples of 8px */
.form-group {
  margin-bottom: var(--sp-12);  /* 24px, 3 units */
}

.form-label {
  margin-bottom: var(--sp-4);   /* 8px, 1 unit */
}

.button-row {
  gap: var(--sp-6);             /* 12px, 1.5 units */
}

/* BAD ❌ - Random values */
.form-group {
  margin-bottom: 15px;  /* Not on grid */
}

.button-row {
  gap: 7px;  /* Not on grid */
}
```

### 3. Micro-interactions
```css
/* GOOD ✅ - Smooth, professional */
.button {
  transition: all 0.2s ease;
}

.button:active {
  transform: scale(0.98);  /* Physical click feedback */
}

.input:focus {
  border-color: var(--teal-600);
  box-shadow: 0 0 0 3px rgba(13, 148, 136, 0.1);
  outline: none;
}

/* BAD ❌ - Jarring or nonexistent */
.button:active {
  transform: scale(0.8);  /* Too extreme */
}

.input:focus {
  outline: 3px solid blue;  /* Generic, harsh */
}
```

---

## HTML Pattern: Two-Panel Layout

### Base Structure
```html
<!DOCTYPE html>
<html>
<head>
  <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
  <!-- Navbar -->
  <nav class="navbar">
    <a class="navbar-brand">Logo</a>
    <div style="display: flex; gap: 8px;">
      <a class="nav-link active">Tool 1</a>
      <a class="nav-link">Tool 2</a>
    </div>
  </nav>

  <!-- Main layout -->
  <div class="sim-layout">
    <!-- LEFT: Dark sidebar with controls -->
    <div class="left-panel">
      <h2 style="color: #FFFFFF; margin: 0 0 1.5rem 0;">Page Title</h2>
      
      <div class="form-section-title">Section 1</div>
      <div class="form-group">
        <label for="field1">Label</label>
        <input id="field1" type="text" class="form-control">
      </div>

      <div class="form-section-title">Section 2</div>
      <div class="form-group">
        <button id="action-btn" class="btn btn-primary" style="width: 100%;">
          Action
        </button>
      </div>
    </div>

    <!-- RIGHT: Light panel with graph -->
    <div class="right-panel">
      <h2 style="font-size: 1.25rem; margin: 0 0 1.5rem 0;">Graph Area</h2>
      <div id="graph" class="graph-container"></div>
      <div id="result" style="display: none;"></div>
    </div>
  </div>
</body>
</html>
```

### Key Elements

#### Form Section
```html
<div class="form-section-title">Automaton Definition</div>
<div class="form-group">
  <label for="states">States</label>
  <input id="states" type="text" class="form-control" placeholder="q0, q1, q2">
</div>
```

#### Button Row
```html
<div class="step-controls">
  <button class="btn btn-secondary btn-sm">Step 1</button>
  <button class="btn btn-secondary btn-sm">Step 2</button>
</div>
```

#### Result Banner
```html
<div id="result" class="result-banner result-accepted" style="display: none;">
  ✓ ACCEPTED
</div>
```

#### Path Display
```html
<div id="path-display-container" style="display: none;">
  <p style="font-size: 0.875rem; font-weight: 600; color: var(--slate-700);">
    Execution Path
  </p>
  <div id="path-display" class="path-display">
    <!-- .path-badge elements inserted here -->
  </div>
</div>
```

---

## JavaScript Patterns

### 1. Fetching Data from API
```javascript
// GET preset list
async function loadPresets() {
  try {
    const response = await fetch('/api/presets');
    const data = await response.json();
    const select = document.getElementById('preset-select');
    
    data.presets.forEach(preset => {
      const option = document.createElement('option');
      option.value = preset.id;
      option.textContent = preset.name;
      select.appendChild(option);
    });
  } catch (error) {
    console.error('Failed to load presets:', error);
  }
}

// GET specific preset
async function loadPreset(presetId) {
  try {
    const response = await fetch(`/api/presets/${presetId}`);
    const automaton = await response.json();
    
    // Populate form
    document.getElementById('states').value = 
      Array.from(automaton.states).join(', ');
    document.getElementById('alphabet').value = 
      Array.from(automaton.alphabet).join(', ');
    
    // Render graph
    buildVisNetwork('graph', automaton);
  } catch (error) {
    console.error('Failed to load preset:', error);
  }
}
```

### 2. Parsing Form Input
```javascript
function getAutomatonFromForm() {
  const states = document.getElementById('states').value
    .split(',')
    .map(s => s.trim())
    .filter(s => s);
  
  const alphabet = document.getElementById('alphabet').value
    .split(',')
    .map(s => s.trim())
    .filter(s => s);
  
  return {
    states,
    alphabet,
    start_state: document.getElementById('start-state').value.trim(),
    accept_states: document.getElementById('accept-states').value
      .split(',')
      .map(s => s.trim())
      .filter(s => s),
    is_dfa: document.getElementById('is-dfa').checked,
    transitions: getTransitionsFromTable()  // See below
  };
}
```

### 3. Generating Transition Table HTML
```javascript
function generateTransitionTable(states, alphabet) {
  const table = document.createElement('table');
  
  // Header
  const header = table.insertRow();
  header.insertCell().textContent = 'From';
  alphabet.forEach(sym => {
    header.insertCell().textContent = sym;
  });
  
  // Rows (one per state)
  states.forEach(state => {
    const row = table.insertRow();
    
    // State name cell
    const stateCell = row.insertCell();
    stateCell.textContent = state;
    stateCell.style.fontWeight = '600';
    
    // Transition cells
    alphabet.forEach(sym => {
      const cell = row.insertCell();
      const input = document.createElement('input');
      input.type = 'text';
      input.placeholder = '→';
      input.className = 'transition-input';
      input.dataset.from = state;
      input.dataset.symbol = sym;
      cell.appendChild(input);
    });
  });
  
  return table;
}
```

### 4. Calling API with Automaton
```javascript
// Simulate
async function simulate() {
  const automaton = getAutomatonFromForm();
  const inputString = document.getElementById('input-string').value;
  
  try {
    const response = await fetch('/api/simulate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        automaton: automaton,
        input: inputString
      })
    });
    
    const result = await response.json();
    
    if (result.error) {
      showError(result.error);
      return;
    }
    
    // Store for step-through
    window.simulationSteps = result.steps;
    window.currentStep = 0;
    
    renderResult(result);
    enableStepControls(true);
    
  } catch (error) {
    showError('Network error: ' + error.message);
  }
}

// Convert NFA to DFA
async function convert() {
  const automaton = getAutomatonFromForm();
  
  try {
    const response = await fetch('/api/convert/nfa-to-dfa', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ automaton: automaton })
    });
    
    const result = await response.json();
    
    if (result.error) {
      showError(result.error);
      return;
    }
    
    // Render both graphs
    buildVisNetwork('nfa-graph', automaton);
    buildVisNetwork('dfa-graph', result.dfa);
    
    renderSubsetTable(result.table);
    
  } catch (error) {
    showError('Network error: ' + error.message);
  }
}
```

### 5. Step-Through Logic
```javascript
function nextStep() {
  const steps = window.simulationSteps || [];
  const currentStep = window.currentStep || 0;
  
  if (currentStep >= steps.length) {
    return;  // Already at end
  }
  
  const step = steps[currentStep];
  
  // Highlight current states
  highlightStates(window.network, step.next_states, var(--amber-500));
  
  // Update display
  const stepInfo = document.getElementById('step-info');
  stepInfo.style.display = 'block';
  stepInfo.innerHTML = `
    Step ${currentStep + 1}: 
    Read '${step.symbol}' → 
    States: ${step.next_states.join(', ')}
  `;
  
  // Update path display
  updatePathDisplay(step.next_states, true);
  
  // Advance counter
  window.currentStep = currentStep + 1;
  
  // Disable if at end
  if (window.currentStep >= steps.length) {
    document.getElementById('step-btn').disabled = true;
  }
}

function autoPlay() {
  let step = 0;
  const steps = window.simulationSteps || [];
  
  const interval = setInterval(() => {
    if (step >= steps.length) {
      clearInterval(interval);
      showResult(window.lastResult);
      return;
    }
    
    nextStep();
    step++;
  }, 300);  // 300ms per step
}

function reset() {
  clearHighlights(window.network);
  window.currentStep = 0;
  document.getElementById('step-info').style.display = 'none';
  document.getElementById('result').style.display = 'none';
  document.getElementById('path-display-container').style.display = 'none';
  enableStepControls(false);
}
```

### 6. Error Display
```javascript
function showError(message) {
  const errorDiv = document.getElementById('error-msg');
  errorDiv.textContent = message;
  errorDiv.style.display = 'block';
  
  // Auto-hide after 5 seconds
  setTimeout(() => {
    errorDiv.style.display = 'none';
  }, 5000);
}

// HTML:
// <div id="error-msg" class="error-msg" style="display: none;"></div>
```

### 7. Rendering Results
```javascript
function renderResult(simulationResult) {
  const resultDiv = document.getElementById('result');
  
  if (simulationResult.accepted) {
    resultDiv.className = 'result-banner result-accepted';
    resultDiv.innerHTML = '✓ ACCEPTED';
  } else {
    resultDiv.className = 'result-banner result-rejected';
    resultDiv.innerHTML = '✗ REJECTED';
  }
  
  resultDiv.style.display = 'block';
  
  // Update path display
  const pathDisplay = document.getElementById('path-display');
  pathDisplay.innerHTML = '';
  
  simulationResult.path.forEach((state, idx) => {
    const badge = document.createElement('div');
    badge.className = 'path-badge';
    badge.textContent = state;
    pathDisplay.appendChild(badge);
  });
  
  document.getElementById('path-display-container').style.display = 'block';
  
  // Store for step-through
  window.lastResult = simulationResult;
}
```

### 8. Event Listener Setup
```javascript
document.addEventListener('DOMContentLoaded', function() {
  // Load presets on page load
  loadPresets();
  
  // Preset selection
  document.getElementById('preset-select').addEventListener('change', (e) => {
    if (e.target.value) {
      loadPreset(e.target.value);
    }
  });
  
  // Update transition table
  document.getElementById('build-table-btn').addEventListener('click', () => {
    const states = document.getElementById('states').value
      .split(',').map(s => s.trim()).filter(s => s);
    const alphabet = document.getElementById('alphabet').value
      .split(',').map(s => s.trim()).filter(s => s);
    
    const table = generateTransitionTable(states, alphabet);
    document.getElementById('transition-table').innerHTML = '';
    document.getElementById('transition-table').appendChild(table);
  });
  
  // Simulate button
  document.getElementById('simulate-btn').addEventListener('click', simulate);
  
  // Step controls
  document.getElementById('step-btn').addEventListener('click', nextStep);
  document.getElementById('auto-btn').addEventListener('click', autoPlay);
  document.getElementById('reset-btn').addEventListener('click', reset);
});
```

---

## Rendering Tables

### Subset Construction Table (Convert)
```javascript
function renderSubsetTable(table) {
  const container = document.getElementById('subset-table');
  
  const htmlTable = document.createElement('table');
  htmlTable.className = 'algo-table';
  
  // Header
  const header = htmlTable.insertRow();
  header.insertCell().textContent = 'DFA State';
  header.insertCell().textContent = 'NFA Subset';
  
  // Alphabet headers
  const firstRow = table[0];
  const alphabet = Object.keys(firstRow.transitions).sort();
  alphabet.forEach(sym => {
    header.insertCell().textContent = sym;
  });
  
  // Data rows
  table.forEach(row => {
    const tr = htmlTable.insertRow();
    tr.insertCell().textContent = row.dfa_state;
    tr.insertCell().textContent = '{' + row.nfa_subset.join(', ') + '}';
    
    alphabet.forEach(sym => {
      tr.insertCell().textContent = row.transitions[sym] || '—';
    });
  });
  
  container.innerHTML = '';
  container.appendChild(htmlTable);
  document.getElementById('subset-table-placeholder').style.display = 'none';
}
```

### Distinguishability Matrix (Minimize)
```javascript
function renderDistinguishabilityTable(table, states) {
  const container = document.getElementById('dist-table');
  
  const htmlTable = document.createElement('table');
  htmlTable.className = 'algo-table dist-table';
  
  // Header
  const header = htmlTable.insertRow();
  header.insertCell().textContent = '';  // Corner cell
  states.forEach(s => {
    header.insertCell().textContent = s;
  });
  
  // Matrix rows
  states.forEach((p, i) => {
    const tr = htmlTable.insertRow();
    tr.insertCell().textContent = p;
    
    states.forEach((q, j) => {
      if (i >= j) {
        // Skip lower triangle
        tr.insertCell().textContent = '';
        return;
      }
      
      const pair = [p, q].sort().join(',');
      const marked = table[pair] || false;
      
      const cell = tr.insertCell();
      cell.className = marked ? 'marked' : 'unmarked';
      cell.textContent = marked ? '✗' : '✓';
    });
  });
  
  container.innerHTML = '';
  container.appendChild(htmlTable);
}
```

---

## Common Patterns

### Pattern: API Call with Error Handling
```javascript
async function apiCall(endpoint, method = 'GET', body = null) {
  try {
    const options = {
      method,
      headers: { 'Content-Type': 'application/json' }
    };
    
    if (body) {
      options.body = JSON.stringify(body);
    }
    
    const response = await fetch(endpoint, options);
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || 'Request failed');
    }
    
    return data;
  } catch (error) {
    console.error(`API error: ${error.message}`);
    throw error;
  }
}
```

### Pattern: Debounced Input Handling
```javascript
function debounce(func, delay) {
  let timeout;
  return function() {
    clearTimeout(timeout);
    timeout = setTimeout(func, delay);
  };
}

// Usage: Re-render graph when input changes
document.getElementById('states').addEventListener(
  'input',
  debounce(() => {
    const automaton = getAutomatonFromForm();
    buildVisNetwork('graph', automaton);
  }, 500)  // Wait 500ms after user stops typing
);
```

---

## Testing Patterns

### Test API Endpoint
```javascript
// In browser console:
const testAutomaton = {
  states: ["q0", "q1"],
  alphabet: ["a"],
  start_state: "q0",
  accept_states: ["q1"],
  is_dfa: true,
  transitions: [
    {from: "q0", symbol: "a", to: "q1"}
  ]
};

fetch('/api/simulate', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ automaton: testAutomaton, input: 'a' })
})
.then(r => r.json())
.then(d => console.log(d));
```

---

## CSS Class Quick Reference

```css
/* Containers */
.sim-layout              /* Two-panel grid */
.left-panel              /* Dark sidebar */
.right-panel             /* Light main area */

/* Components */
.form-group              /* Form field wrapper */
.form-control            /* Input/select element */
.form-check-input        /* Checkbox */
.form-section-title      /* Section header */

.btn                     /* Base button */
.btn-primary             /* Teal button */
.btn-secondary           /* Gray button */
.btn-sm                  /* Small button */

.graph-container         /* Graph wrapper */
.graph-container-sm      /* Smaller graph */

.result-banner           /* Result display */
.result-accepted         /* Green banner */
.result-rejected         /* Red banner */

.path-badge              /* State display */
.path-badge.active       /* Highlighted state */

.step-info               /* Step information */
.step-controls           /* Button group */

.error-msg               /* Error display */
.success-msg             /* Success display */

/* Tables */
.algo-table              /* Algorithm output table */
.dist-table              /* Distinguishability table */
.transition-table-wrapper /* Transition table */
```

---

## Quick Tips

1. **Always use CSS variables**: `var(--teal-600)` not hardcoded colors
2. **Use 8px grid**: `var(--sp-8)` not random `10px`
3. **Disable buttons when inactive**: `button.disabled = true`
4. **Clear error messages on retry**: `errorDiv.style.display = 'none'`
5. **Show loading state**: Consider adding spinner during API calls
6. **Test API in console first**: Before wiring to UI
7. **Use try/catch for async**: Always handle errors
8. **Store state in `window.` temporarily**: For step-through logic

---

This reference should cover 90% of implementation patterns needed. Refer back to existing code (`graph.js`) for patterns already established.
