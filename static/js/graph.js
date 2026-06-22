// graph.js — vis.js graph rendering utilities

/**
 * Build a vis.js Network from an Automaton JSON object.
 * @param {string} containerId  - DOM element id to render into
 * @param {Object} automaton    - {states, alphabet, transitions, start_state, accept_states, is_dfa}
 * @returns {Object} {network, nodeDataset, edgeDataset}
 */
function buildVisNetwork(containerId, automaton) {
  const container = document.getElementById(containerId);
  if (!container) return null;

  // Clear any placeholder text
  container.innerHTML = "";

  const nodesArr = [];

  // Invisible start-arrow anchor — fixed at a position off to the left
  nodesArr.push({
    id:    "__start__",
    label: "",
    shape: "dot",
    size:  1,
    color: { background: "transparent", border: "transparent" },
    fixed: { x: true, y: true },
    x: -120,
    y: 0,
    physics: false,
  });

  automaton.states.forEach(state => {
    const isAccept = automaton.accept_states.includes(state);
    const isStart  = state === automaton.start_state;
    nodesArr.push({
      id:    state,
      label: state,
      shape: isAccept ? "doublecircle" : "circle",
      color: {
        background: isStart ? "#4a9eff" : "#ffffff",
        border:     isStart ? "#0066cc" : "#888888",
        highlight:  { background: "#ffcc00", border: "#ff9900" },
        hover:      { background: "#e8f4ff", border: "#0066cc" },
      },
      font:        { size: 16 },
      borderWidth: isAccept ? 3 : 1.5,
      borderWidthSelected: isAccept ? 4 : 2,
    });
  });

  // Merge multi-symbol transitions on the same (from, to) pair into one labelled edge
  const edgeMap = {};
  Object.entries(automaton.transitions).forEach(([fromState, symMap]) => {
    if (!symMap) return;
    Object.entries(symMap).forEach(([symbol, target]) => {
      const targets = Array.isArray(target) ? target : [target];
      targets.forEach(toState => {
        const key = `${fromState}|||${toState}`;
        if (!edgeMap[key]) edgeMap[key] = { from: fromState, to: toState, symbols: [] };
        edgeMap[key].symbols.push(symbol === "eps" ? "ε" : symbol);
      });
    });
  });

  const edgesArr = [];

  // Start-state incoming arrow from the invisible anchor
  edgesArr.push({
    id:     "__start_arrow__",
    from:   "__start__",
    to:     automaton.start_state,
    arrows: "to",
    color:  { color: "#333333" },
    smooth: { enabled: false },
    physics: false,
  });

  Object.values(edgeMap).forEach((e, i) => {
    const isSelf = e.from === e.to;
    edgesArr.push({
      id:     `e_${i}`,
      from:   e.from,
      to:     e.to,
      label:  e.symbols.join(", "),
      arrows: "to",
      font:   { size: 13, align: "middle", strokeWidth: 2, strokeColor: "#ffffff" },
      smooth: isSelf
        ? { type: "curvedCCW", roundness: 0.6 }
        : { type: "curvedCW",  roundness: 0.15 },
    });
  });

  const nodeDataset = new vis.DataSet(nodesArr);
  const edgeDataset = new vis.DataSet(edgesArr);

  const network = new vis.Network(
    container,
    { nodes: nodeDataset, edges: edgeDataset },
    {
      physics: {
        enabled: true,
        stabilization: { iterations: 200, updateInterval: 25 },
        barnesHut: { gravitationalConstant: -3000, springLength: 120 },
      },
      interaction: { hover: true, tooltipDelay: 200 },
      nodes: { font: { size: 16 } },
      edges: { font: { size: 13 }, color: { color: "#555555" } },
    }
  );

  // Disable physics after stabilisation so nodes stay put
  network.once("stabilizationIterationsDone", () => {
    network.setOptions({ physics: { enabled: false } });
  });

  return { network, nodeDataset, edgeDataset };
}

/**
 * Highlight a list of state nodes with the given colour.
 * Works with either a vis.DataSet directly or the object returned by buildVisNetwork.
 */
function highlightStates(nodeDatasetOrNetwork, stateList, color) {
  if (!nodeDatasetOrNetwork || !stateList || stateList.length === 0) return;
  const ds = nodeDatasetOrNetwork.update ? nodeDatasetOrNetwork : nodeDatasetOrNetwork.nodeDataset;
  if (!ds) return;
  const updates = stateList
    .filter(s => s !== "__start__")
    .map(state => ({
      id: state,
      color: {
        background: color || "#ffcc00",
        border:     "#ff9900",
        highlight:  { background: color || "#ffcc00", border: "#ff9900" },
      },
    }));
  ds.update(updates);
}

/**
 * Reset all nodes to their default colours.
 * Accepts a vis.DataSet or the {nodeDataset, …} object from buildVisNetwork.
 */
function clearHighlights(nodeDatasetOrNetwork, automaton) {
  if (!nodeDatasetOrNetwork || !automaton) return;
  const ds = nodeDatasetOrNetwork.update ? nodeDatasetOrNetwork : nodeDatasetOrNetwork.nodeDataset;
  if (!ds) return;
  const updates = automaton.states.map(state => ({
    id: state,
    color: {
      background: state === automaton.start_state ? "#4a9eff" : "#ffffff",
      border:     state === automaton.start_state ? "#0066cc" : "#888888",
      highlight:  { background: "#ffcc00", border: "#ff9900" },
    },
  }));
  ds.update(updates);
}

