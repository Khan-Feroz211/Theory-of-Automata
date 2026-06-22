"""
api/index.py — Vercel serverless entrypoint for the DFA/NFA Study Tool.
"""
import os
import sys

# Ensure api/ modules (automata, algorithms, etc.) are importable
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, request, jsonify, render_template

from automata import automaton_to_dict, automaton_from_dict
from algorithms import nfa_to_dfa, nfa_simulate, dfa_simulate, minimize_dfa
from validator import validate_automaton, validate_simulation_input
from presets import get_preset, list_presets
from regex_parser import regex_to_nfa

# Vercel serves static from public/, templates from templates/
_root = os.path.dirname(os.path.dirname(__file__))
app = Flask(
    __name__,
    template_folder=os.path.join(_root, "templates"),
    static_folder=os.path.join(_root, "public", "static"),
    static_url_path="/static",
)

# ── Page routes ──────────────────────────────────────────────────────────────

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/learn/<topic>")
def learn(topic):
    return render_template(f"learn/{topic}.html")

@app.route("/simulate")
def simulate():
    return render_template("simulate.html")

@app.route("/convert")
def convert():
    return render_template("convert.html")

@app.route("/minimize")
def minimize():
    return render_template("minimize.html")

@app.route("/regex")
def regex():
    return render_template("regex.html")

@app.route("/quiz")
def quiz():
    return render_template("quiz.html")

# ── API routes ────────────────────────────────────────────────────────────────

@app.route("/api/simulate", methods=["POST"])
def api_simulate():
    try:
        body = request.get_json(force=True)
        automaton_dict = body.get("automaton", {})
        input_string = body.get("input", "")

        errors = validate_automaton(automaton_dict)
        if errors:
            return jsonify({"error": "; ".join(errors)})

        automaton = automaton_from_dict(automaton_dict)

        errors = validate_simulation_input(automaton, input_string)
        if errors:
            return jsonify({"error": "; ".join(errors)})

        if automaton.is_dfa:
            result = dfa_simulate(automaton, input_string)
        else:
            result = nfa_simulate(automaton, input_string)

        return jsonify({"accepted": result.accepted, "path": result.path, "steps": result.steps})
    except Exception:
        return jsonify({"error": "Internal error. Please try again."})


@app.route("/api/convert/nfa-to-dfa", methods=["POST"])
def api_convert_nfa_to_dfa():
    try:
        body = request.get_json(force=True)
        automaton_dict = body.get("automaton", {})

        errors = validate_automaton(automaton_dict)
        if errors:
            return jsonify({"error": "; ".join(errors)})

        automaton = automaton_from_dict(automaton_dict)
        result = nfa_to_dfa(automaton)
        return jsonify({"dfa": automaton_to_dict(result.dfa), "table": result.table})
    except Exception:
        return jsonify({"error": "Internal error. Please try again."})


@app.route("/api/minimize", methods=["POST"])
def api_minimize():
    try:
        body = request.get_json(force=True)
        automaton_dict = body.get("automaton", {})

        errors = validate_automaton(automaton_dict)
        if errors:
            return jsonify({"error": "; ".join(errors)})

        automaton = automaton_from_dict(automaton_dict)

        if not automaton.is_dfa:
            return jsonify({"error": "Please convert to DFA before minimizing."})

        result = minimize_dfa(automaton)
        if result.error:
            return jsonify({"error": result.error})

        table_json = {f"{p},{q}": v for (p, q), v in result.table.items()}
        return jsonify({
            "minimized_dfa": automaton_to_dict(result.minimized_dfa),
            "table": table_json,
            "equivalence_classes": [sorted(list(cls)) for cls in result.equivalence_classes],
            "already_minimal": result.already_minimal,
        })
    except Exception:
        return jsonify({"error": "Internal error. Please try again."})


@app.route("/api/regex-to-nfa", methods=["POST"])
def api_regex_to_nfa():
    try:
        body = request.get_json(force=True)
        regex = body.get("regex", "")
        result = regex_to_nfa(regex)
        if result.error:
            return jsonify({"error": result.error})
        return jsonify({"nfa": automaton_to_dict(result.nfa)})
    except Exception:
        return jsonify({"error": "Internal error. Please try again."})


@app.route("/api/presets", methods=["GET"])
def api_presets():
    return jsonify({"presets": list_presets()})


@app.route("/api/presets/<preset_id>", methods=["GET"])
def api_preset_by_id(preset_id):
    automaton_dict = get_preset(preset_id)
    if automaton_dict is None:
        return jsonify({"error": "Preset not found"}), 404
    return jsonify(automaton_dict)


@app.errorhandler(400)
def bad_request(e):
    return jsonify({"message": "Bad request"}), 400

@app.errorhandler(404)
def not_found(e):
    return jsonify({"message": "Not found"}), 404


if __name__ == "__main__":
    app.run(debug=True)
