// minimize.js — DFA Minimization page logic

let minOrigNet = null, minResultNet = null;

function minCollectAutomaton() {
  const states = document.getElementById("min-states").value.split(",").map(s => s.trim()).filter(Boolean);
  const alphabet = document.getElementById("min-alphabet").value.split(",").map(s => s.trim()).filter(Boolean);
  const startState = document.getElementById("min-start-state").value.trim();
  const acceptStates = document.getElementById("min-accept-states").value.split(",").map(s => s.trim()).filter(Boolean);

  const transitions = {};
  states.forEach(s => { transitions[s] = {}; });
  document.querySelectorAll(".min-trans-input").forEach(input => {
    const state = input.dataset.state;
    const symbol = input.dataset.symbol;
    const val = input.value.trim();
    if (val) transitions[state][symbol] = val;
  });

  return { states, alphabet, transitions, start_state: startState, accept_states: acceptStates, is_dfa: true };
}

function minBuildTransitionTable(transitions, states, alphabet) {
  const container = document.getElementById("min-transition-table");
  if (!container || !states.length || !alphabet.length) return;

  let html = '<div class="transition-table-wrapper"><table class="table table-sm table-bordered mb-0"><thead><tr><th>State</th>';
  alphabet.forEach(sym => { html += `<th>${sym}</th>`; });
  html += "</tr></thead><tbody>";

  states.forEach(state => {
    html += `<tr><td class="fw-bold">${state}</td>`;
    alphabet.forEach(sym => {
      let val = (transitions && transitions[state] && transitions[state][sym]) ? transitions[state][sym] : "";
      html += `<td><input type="text" class="min-trans-input" data-state="${state}" data-symbol="${sym}" value="${val}" placeholder="q?"></td>`;
    });
    html += "</tr>";
  });

  html += "</tbody></table></div>";
  container.innerHTML = html;
}

async function onMinimize() {
  const automaton = minCollectAutomaton();
  const errorDiv = document.getElementById("min-error");
  if (errorDiv) errorDiv.innerHTML = "";
  document.getElementById("orig-graph").innerHTML = "";
  document.getElementById("min-graph").innerHTML = "";
  document.getElementById("dist-table").innerHTML = "";
  document.getElementById("equiv-classes").innerHTML = "";
  document.getElementById("min-result-banner").innerHTML = "";

  try {
    const resp = await fetch("/api/minimize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ automaton }),
    });
    const data = await resp.json();

    if (data.error) {
      if (errorDiv) errorDiv.innerHTML = `<div class="alert alert-danger">${data.error}</div>`;
      return;
    }

    const r1 = buildVisNetwork("orig-graph", automaton);
    if (r1) minOrigNet = r1.network;
    const r2 = buildVisNetwork("min-graph", data.minimized_dfa);
    if (r2) minResultNet = r2.network;

    renderDistTable(data.table, automaton.states);
    renderEquivClasses(data.equivalence_classes);

    const origCount = automaton.states.length;
    const minCount = data.minimized_dfa.states.length;
    const banner = document.getElementById("min-result-banner");
    if (banner) {
      banner.innerHTML = data.already_minimal
        ? '<div class="alert alert-success mt-2">✅ DFA is already minimal!</div>'
        : `<div class="alert alert-info mt-2">🔻 Reduced from <strong>${origCount}</strong> to <strong>${minCount}</strong> states.</div>`;
    }

  } catch (e) {
    if (errorDiv) errorDiv.innerHTML = `<div class="alert alert-danger">Request failed.</div>`;
  }
}

function renderDistTable(table, states) {
  const container = document.getElementById("dist-table");
  if (!container || !table) return;

  const stateList = [...states].sort();
  let html = '<h6 class="mt-3">Distinguishability Table</h6>';
  html += '<div class="transition-table-wrapper"><table class="table table-sm table-bordered dist-table"><thead><tr><th></th>';
  stateList.slice(0, -1).forEach(s => { html += `<th>${s}</th>`; });
  html += '</tr></thead><tbody>';

  for (let i = 1; i < stateList.length; i++) {
    html += `<tr><td class="fw-bold">${stateList[i]}</td>`;
    for (let j = 0; j < i; j++) {
      const key1 = `${stateList[j]},${stateList[i]}`;
      const key2 = `${stateList[i]},${stateList[j]}`;
      const marked = table[key1] || table[key2];
      html += marked
        ? `<td class="marked text-center">✗</td>`
        : `<td class="unmarked text-center">≡</td>`;
    }
    for (let j = i; j < stateList.length - 1; j++) {
      html += '<td></td>';
    }
    html += '</tr>';
  }

  html += '</tbody></table></div>';
  container.innerHTML = html;
}

function renderEquivClasses(classes) {
  const container = document.getElementById("equiv-classes");
  if (!container || !classes) return;
  const badges = classes.map(cls =>
    `<span class="equiv-badge">{${[...cls].sort().join(",")}}</span>`
  ).join(" ");
  container.innerHTML = `<div class="mt-2"><strong>Equivalence Classes:</strong> ${badges}</div>`;
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("minimize-btn")?.addEventListener("click", onMinimize);
  document.getElementById("min-build-table-btn")?.addEventListener("click", () => {
    const states = document.getElementById("min-states").value.split(",").map(s => s.trim()).filter(Boolean);
    const alphabet = document.getElementById("min-alphabet").value.split(",").map(s => s.trim()).filter(Boolean);
    minBuildTransitionTable({}, states, alphabet);
  });

  fetch("/api/presets").then(r => r.json()).then(data => {
    const sel = document.getElementById("min-preset-select");
    if (!sel) return;
    data.presets.forEach(p => {
      const opt = document.createElement("option");
      opt.value = p.id;
      opt.textContent = p.name;
      sel.appendChild(opt);
    });
  }).catch(() => {});

  document.getElementById("min-preset-select")?.addEventListener("change", async function() {
    if (!this.value) return;
    const resp = await fetch(`/api/presets/${this.value}`);
    const aut = await resp.json();
    document.getElementById("min-states").value = aut.states.join(", ");
    document.getElementById("min-alphabet").value = aut.alphabet.join(", ");
    document.getElementById("min-start-state").value = aut.start_state;
    document.getElementById("min-accept-states").value = aut.accept_states.join(", ");
    minBuildTransitionTable(aut.transitions, aut.states, aut.alphabet);
  });
});
