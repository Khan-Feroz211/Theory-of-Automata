"""
Automata Lab - Flask Application

Run this app:
  python run.py    (with browser auto-open)
  python app.py    (basic startup)
"""
import os
import sys
from pathlib import Path

# Add api/ to path for imports
api_dir = Path(__file__).parent / "api"
sys.path.insert(0, str(api_dir))

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

# Import algorithms and utilities
from automata import automaton_to_dict, automaton_from_dict
from algorithms import nfa_to_dfa, nfa_simulate, dfa_simulate, minimize_dfa
from validator import validate_automaton, validate_simulation_input
from presets import get_preset, list_presets
from regex_parser import regex_to_nfa

# Create Flask app
root_dir = Path(__file__).parent
app = Flask(
    __name__,
    template_folder=str(root_dir / "templates"),
    static_folder=str(root_dir / "static"),
    static_url_path="/static",
)

# Enable CORS for API calls
CORS(app)

# Configuration
app.config['JSON_SORT_KEYS'] = False
INTERNAL_ERROR_MESSAGE = "Internal error. Please try again."

# ═══════════════════════════════════════════════════════════════════════════
# PAGE ROUTES
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/", methods=["GET"])
def home():
    """Home page - Simulate tool"""
    return render_template("index.html")

@app.route("/simulate", methods=["GET"])
def simulate_page():
    """Simulate page (alias)"""
    return render_template("index.html")

@app.route("/convert", methods=["GET"])
def convert():
    """NFA to DFA conversion page"""
    return render_template("convert.html")

@app.route("/minimize", methods=["GET"])
def minimize():
    """DFA minimization page"""
    return render_template("minimize.html")

@app.route("/regex", methods=["GET"])
def regex():
    """Regex to NFA page"""
    return render_template("regex.html")

# ═══════════════════════════════════════════════════════════════════════════
# API ROUTES
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/simulate", methods=["POST"])
def api_simulate():
    """Simulate string on automaton"""
    try:
        body = request.get_json(force=True)
        automaton_dict = body.get("automaton", {})
        input_string = body.get("input", "")

        # Validate
        errors = validate_automaton(automaton_dict)
        if errors:
            return jsonify({"error": "; ".join(errors)}), 400

        automaton = automaton_from_dict(automaton_dict)
        errors = validate_simulation_input(automaton, input_string)
        if errors:
            return jsonify({"error": "; ".join(errors)}), 400

        # Simulate
        if automaton.is_dfa:
            result = dfa_simulate(automaton, input_string)
        else:
            result = nfa_simulate(automaton, input_string)

        return jsonify({
            "accepted": result.accepted,
            "path": result.path,
            "steps": result.steps
        })
    except Exception as e:
        return jsonify({"error": INTERNAL_ERROR_MESSAGE}), 500


@app.route("/api/convert/nfa-to-dfa", methods=["POST"])
def api_convert():
    """Convert NFA to DFA"""
    try:
        body = request.get_json(force=True)
        automaton_dict = body.get("automaton", {})

        errors = validate_automaton(automaton_dict)
        if errors:
            return jsonify({"error": "; ".join(errors)}), 400

        automaton = automaton_from_dict(automaton_dict)
        result = nfa_to_dfa(automaton)

        return jsonify({
            "dfa": automaton_to_dict(result.dfa),
            "table": result.table
        })
    except Exception as e:
        return jsonify({"error": INTERNAL_ERROR_MESSAGE}), 500


@app.route("/api/minimize", methods=["POST"])
def api_minimize():
    """Minimize DFA"""
    try:
        body = request.get_json(force=True)
        automaton_dict = body.get("automaton", {})

        errors = validate_automaton(automaton_dict)
        if errors:
            return jsonify({"error": "; ".join(errors)}), 400

        automaton = automaton_from_dict(automaton_dict)

        if not automaton.is_dfa:
            return jsonify({"error": "Please convert to DFA before minimizing."}), 400

        result = minimize_dfa(automaton)
        if result.error:
            return jsonify({"error": result.error}), 400

        table_json = {f"{p},{q}": v for (p, q), v in result.table.items()}

        return jsonify({
            "minimized_dfa": automaton_to_dict(result.minimized_dfa),
            "table": table_json,
            "equivalence_classes": [sorted(list(cls)) for cls in result.equivalence_classes],
            "already_minimal": result.already_minimal,
        })
    except Exception as e:
        return jsonify({"error": INTERNAL_ERROR_MESSAGE}), 500


@app.route("/api/regex-to-nfa", methods=["POST"])
def api_regex_to_nfa():
    """Convert regex to NFA"""
    try:
        body = request.get_json(force=True)
        regex = body.get("regex", "")

        result = regex_to_nfa(regex)
        if result.error:
            return jsonify({"error": result.error}), 400

        return jsonify({
            "nfa": automaton_to_dict(result.nfa)
        })
    except Exception as e:
        return jsonify({"error": INTERNAL_ERROR_MESSAGE}), 500


@app.route("/api/presets", methods=["GET"])
def api_presets():
    """List all presets"""
    return jsonify({"presets": list_presets()})


@app.route("/api/presets/<preset_id>", methods=["GET"])
def api_preset_by_id(preset_id):
    """Get specific preset"""
    automaton_dict = get_preset(preset_id)
    if automaton_dict is None:
        return jsonify({"error": "Preset not found"}), 404
    return jsonify(automaton_dict)


# ═══════════════════════════════════════════════════════════════════════════
# ERROR HANDLERS
# ═══════════════════════════════════════════════════════════════════════════

@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": "Bad request"}), 400

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({"error": "Internal server error"}), 500


# ═══════════════════════════════════════════════════════════════════════════
# RUN
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║                   🚀 AUTOMATA LAB STARTUP                    ║
╚══════════════════════════════════════════════════════════════╝
    """)
    print("✅ Flask app running on http://localhost:5000")
    print("   Press Ctrl+C to stop")
    print()
    
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        use_reloader=True,
    )
