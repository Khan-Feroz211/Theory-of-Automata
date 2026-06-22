# Requirements Document

## Introduction

The DFA/NFA Visual Simulator is a Flask-based web application for a university Formal Languages & Automata course. It allows students and instructors to define, simulate, and visualize deterministic and non-deterministic finite automata, run NFA→DFA subset construction, minimize DFAs via table-filling, and build NFAs from regular expressions using Thompson's construction. The tool is designed for live classroom demonstration with step-by-step visualizations, preset examples, and a graph-based UI using vis.js.

---

## Glossary

- **DFA**: Deterministic Finite Automaton — a finite automaton where each state has exactly one transition per alphabet symbol.
- **NFA**: Non-deterministic Finite Automaton — a finite automaton where states may have zero or more transitions per symbol, including epsilon transitions.
- **ε-transition**: A transition that consumes no input symbol (epsilon/empty string transition).
- **ε-closure**: The set of states reachable from a given state using only ε-transitions.
- **Subset Construction**: Algorithm to convert an NFA to an equivalent DFA by treating sets of NFA states as single DFA states.
- **Table-Filling Algorithm**: The Myhill-Nerode based minimization algorithm that marks pairs of states as distinguishable, then merges indistinguishable pairs.
- **Thompson's Construction**: Algorithm to convert a regular expression to an NFA, composing NFA fragments recursively.
- **Simulator**: The Flask backend component responsible for automaton logic.
- **Visualizer**: The frontend component responsible for rendering automaton graphs using vis.js.
- **Preset**: A built-in example automaton bundled with the application for classroom demonstration.
- **API**: The REST endpoints exposed by the Flask backend.
- **Acceptance Path**: The sequence of states visited while processing an input string.

---

## Requirements

### Requirement 1: Automaton Definition

**User Story:** As a student, I want to define a DFA or NFA by specifying states, alphabet, transitions, start state, and accept states, so that I can model automata I'm studying in class.

#### Acceptance Criteria

1. THE Simulator SHALL accept an automaton definition consisting of: a non-empty set of state names, a non-empty alphabet of single characters, a transition function, exactly one start state, and a non-empty set of accept states.
2. WHEN a user submits an automaton definition, THE Simulator SHALL validate that the start state is a member of the defined state set.
3. WHEN a user submits an automaton definition, THE Simulator SHALL validate that all accept states are members of the defined state set.
4. WHEN a transition references a state not in the defined state set, THE Simulator SHALL return a descriptive validation error identifying the unknown state.
5. WHEN a transition references a symbol not in the defined alphabet (excluding ε), THE Simulator SHALL return a descriptive validation error identifying the unknown symbol.
6. WHEN an NFA definition includes ε-transitions, THE Simulator SHALL treat the symbol "eps" (or empty string) as the epsilon character and accept it as a valid transition label.
7. IF an automaton definition contains duplicate state names, THEN THE Simulator SHALL return a validation error listing the duplicates.
8. THE Simulator SHALL support automata with up to 50 states and alphabets of up to 26 symbols.

---

### Requirement 2: DFA String Simulation

**User Story:** As a student, I want to input a string and watch a DFA process it step-by-step with animated state highlighting, so that I can understand how the automaton accepts or rejects input.

#### Acceptance Criteria

1. WHEN a user submits a string for DFA simulation, THE Simulator SHALL initialize the current state to the start state before processing any input symbol.
2. WHEN the DFA completes processing a string and the final state is an accept state, THE Simulator SHALL return an ACCEPTED result along with the full acceptance path.
3. WHEN the DFA completes processing a string and the final state is not an accept state, THE Simulator SHALL return a REJECTED result along with the full path taken.
4. WHEN the DFA encounters a symbol with no defined transition from the current state, THE Simulator SHALL treat that as a dead state and return a REJECTED result.
5. THE Simulator SHALL return the acceptance path as an ordered list of state names visited, including the start state and the final state.
6. WHEN a user submits an empty string, THE Simulator SHALL evaluate whether the start state is an accept state and return ACCEPTED or REJECTED accordingly.
7. THE Visualizer SHALL highlight each state in the acceptance path sequentially with a visual animation delay between steps.
8. THE Visualizer SHALL display a distinct visual indicator (color or icon) differentiating ACCEPTED from REJECTED outcomes.

---

### Requirement 3: NFA String Simulation

**User Story:** As a student, I want to simulate an NFA processing a string using ε-closure and subset tracking, so that I understand non-deterministic computation.

#### Acceptance Criteria

1. WHEN a user submits a string for NFA simulation, THE Simulator SHALL compute the ε-closure of the start state as the initial active set.
2. WHEN processing each symbol in an NFA simulation, THE Simulator SHALL compute the union of all states reachable from any state in the current active set via that symbol, then apply ε-closure to the result.
3. WHEN the NFA completes processing a string and the final active set contains at least one accept state, THE Simulator SHALL return an ACCEPTED result. WHEN the final active set contains no accept states, THE Simulator SHALL return a REJECTED result. These outcomes are mutually exclusive.
4. THE Simulator SHALL return the sequence of active state sets at each step of the simulation.
5. WHEN a user submits an empty string for NFA simulation, THE Simulator SHALL evaluate whether the ε-closure of the start state contains any accept state and return ACCEPTED or REJECTED accordingly.
6. THE Visualizer SHALL highlight all simultaneously active NFA states at each simulation step.

---

### Requirement 4: NFA to DFA Conversion (Subset Construction)

**User Story:** As a student, I want to convert an NFA (including ε-transitions) to an equivalent DFA using the subset construction algorithm, so that I can see the correspondence between NFA and DFA computations.

#### Acceptance Criteria

1. WHEN a user requests NFA→DFA conversion, THE Simulator SHALL compute the ε-closure of the NFA start state as the initial DFA state.
2. THE Simulator SHALL iteratively compute, for each unprocessed DFA state (a set of NFA states) and each alphabet symbol, the set of NFA states reachable via that symbol followed by ε-closure.
3. THE Simulator SHALL continue the subset construction until all reachable DFA states have been processed.
4. THE Simulator SHALL label each DFA state with the corresponding subset of NFA states.
5. WHEN a DFA state's NFA state subset contains at least one NFA accept state, THE Simulator SHALL mark that DFA state as an accept state.
6. THE Simulator SHALL return the complete subset construction table — including each DFA state, its NFA state subset, and transitions for each alphabet symbol — before the conversion is considered complete. The table SHALL be available incrementally as each new DFA state is processed.
7. THE Visualizer SHALL render both the original NFA graph and the resulting DFA graph side-by-side.
8. THE Visualizer SHALL display the subset construction table as an HTML table alongside the graphs.
9. IF the NFA has no reachable states from the start state, THEN THE Simulator SHALL return an empty DFA with only a dead state.

---

### Requirement 5: DFA Minimization (Table-Filling Algorithm)

**User Story:** As a student, I want to minimize a DFA using the table-filling (Myhill-Nerode) algorithm and see the equivalence classes, so that I understand state minimization.

#### Acceptance Criteria

1. WHEN a user requests DFA minimization, THE Simulator SHALL initialize the distinguishability table by marking all pairs where exactly one state is an accept state as distinguishable.
2. THE Simulator SHALL iteratively and unconditionally mark as distinguishable any pair (p, q) where there exists a symbol a such that the pair (δ(p,a), δ(q,a)) is already marked as distinguishable, regardless of how many pairs are currently marked at the start of an iteration.
3. THE Simulator SHALL continue iterating until no new pairs are marked in a full pass.
4. THE Simulator SHALL group all unmarked (indistinguishable) pairs into equivalence classes.
5. THE Simulator SHALL return the minimized DFA with one representative state per equivalence class.
6. WHEN a DFA is already minimal, THE Simulator SHALL return the original DFA unchanged and indicate it is already minimal.
7. WHEN a user requests DFA minimization, THE Simulator SHALL display the distinguishability table immediately as part of the minimization response.
8. WHEN DFA minimization completes successfully, THE Visualizer SHALL display the minimized DFA graph alongside the distinguishability table.
9. WHEN the input automaton is an NFA, THEN THE Simulator SHALL return an error requiring the user to first convert to a DFA before minimizing.

---

### Requirement 6: Regex to NFA (Thompson's Construction)

**User Story:** As a student, I want to type a regular expression and see the NFA built by Thompson's construction, so that I understand the relationship between regular expressions and automata.

#### Acceptance Criteria

1. THE Simulator SHALL support the following regex operators: concatenation (implicit), union (`|`), Kleene star (`*`), one-or-more (`+`), zero-or-one (`?`), and parentheses for grouping.
2. WHEN a user submits a valid regex, THE Simulator SHALL construct an NFA using Thompson's construction, producing a single start state and a single accept state.
3. THE Simulator SHALL support the empty string (ε) as a valid regex operand, represented as `eps` in the input.
4. WHEN building the NFA for concatenation of two sub-NFAs A and B, THE Simulator SHALL connect A's accept state to B's start state via an ε-transition.
5. WHEN building the NFA for union (A|B), THE Simulator SHALL create a new start state with ε-transitions to both A's and B's start states, and a new accept state with ε-transitions from both A's and B's accept states.
6. WHEN building the NFA for Kleene star (A*), THE Simulator SHALL create a new start state and accept state, with ε-transitions allowing zero or more repetitions of A.
7. IF a user submits a syntactically invalid regex, THEN THE Simulator SHALL return a descriptive parse error identifying the position and nature of the error.
8. THE Visualizer SHALL render the resulting NFA graph with states labeled to reflect the Thompson's construction structure (e.g., q0, q1, ...).
9. THE Simulator SHALL return the NFA definition in the standard format (states, alphabet, transitions, start, accept) so it can be used as input to other features.

---

### Requirement 7: Preset Automata

**User Story:** As an instructor, I want at least 5 built-in preset automata to be available, so that I can demonstrate features live without manually configuring automata during class.

#### Acceptance Criteria

1. THE Simulator SHALL include at least 5 preset automata covering a range of complexity.
2. THE presets SHALL include at minimum: (a) a DFA accepting strings over {0,1} ending in "01", (b) an NFA with ε-transitions accepting strings ending in "ab" or "ba", (c) a DFA for even number of 0s and even number of 1s, (d) an NFA for the regex (a|b)*abb, (e) a DFA to demonstrate minimization (with redundant states).
3. WHEN a user selects a preset, THE Simulator SHALL load its automaton definition into the UI form fields.
4. THE Visualizer SHALL render the preset automaton graph immediately upon loading.
5. THE Simulator SHALL provide a REST endpoint that returns the list of all preset names and their identifiers.

---

### Requirement 8: REST API

**User Story:** As a developer, I want well-defined REST API endpoints for each operation, so that the frontend can communicate with the backend cleanly.

#### Acceptance Criteria

1. THE API SHALL expose a `POST /api/simulate` endpoint that accepts an automaton definition and input string, and returns the simulation result and path.
2. THE API SHALL expose a `POST /api/convert/nfa-to-dfa` endpoint that accepts an NFA definition and returns the equivalent DFA and subset construction table.
3. THE API SHALL expose a `POST /api/minimize` endpoint that accepts a DFA definition and returns the minimized DFA and distinguishability table.
4. THE API SHALL expose a `POST /api/regex-to-nfa` endpoint that accepts a regex string and returns the NFA produced by Thompson's construction.
5. THE API SHALL expose a `GET /api/presets` endpoint that returns all preset automaton names and identifiers.
6. THE API SHALL expose a `GET /api/presets/<id>` endpoint that returns the full automaton definition for a given preset.
7. WHEN a request body is malformed or missing required fields, THE API SHALL return HTTP 400 with a JSON error body containing a `message` field. HTTP 400 SHALL always be returned for malformed requests regardless of error body generation success.
8. WHEN an algorithm error occurs during processing, THE API endpoint MAY return HTTP 200 with an error payload in the response body, where the payload contains an `error` field describing the problem. THE API SHALL NOT expose raw stack traces to the client.
9. THE API SHALL return all responses as JSON with `Content-Type: application/json`.

---

### Requirement 9: Frontend and Visualization

**User Story:** As a student, I want an intuitive web UI with graph visualizations, so that I can interact with automata without needing to write code.

#### Acceptance Criteria

1. THE Visualizer SHALL render automaton graphs using vis.js Network, with states as nodes and transitions as directed edges labeled with the transition symbol.
2. THE Visualizer SHALL visually distinguish start states (incoming arrow or distinct color), accept states (double circle or bold border), and regular states.
3. THE Visualizer SHALL provide a form for defining automata with input fields for: states (comma-separated), alphabet (comma-separated), start state, accept states (comma-separated), and a transition table.
4. THE Visualizer SHALL provide a dynamic transition table editor that adds rows when states or alphabet symbols are added.
5. WHEN a simulation step-through is running, THE Visualizer SHALL allow the user to advance one step at a time or run all steps automatically.
6. THE Visualizer SHALL provide separate pages (or tabs) for: DFA/NFA Simulation, NFA→DFA Conversion, DFA Minimization, and Regex→NFA.
7. THE Visualizer SHALL display ACCEPTED in green and REJECTED in red upon simulation completion.
8. IF a validation error is returned by the API, THEN THE Visualizer SHALL display the error message inline near the relevant form field.

---

### Requirement 10: Input Validation and Error Handling

**User Story:** As a user, I want clear error messages when my automaton definition or input is invalid, so that I can correct mistakes quickly.

#### Acceptance Criteria

1. WHEN a user submits an empty state set, THE Simulator SHALL return an error: "State set must not be empty."
2. WHEN a user submits an empty alphabet, THE Simulator SHALL return an error: "Alphabet must not be empty."
3. WHEN the start state is not in the state set, THE Simulator SHALL return an error: "Start state '<name>' is not in the state set."
4. WHEN an accept state is not in the state set, THE Simulator SHALL return an error: "Accept state '<name>' is not in the state set."
5. WHEN a simulation input string contains a symbol not in the alphabet, THE Simulator SHALL return an error: "Input symbol '<c>' is not in the alphabet."
6. WHEN an invalid regex is submitted, THE Simulator SHALL return an error message that includes the invalid token or position.
7. THE Visualizer SHALL prevent form submission when required fields are empty and display inline validation hints.
