"""
Thompson's Construction NFA builder.

Converts a regular expression string into an NFA (Automaton) using
Thompson's construction algorithm via a recursive-descent parser.

Supported syntax:
  - Literals: a-z, A-Z, 0-9
  - 'eps' keyword  → epsilon literal
  - |              → union (lowest precedence)
  - *              → Kleene star (postfix)
  - +              → one-or-more (postfix)
  - ?              → zero-or-one (postfix)
  - ()             → grouping
  - Concatenation  → implicit (adjacent atoms)
"""

from __future__ import annotations

from dataclasses import dataclass, field

from automata import Automaton, RegexNFAResult

# ---------------------------------------------------------------------------
# State counter
# ---------------------------------------------------------------------------

_counter: int = 0


def _new_state() -> str:
    global _counter
    _counter += 1
    return f"q{_counter}"


def _reset_counter() -> None:
    global _counter
    _counter = 0


# ---------------------------------------------------------------------------
# NFAFragment dataclass
# ---------------------------------------------------------------------------

@dataclass
class NFAFragment:
    start: str
    accept: str
    states: set
    transitions: dict  # {state: {symbol: set[str]}}


def _merge_transitions(*transition_dicts) -> dict:
    """Merge multiple transition dicts into one (non-destructively)."""
    merged: dict = {}
    for td in transition_dicts:
        for state, sym_map in td.items():
            if state not in merged:
                merged[state] = {}
            for sym, targets in sym_map.items():
                if sym not in merged[state]:
                    merged[state][sym] = set()
                merged[state][sym] = merged[state][sym] | set(targets)
    return merged


def _add_eps(transitions: dict, src: str, dst: str) -> dict:
    """Return a new transitions dict with an eps edge src → dst added."""
    result = dict(transitions)
    if src not in result:
        result[src] = {}
    else:
        result[src] = dict(result[src])
    eps_set = set(result[src].get("eps", set()))
    eps_set.add(dst)
    result[src]["eps"] = eps_set
    return result


# ---------------------------------------------------------------------------
# NFA fragment builders
# ---------------------------------------------------------------------------

def build_literal(ch: str) -> NFAFragment:
    """Two states connected by a single transition on ch (or 'eps')."""
    s = _new_state()
    a = _new_state()
    sym = "eps" if ch == "eps" else ch
    transitions = {s: {sym: {a}}, a: {}}
    return NFAFragment(start=s, accept=a, states={s, a}, transitions=transitions)


def build_concat(a: NFAFragment, b: NFAFragment) -> NFAFragment:
    """Concatenate a then b: eps-transition from a.accept → b.start."""
    transitions = _merge_transitions(a.transitions, b.transitions)
    transitions = _add_eps(transitions, a.accept, b.start)
    # Ensure every state has an entry
    for st in a.states | b.states:
        if st not in transitions:
            transitions[st] = {}
    return NFAFragment(
        start=a.start,
        accept=b.accept,
        states=a.states | b.states,
        transitions=transitions,
    )


def build_union(a: NFAFragment, b: NFAFragment) -> NFAFragment:
    """Union a | b: new start with eps to both, new accept from both."""
    new_start = _new_state()
    new_accept = _new_state()
    transitions = _merge_transitions(a.transitions, b.transitions)
    # new_start → a.start, b.start
    transitions[new_start] = {"eps": {a.start, b.start}}
    # a.accept → new_accept
    transitions = _add_eps(transitions, a.accept, new_accept)
    # b.accept → new_accept
    transitions = _add_eps(transitions, b.accept, new_accept)
    transitions[new_accept] = {}
    all_states = a.states | b.states | {new_start, new_accept}
    for st in all_states:
        if st not in transitions:
            transitions[st] = {}
    return NFAFragment(
        start=new_start,
        accept=new_accept,
        states=all_states,
        transitions=transitions,
    )


def build_star(a: NFAFragment) -> NFAFragment:
    """Kleene star: zero or more repetitions of a."""
    new_start = _new_state()
    new_accept = _new_state()
    transitions = _merge_transitions(a.transitions)
    # new_start → a.start and new_accept (zero repetitions)
    transitions[new_start] = {"eps": {a.start, new_accept}}
    # a.accept → a.start (loop) and new_accept
    transitions = _add_eps(transitions, a.accept, a.start)
    transitions = _add_eps(transitions, a.accept, new_accept)
    transitions[new_accept] = {}
    all_states = a.states | {new_start, new_accept}
    for st in all_states:
        if st not in transitions:
            transitions[st] = {}
    return NFAFragment(
        start=new_start,
        accept=new_accept,
        states=all_states,
        transitions=transitions,
    )


def build_plus(a: NFAFragment) -> NFAFragment:
    """One-or-more: A+ = A followed by A*.
    
    We clone a's structure for the star portion to avoid state conflicts.
    """
    # Build a fresh star fragment from a copy of a
    star_frag = _clone_and_star(a)
    return build_concat(a, star_frag)


def _clone_fragment(frag: NFAFragment) -> NFAFragment:
    """Deep-clone a fragment with freshly named states."""
    state_map: dict[str, str] = {}
    for st in frag.states:
        state_map[st] = _new_state()

    new_transitions: dict = {}
    for st, sym_map in frag.transitions.items():
        new_st = state_map[st]
        new_transitions[new_st] = {}
        for sym, targets in sym_map.items():
            new_transitions[new_st][sym] = {state_map[t] for t in targets}

    return NFAFragment(
        start=state_map[frag.start],
        accept=state_map[frag.accept],
        states=set(state_map.values()),
        transitions=new_transitions,
    )


def _clone_and_star(a: NFAFragment) -> NFAFragment:
    """Clone fragment a and wrap it in a Kleene star."""
    cloned = _clone_fragment(a)
    return build_star(cloned)


def build_optional(a: NFAFragment) -> NFAFragment:
    """Zero-or-one: a? = a | epsilon."""
    eps_frag = build_literal("eps")
    return build_union(a, eps_frag)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def tokenize(regex: str) -> list:
    """
    Tokenize a regex string into a list of tokens.

    Tokens:
      - Single-character literals (a-z, A-Z, 0-9)
      - 'eps'  → the string "eps" (epsilon literal)
      - '|', '*', '+', '?', '(', ')'
    """
    tokens: list = []
    i = 0
    while i < len(regex):
        ch = regex[i]

        # Check for the 'eps' keyword
        if regex[i:i + 3] == "eps" and (
            i + 3 >= len(regex) or not regex[i + 3].isalnum()
        ):
            tokens.append("eps")
            i += 3
            continue

        if ch in ("|", "*", "+", "?", "(", ")"):
            tokens.append(ch)
            i += 1
            continue

        if ch.isalnum():
            tokens.append(ch)
            i += 1
            continue

        if ch == " ":
            i += 1
            continue

        raise SyntaxError(f"Unexpected character '{ch}' at position {i}")

    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

def parse_expr(tokens: list, pos: int) -> tuple:
    """
    Parse an expression (handles | at lowest precedence).

    expr → concat ('|' concat)*
    """
    frag, pos = parse_concat(tokens, pos)

    while pos < len(tokens) and tokens[pos] == "|":
        pos += 1  # consume '|'
        right, pos = parse_concat(tokens, pos)
        frag = build_union(frag, right)

    return frag, pos


def parse_concat(tokens: list, pos: int) -> tuple:
    """
    Parse a concatenation sequence.

    concat → quantified quantified*
    """
    frag, pos = parse_quantified(tokens, pos)

    while pos < len(tokens) and tokens[pos] not in ("|", ")"):
        right, pos = parse_quantified(tokens, pos)
        frag = build_concat(frag, right)

    return frag, pos


def parse_quantified(tokens: list, pos: int) -> tuple:
    """
    Parse an atom optionally followed by *, +, or ?.

    quantified → atom ('*' | '+' | '?')*
    """
    frag, pos = parse_atom(tokens, pos)

    while pos < len(tokens) and tokens[pos] in ("*", "+", "?"):
        op = tokens[pos]
        pos += 1
        if op == "*":
            frag = build_star(frag)
        elif op == "+":
            frag = build_plus(frag)
        else:  # '?'
            frag = build_optional(frag)

    return frag, pos


def parse_atom(tokens: list, pos: int) -> tuple:
    """
    Parse a single atom: literal, 'eps', or a parenthesised expression.
    """
    if pos >= len(tokens):
        raise SyntaxError("Unexpected end of expression.")

    tok = tokens[pos]

    if tok == "(":
        pos += 1  # consume '('
        frag, pos = parse_expr(tokens, pos)
        if pos >= len(tokens) or tokens[pos] != ")":
            raise SyntaxError("Missing closing ')'.")
        pos += 1  # consume ')'
        return frag, pos

    if tok == "eps":
        return build_literal("eps"), pos + 1

    if isinstance(tok, str) and len(tok) == 1 and tok.isalnum():
        return build_literal(tok), pos + 1

    raise SyntaxError(f"Unexpected token '{tok}' at position {pos}.")


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def regex_to_nfa(regex: str) -> RegexNFAResult:
    """Parse a regex string and build an NFA via Thompson's construction."""
    _reset_counter()
    try:
        tokens = tokenize(regex)
        if not tokens:
            return RegexNFAResult(nfa=None, error="Empty regex.")

        frag, pos = parse_expr(tokens, 0)

        if pos != len(tokens):
            return RegexNFAResult(
                nfa=None,
                error=f"Parse error: unexpected token at position {pos}.",
            )

        # Collect alphabet (exclude eps)
        alphabet: set[str] = set()
        for sym_map in frag.transitions.values():
            for sym in sym_map:
                if sym != "eps":
                    alphabet.add(sym)

        # Ensure every state has an entry in transitions
        for st in frag.states:
            if st not in frag.transitions:
                frag.transitions[st] = {}

        nfa = Automaton(
            states=frag.states,
            alphabet=alphabet,
            transitions=frag.transitions,
            start_state=frag.start,
            accept_states={frag.accept},
            is_dfa=False,
        )
        return RegexNFAResult(nfa=nfa)

    except SyntaxError as e:
        return RegexNFAResult(nfa=None, error=str(e))
    except Exception as e:
        return RegexNFAResult(nfa=None, error=f"Parse error: {e}")
