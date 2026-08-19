#!/usr/bin/env python3
"""
Automata Lab - One-Command Startup Script
Run this from the project root: python run.py
"""
import os
import sys
import webbrowser
from pathlib import Path

# Add api/ to path so imports work
api_path = Path(__file__).parent / "api"
sys.path.insert(0, str(api_path))

def main():
    """Start the Automata Lab application."""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║             🚀 AUTOMATA LAB - Starting Up...                 ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Import Flask app
    try:
        from api.app import app
    except ImportError:
        try:
            from app import app
        except ImportError:
            print("❌ Error: Could not import Flask app")
            print("   Make sure you're running from the project root")
            sys.exit(1)
    
    # Show startup info
    print("✅ Flask app initialized")
    print("✅ All modules imported successfully")
    print()
    print("=" * 60)
    print("  🌐 Server starting on: http://localhost:5000")
    print("=" * 60)
    print()
    print("  Available Pages:")
    print("    • Simulate:  http://localhost:5000/")
    print("    • Convert:   http://localhost:5000/convert")
    print("    • Minimize:  http://localhost:5000/minimize")
    print("    • Regex:     http://localhost:5000/regex")
    print()
    print("  API Endpoints:")
    print("    • POST /api/simulate")
    print("    • POST /api/convert/nfa-to-dfa")
    print("    • POST /api/minimize")
    print("    • POST /api/regex-to-nfa")
    print("    • GET  /api/presets")
    print("    • GET  /api/presets/<id>")
    print()
    print("  Press Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    # Try to open browser
    try:
        webbrowser.open('http://localhost:5000')
        print("✅ Browser opened automatically")
    except:
        print("⚠️  Could not open browser automatically")
        print("   Open http://localhost:5000 in your browser")
    
    print()
    
    # Start Flask in debug mode
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=True,
    )

if __name__ == '__main__':
    main()
