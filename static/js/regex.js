// regex.js — Regex→NFA page logic

let regexNet = null;

async function onBuildNFA() {
  const regexInput = document.getElementById("regex-input").value.trim();
  const errorDiv = document.getElementById("regex-error");
  const statsDiv = document.getElementById("nfa-stats");
  const graphContainer = document.getElementById("regex-graph");

  if (errorDiv) errorDiv.textContent = "";
  if (statsDiv) statsDiv.textContent = "";
  if (graphContainer) graphContainer.innerHTML = "";

  if (!regexInput) {
    if (errorDiv) errorDiv.textContent = "Please enter a regular expression.";
    return;
  }

  try {
    const resp = await fetch("/api/regex-to-nfa", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ regex: regexInput }),
    });
    const data = await resp.json();

    if (data.error) {
      if (errorDiv) errorDiv.textContent = data.error;
      return;
    }

    const result = buildVisNetwork("regex-graph", data.nfa);
    if (result) regexNet = result.network;

    const stateCount = data.nfa.states.length;
    let transCount = 0;
    Object.values(data.nfa.transitions).forEach(sym_map => {
      Object.values(sym_map).forEach(targets => {
        transCount += Array.isArray(targets) ? targets.length : 1;
      });
    });

    if (statsDiv) {
      statsDiv.innerHTML = `
        <div class="mt-2 small text-muted">
          <strong>States:</strong> ${stateCount} &nbsp;|&nbsp;
          <strong>Transitions:</strong> ${transCount} &nbsp;|&nbsp;
          <strong>Alphabet:</strong> {${data.nfa.alphabet.join(", ")}}
        </div>`;
    }

  } catch (e) {
    if (errorDiv) errorDiv.textContent = "Request failed.";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("build-nfa-btn")?.addEventListener("click", onBuildNFA);
  document.getElementById("regex-input")?.addEventListener("keydown", e => {
    if (e.key === "Enter") onBuildNFA();
  });
});
