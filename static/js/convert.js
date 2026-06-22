// convert.js — NFA→DFA conversion page logic

let nfaNet = null, dfaNet = null;
let convertedDFA = null;   // stored so the test-string feature can use it

// ---------------------------------------------------------------------------
// Form helpers
// ---------------------------------------------------------------------------

function convCollectAutomaton() {
  const states   = document.getElementById("conv-states").value.split(",").map(s => s.trim()).filter(Boolean);
  const alphabet = document.getElementById("conv-alphabet").value.split(",").map(s => s.trim()).filter(Boolean);
  const startState   = document.getElementById("conv-start-state").value.trim();
  const acceptStates = document.getElementById("conv-accept-states").value.split(",").map(s => s.trim()).filter(Boolean);

  // NFA: always is_dfa = false for this page
  const transitions = {};
  states.forEach(s => { transitions[s] = {}; });
  document.querySelectorAll(".conv-trans-input").forEach(input => {
    const state  = input.dataset.state;
    const symbol = input.dataset.symbol;
    const val    = input.value.trim();
    if (!val) return;
    // Split on commas → NFA target list
    transitions[state][symbol] = val.split(",").map(s => s.trim()).filter(Boolean);
  });

  return {
    states,
    alphabet,
    transitions,
    start_state:   startState,
    accept_states: acceptStates,
    is_dfa: false,   // always NFA on this page
  };
}

function convBuildTransitionTable(transitions, states, alphabet) {
  const container = document.getElementById("conv-transition-table");
  if (!container) return;

  if (!states.length || !alphabet.length) {
    container.innerHTML = "<p class='text-muted small mt-1'>Enter states and alphabet, then click Generate.</p>";
    return;
  }

  let html = '<div class="transition-table-wrapper"><table class="table table-sm table-bordered mb-0">';
  html += '<thead><tr><th>δ</th>';
  alphabet.forEach(sym => {
    html += `<th class="text-center">${sym === "eps" ? "ε" : sym}</th>`;
  });
  html += '</tr></thead><tbody>';

  states.forEach(state => {
    html += `<tr><td class="fw-bold text-nowrap">${state}</td>`;
    alphabet.forEach(sym => {
      let val = "";
      if (transitions && transitions[state] && transitions[state][sym] !== undefined) {
        const t = transitions[state][sym];
        val = Array.isArray(t) ? t.join(", ") : t;
      }
      html += `<td><input type="text" class="conv-trans-input"
                   data-state="${state}" data-symbol="${sym}"
                   value="${val}" placeholder="q?,…"></td>`;
    });
    html += '</tr>';
  });

  html += '</tbody></table></div>';
  container.innerHTML = html;
}

// ---------------------------------------------------------------------------
// Convert
// ---------------------------------------------------------------------------

async function onConvert() {
  const automaton = convCollectAutomaton();
  const errorDiv  = document.getElementById("conv-error");
  if (errorDiv) errorDiv.innerHTML = "";

  // Clear previous results
  clearGraphContainer("nfa-graph", "Define an NFA and click Convert");
  clearGraphContainer("dfa-graph", "DFA will appear here");
  document.getElementById("subset-table").innerHTML = "";
  document.getElementById("subset-table-placeholder").style.display = "block";
  document.getElementById("conv-summary").innerHTML = "";
  document.getElementById("conv-test-panel").classList.add("d-none");
  document.getElementById("conv-test-result").innerHTML = "";
  convertedDFA = null;

  try {
    const resp = await fetch("/api/convert/nfa-to-dfa", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ automaton }),
    });
    const data = await resp.json();

    if (data.error) {
      if (errorDiv) errorDiv.innerHTML =
        `<div class="alert alert-danger alert-sm py-1 px-2 small">${data.error}</div>`;
      return;
    }

    convertedDFA = data.dfa;

    // Render both graphs
    const r1 = buildVisNetwork("nfa-graph", automaton);
    if (r1) nfaNet = r1.network;

    const r2 = buildVisNetwork("dfa-graph", data.dfa);
    if (r2) dfaNet = r2.network;

    // Summary banner
    const nfaStates = automaton.states.length;
    const dfaStates = data.dfa.states.length;
    document.getElementById("conv-summary").innerHTML = `
      <div class="alert alert-success py-2 px-3 small mb-0">
        ✅ Conversion complete — NFA had <strong>${nfaStates}</strong> state(s),
        equivalent DFA has <strong>${dfaStates}</strong> state(s).
        Accept states: <strong>${[...data.dfa.accept_states].sort().join(", ") || "none"}</strong>.
      </div>`;

    // Show subset construction table
    renderSubsetTable(data.table, data.dfa.alphabet);
    document.getElementById("subset-table-placeholder").style.display = "none";

    // Reveal test-string panel
    document.getElementById("conv-test-panel").classList.remove("d-none");

  } catch (e) {
    if (errorDiv) errorDiv.innerHTML =
      `<div class="alert alert-danger alert-sm py-1 px-2 small">Request failed. Is the server running?</div>`;
  }
}

// ---------------------------------------------------------------------------
// Subset construction table
// ---------------------------------------------------------------------------

function renderSubsetTable(table, alphabet) {
  const container = document.getElementById("subset-table");
  if (!container || !table || !table.length) return;

  // alphabet may be a Set (from the DFA object) — normalise to sorted array
  const syms = Array.isArray(alphabet)
    ? [...alphabet].sort()
    : [...alphabet].sort();

  let html = '<div class="table-responsive">';
  html += '<table class="table table-sm table-bordered align-middle conv-subset-table">';
  html += '<thead class="table-dark"><tr>';
  html += '<th>DFA State</th>';
  html += '<th>NFA Subset (ε-closure)</th>';
  syms.forEach(s => { html += `<th class="text-center">${s}</th>`; });
  html += '<th class="text-center">Accept?</th>';
  html += '</tr></thead><tbody>';

  table.forEach((row, idx) => {
    const isAccept = convertedDFA && convertedDFA.accept_states.includes(row.dfa_state);
    const rowClass = idx === 0 ? "table-primary" : (isAccept ? "table-success" : "");
    html += `<tr class="${rowClass}">`;
    html += `<td class="fw-bold font-monospace">${row.dfa_state}${idx === 0 ? ' <span class="badge bg-primary">start</span>' : ''}</td>`;
    html += `<td class="font-monospace">{${row.nfa_subset.join(", ")}}</td>`;
    syms.forEach(s => {
      const target = row.transitions[s] || "∅";
      html += `<td class="text-center font-monospace">${target}</td>`;
    });
    html += `<td class="text-center">${isAccept ? "✅" : "—"}</td>`;
    html += '</tr>';
  });

  html += '</tbody></table></div>';
  container.innerHTML = html;
}

// ---------------------------------------------------------------------------
// Test-string on converted DFA
// ---------------------------------------------------------------------------

async function onTestConvertedDFA() {
  const input     = document.getElementById("conv-test-input").value;
  const resultDiv = document.getElementById("conv-test-result");
  if (!convertedDFA) { resultDiv.innerHTML = ""; return; }

  try {
    const resp = await fetch("/api/simulate", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ automaton: convertedDFA, input }),
    });
    const data = await resp.json();

    if (data.error) {
      resultDiv.innerHTML =
        `<div class="alert alert-warning py-1 px-2 small mt-1">${data.error}</div>`;
      return;
    }

    const pathStr = Array.isArray(data.path[0])
      ? data.path.map(s => `{${s.join(",")}}`).join(" → ")
      : data.path.join(" → ");

    resultDiv.innerHTML = data.accepted
      ? `<div class="result-accepted mt-1">✅ ACCEPTED</div>
         <div class="small text-muted mt-1 font-monospace">Path: ${pathStr}</div>`
      : `<div class="result-rejected mt-1">❌ REJECTED</div>
         <div class="small text-muted mt-1 font-monospace">Path: ${pathStr}</div>`;

    // Highlight final state on DFA graph
    if (dfaNet && data.path.length) {
      const finalState = data.path[data.path.length - 1];
      const nd = dfaNet.body.data.nodes;
      highlightStates(nd, [finalState], data.accepted ? "#28a745" : "#dc3545");
      setTimeout(() => {
        clearHighlights(nd, convertedDFA);
      }, 2000);
    }

  } catch (e) {
    resultDiv.innerHTML =
      `<div class="alert alert-danger py-1 px-2 small mt-1">Request failed.</div>`;
  }
}

// ---------------------------------------------------------------------------
// Utility
// ---------------------------------------------------------------------------

function clearGraphContainer(id, placeholderText) {
  const el = document.getElementById(id);
  if (!el) return;
  el.innerHTML = `<div class="conv-graph-placeholder">${placeholderText}</div>`;
}

// ---------------------------------------------------------------------------
// Init
// ---------------------------------------------------------------------------

document.addEventListener("DOMContentLoaded", () => {
  // Load presets
  fetch("/api/presets")
    .then(r => r.json())
    .then(data => {
      const sel = document.getElementById("conv-preset-select");
      if (!sel) return;
      data.presets.forEach(p => {
        const opt = document.createElement("option");
        opt.value = p.id;
        opt.textContent = p.name;
        sel.appendChild(opt);
      });
    })
    .catch(() => {});

  // Preset change
  document.getElementById("conv-preset-select")?.addEventListener("change", async function () {
    if (!this.value) return;
    try {
      const resp = await fetch(`/api/presets/${this.value}`);
      const aut  = await resp.json();
      document.getElementById("conv-states").value        = aut.states.join(", ");
      document.getElementById("conv-alphabet").value      = aut.alphabet.join(", ");
      document.getElementById("conv-start-state").value   = aut.start_state;
      document.getElementById("conv-accept-states").value = aut.accept_states.join(", ");
      convBuildTransitionTable(aut.transitions, aut.states, aut.alphabet);
    } catch (e) { console.error("Failed to load preset", e); }
  });

  // Generate table button
  document.getElementById("conv-build-table-btn")?.addEventListener("click", () => {
    const states   = document.getElementById("conv-states").value.split(",").map(s => s.trim()).filter(Boolean);
    const alphabet = document.getElementById("conv-alphabet").value.split(",").map(s => s.trim()).filter(Boolean);
    convBuildTransitionTable({}, states, alphabet);
  });

  // Convert button
  document.getElementById("convert-btn")?.addEventListener("click", onConvert);

  // Test button
  document.getElementById("conv-test-btn")?.addEventListener("click", onTestConvertedDFA);
  document.getElementById("conv-test-input")?.addEventListener("keydown", e => {
    if (e.key === "Enter") onTestConvertedDFA();
  });
});
