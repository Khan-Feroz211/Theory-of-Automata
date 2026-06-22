// simulate.js — Simulation page logic

let simNetwork = null;
let simNodeDataset = null;
let simEdgeDataset = null;
let currentAutomaton = null;
let simSteps = [];
let simPath = [];
let simStepIndex = 0;
let autoPlayTimer = null;

// ---- Preset loader ----
async function loadPresets() {
  const sel = document.getElementById("preset-select");
  if (!sel) return;
  try {
    const resp = await fetch("/api/presets");
    const data = await resp.json();
    data.presets.forEach(p => {
      const opt = document.createElement("option");
      opt.value = p.id;
      opt.textContent = p.name;
      sel.appendChild(opt);
    });
  } catch (e) { console.error("Failed to load presets", e); }
}

async function onPresetChange() {
  const sel = document.getElementById("preset-select");
  const id = sel.value;
  if (!id) return;
  try {
    const resp = await fetch(`/api/presets/${id}`);
    const automaton = await resp.json();
    populateForm(automaton);
    renderGraph(automaton);
  } catch (e) { showError("Failed to load preset."); }
}

// ---- Form helpers ----
function populateForm(automaton) {
  document.getElementById("states").value = automaton.states.join(", ");
  document.getElementById("alphabet").value = automaton.alphabet.join(", ");
  document.getElementById("start-state").value = automaton.start_state;
  document.getElementById("accept-states").value = automaton.accept_states.join(", ");
  document.getElementById("is-dfa").checked = automaton.is_dfa;
  buildTransitionTable(automaton.transitions, automaton.states, automaton.alphabet, automaton.is_dfa);
}

function collectAutomaton() {
  const states = document.getElementById("states").value.split(",").map(s => s.trim()).filter(Boolean);
  const alphabet = document.getElementById("alphabet").value.split(",").map(s => s.trim()).filter(Boolean);
  const startState = document.getElementById("start-state").value.trim();
  const acceptStates = document.getElementById("accept-states").value.split(",").map(s => s.trim()).filter(Boolean);
  const isDfa = document.getElementById("is-dfa").checked;

  // Collect transitions from the table
  const transitions = {};
  states.forEach(state => { transitions[state] = {}; });
  document.querySelectorAll(".trans-input").forEach(input => {
    const state = input.dataset.state;
    const symbol = input.dataset.symbol;
    const val = input.value.trim();
    if (!val) return;
    if (isDfa) {
      transitions[state][symbol] = val;
    } else {
      transitions[state][symbol] = val.split(",").map(s => s.trim()).filter(Boolean);
    }
  });

  return { states, alphabet, transitions, start_state: startState, accept_states: acceptStates, is_dfa: isDfa };
}

function buildTransitionTable(transitions, states, alphabet, isDfa) {
  const container = document.getElementById("transition-table");
  if (!container) return;
  if (!states || states.length === 0 || !alphabet || alphabet.length === 0) {
    container.innerHTML = "<p class='text-muted small'>Enter states and alphabet first.</p>";
    return;
  }

  let html = '<div class="transition-table-wrapper"><table class="table table-sm table-bordered mb-0"><thead><tr><th>State</th>';
  alphabet.forEach(sym => { html += `<th>${sym === "eps" ? "ε" : sym}</th>`; });
  html += "</tr></thead><tbody>";

  states.forEach(state => {
    html += `<tr><td class="fw-bold">${state}</td>`;
    alphabet.forEach(sym => {
      let val = "";
      if (transitions && transitions[state] && transitions[state][sym] !== undefined) {
        const t = transitions[state][sym];
        val = Array.isArray(t) ? t.join(", ") : t;
      }
      html += `<td><input type="text" class="trans-input" data-state="${state}" data-symbol="${sym}" value="${val}" placeholder="${isDfa ? "q?" : "q?,q?"}"></td>`;
    });
    html += "</tr>";
  });

  html += "</tbody></table></div>";
  container.innerHTML = html;
}

// ---- Graph render ----
function renderGraph(automaton) {
  currentAutomaton = automaton;
  const result = buildVisNetwork("graph", automaton);
  if (result) {
    simNetwork = result.network;
    simNodeDataset = result.nodeDataset;
    simEdgeDataset = result.edgeDataset;
  }
}

// ---- Simulate ----
async function onSimulate() {
  clearResult();
  const automaton = collectAutomaton();
  const inputStr = document.getElementById("input-string").value;

  try {
    const resp = await fetch("/api/simulate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ automaton, input: inputStr }),
    });
    const data = await resp.json();

    if (data.error) { showError(data.error); return; }

    currentAutomaton = automaton;
    simSteps = data.steps || [];
    simPath = data.path || [];
    simStepIndex = 0;

    renderGraph(automaton);
    clearHighlights(simNodeDataset, automaton);

    // Highlight start state
    const startStates = Array.isArray(simPath[0]) ? simPath[0] : [simPath[0]];
    highlightStates(simNodeDataset, startStates, "#4a9eff");

    document.getElementById("step-btn").disabled = false;
    document.getElementById("auto-btn").disabled = false;
    document.getElementById("reset-btn").disabled = false;

    document.getElementById("step-info").textContent = `Ready. ${simPath.length - 1} step(s) to process.`;

    // If empty string, show result immediately
    if (simSteps.length === 0) {
      showResult(data.accepted, simPath, data.accepted);
    }

    renderPathBadges(simPath, automaton);

  } catch (e) { showError("Request failed."); }
}

// ---- Step controls ----
function onNextStep() {
  if (simStepIndex >= simSteps.length) {
    finishSimulation();
    return;
  }
  const step = simSteps[simStepIndex];
  clearHighlights(simNodeDataset, currentAutomaton);
  highlightStates(simNodeDataset, step.next_states, "#ffcc00");

  document.getElementById("step-info").innerHTML =
    `Step ${simStepIndex + 1}: Reading <strong>${step.symbol}</strong> → next: <strong>${step.next_states.join(", ") || "∅ (dead)"}</strong>`;

  // Update path badge
  document.querySelectorAll(".path-badge").forEach((b, i) => {
    b.classList.toggle("active", i === simStepIndex + 1);
  });

  simStepIndex++;
  if (simStepIndex >= simSteps.length) {
    finishSimulation();
  }
}

function onAutoPlay() {
  if (autoPlayTimer) { clearInterval(autoPlayTimer); autoPlayTimer = null; return; }
  document.getElementById("auto-btn").textContent = "⏸ Pause";
  autoPlayTimer = setInterval(() => {
    if (simStepIndex >= simSteps.length) {
      clearInterval(autoPlayTimer);
      autoPlayTimer = null;
      document.getElementById("auto-btn").textContent = "Auto Play";
      finishSimulation();
    } else {
      onNextStep();
    }
  }, 600);
}

function onReset() {
  if (autoPlayTimer) { clearInterval(autoPlayTimer); autoPlayTimer = null; }
  simStepIndex = 0;
  document.getElementById("auto-btn").textContent = "Auto Play";
  document.getElementById("step-info").textContent = "";
  document.getElementById("result").innerHTML = "";
  if (simNodeDataset && currentAutomaton) clearHighlights(simNodeDataset, currentAutomaton);
  if (simPath.length > 0) {
    const startStates = Array.isArray(simPath[0]) ? simPath[0] : [simPath[0]];
    highlightStates(simNodeDataset, startStates, "#4a9eff");
  }
}

function finishSimulation() {
  document.getElementById("step-btn").disabled = true;
  document.getElementById("auto-btn").disabled = true;
  // Determine final accepted state from last path entry
  const last = simPath[simPath.length - 1];
  const lastStates = Array.isArray(last) ? last : [last];
  const accepted = lastStates.some(s => currentAutomaton.accept_states.includes(s));
  showResult(accepted, simPath);
}

function showResult(accepted, path, forceAccepted) {
  const resultEl = document.getElementById("result");
  const isAccepted = forceAccepted !== undefined ? forceAccepted : accepted;
  resultEl.innerHTML = isAccepted
    ? '<div class="result-accepted">✅ ACCEPTED</div>'
    : '<div class="result-rejected">❌ REJECTED</div>';
}

function renderPathBadges(path, automaton) {
  const container = document.getElementById("path-display");
  if (!container) return;
  const badges = path.map((s, i) => {
    const label = Array.isArray(s) ? `{${s.join(",")}}` : s;
    return `<span class="path-badge ${i === 0 ? 'active' : ''}">${label}</span>`;
  }).join(" → ");
  container.innerHTML = `<div class="path-display mt-2">${badges}</div>`;
}

function showError(msg) {
  const resultEl = document.getElementById("result");
  if (resultEl) resultEl.innerHTML = `<div class="alert alert-danger mt-2">${msg}</div>`;
}

function clearResult() {
  const r = document.getElementById("result");
  if (r) r.innerHTML = "";
  const p = document.getElementById("path-display");
  if (p) p.innerHTML = "";
  const s = document.getElementById("step-info");
  if (s) s.textContent = "";
}

// ---- Init ----
document.addEventListener("DOMContentLoaded", () => {
  loadPresets();

  document.getElementById("preset-select")?.addEventListener("change", onPresetChange);
  document.getElementById("simulate-btn")?.addEventListener("click", onSimulate);
  document.getElementById("step-btn")?.addEventListener("click", onNextStep);
  document.getElementById("auto-btn")?.addEventListener("click", onAutoPlay);
  document.getElementById("reset-btn")?.addEventListener("click", onReset);
  document.getElementById("build-table-btn")?.addEventListener("click", () => {
    const states = document.getElementById("states").value.split(",").map(s => s.trim()).filter(Boolean);
    const alphabet = document.getElementById("alphabet").value.split(",").map(s => s.trim()).filter(Boolean);
    const isDfa = document.getElementById("is-dfa").checked;
    buildTransitionTable({}, states, alphabet, isDfa);
  });
});
