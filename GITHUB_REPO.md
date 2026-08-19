# 🚀 Automata Lab Repository Setup

## About This Repository

**Automata Lab** is an interactive web application for teaching finite automata theory. It features four core tools:
- 🎯 DFA/NFA string simulation with step-through visualization
- 🔄 NFA-to-DFA conversion with subset construction
- ✂️ DFA minimization using table-filling algorithm
- 🔤 Regex-to-NFA conversion using Thompson's construction

## Repository Contents

```
automata-lab/
├── app.py                    # Main Flask application (ONE COMMAND STARTUP)
├── run.py                    # Startup script with browser auto-open
├── setup.ps1                 # Windows setup script
├── requirements.txt          # Python dependencies
├── vercel.json              # Deployment configuration
├── .gitignore               # Git ignore rules
│
├── api/                      # Backend (Python/Flask)
│   ├── algorithms.py        # Core algorithms
│   ├── automata.py          # Data models
│   ├── regex_parser.py      # Thompson's construction
│   ├── validator.py         # Input validation
│   ├── presets.py           # 5 example automata
│   └── tests/               # Property-based tests
│
├── templates/               # HTML templates
│   ├── base.html           # Base layout
│   ├── index.html          # Simulate page
│   ├── convert.html        # Convert page
│   ├── minimize.html       # Minimize page
│   └── regex.html          # Regex page
│
├── static/                  # Frontend assets
│   ├── css/style.css       # Premium design system
│   └── js/
│       ├── graph.js        # vis.js integration
│       ├── simulate.js     # Simulate logic
│       ├── convert.js      # Convert logic
│       ├── minimize.js     # Minimize logic
│       └── regex.js        # Regex logic
│
└── docs/                    # Documentation
    ├── README.md            # Full documentation
    ├── QUICK_START.md       # Installation guide
    ├── DEPLOY.md            # Deployment options
    └── ...more guides
```

## Quick Start (One Command!)

```bash
# Install dependencies
python -m pip install -r requirements.txt

# Run the app (auto-opens browser)
python run.py

# Or just use Flask
python app.py
```

Opens automatically at: **http://localhost:5000** ✨

## On Windows?

```powershell
# Run setup script
.\setup.ps1

# Then:
python run.py
```

## Features

### ✅ Backend (100% Complete)
- 6 core algorithms (epsilon-closure, NFA/DFA simulation, subset construction, minimization, Thompson's)
- 8 property-based correctness tests (1600+ examples)
- 6 API endpoints
- 5 preset automata
- Comprehensive input validation

### ✅ Frontend Design (100% Complete)
- Premium CSS design system
- Dark sidebar + light main layout
- Responsive (mobile to desktop)
- Professional Slate/Teal/Amber palette
- Micro-interactions and smooth transitions

### ⏳ Frontend Interactivity (50% Complete)
- HTML structure ready
- JavaScript event handlers need implementation
- API integration ready

## API Endpoints

```
POST /api/simulate              # Simulate string on automaton
POST /api/convert/nfa-to-dfa   # Convert NFA to DFA
POST /api/minimize              # Minimize DFA
POST /api/regex-to-nfa          # Build NFA from regex
GET  /api/presets               # List all presets
GET  /api/presets/<id>          # Get specific preset
```

## Deployment

### Deploy to Vercel (Recommended)

```bash
npm install -g vercel
vercel
```

**OR** use the Vercel web interface to import this GitHub repo.

### Deploy to GitHub Pages

Frontend only (requires backend on separate server):

```bash
mkdir docs
cp -r templates/* docs/
cp -r static/* docs/
git add docs/
git commit -m "Add static site"
git push
```

Then enable GitHub Pages in repo settings.

See [DEPLOY.md](DEPLOY.md) for full deployment options.

## Status

| Component | Status |
|-----------|--------|
| Backend | ✅ 100% Complete |
| Frontend Design | ✅ 100% Complete |
| Frontend Interactivity | ⏳ 50% (structure ready, JS needed) |
| Documentation | ✅ 100% Complete |
| Tests | ✅ 100% Complete |

**Overall: 70% Complete → Ready for Final Sprint**

## What's Next?

1. **Implement JavaScript** (9-14 hours)
   - `simulate.js` - Step-through logic
   - `convert.js` - Conversion UI
   - `minimize.js` - Minimization UI
   - `regex.js` - Regex builder

2. **Test Everything** (2-3 hours)
   - Manual verification
   - All presets
   - Responsiveness

3. **Deploy** (1 hour)
   - Push to GitHub
   - Deploy to Vercel/GitHub Pages

## Technologies Used

**Backend**:
- Python 3.10+
- Flask 3.0.3
- Hypothesis (property-based testing)
- Pytest

**Frontend**:
- HTML5
- CSS3 (custom design system)
- Vanilla JavaScript
- Vis.js (graph visualization)

**DevOps**:
- Git & GitHub
- Vercel (deployment)
- Python venv (virtual environment)

## Documentation

Start here:
- 📖 [START_HERE.md](START_HERE.md) - Entry point
- 📚 [README.md](README.md) - Full documentation
- 🚀 [QUICK_START.md](QUICK_START.md) - Installation
- 💻 [CODE_EXAMPLES.md](CODE_EXAMPLES.md) - Implementation reference
- 🎨 [DESIGN_PHILOSOPHY.md](DESIGN_PHILOSOPHY.md) - Design rationale
- 📦 [DEPLOY.md](DEPLOY.md) - Deployment guide
- ✅ [CHECKLIST.md](CHECKLIST.md) - Task tracking

## Contributing

To contribute:

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - see LICENSE file

## Authors

- 🎓 TOA Project Team
- 🎨 UI/UX by Premium Design System
- 🧪 Property-based testing via Hypothesis

## Questions?

- 📖 Check [START_HERE.md](START_HERE.md)
- 💬 Open an Issue
- 📧 Read documentation in /docs

## Quick Links

- 🌐 [Live Demo](https://automata-lab.vercel.app) (when deployed)
- 📚 [Full Docs](docs/)
- 🐛 [Bug Reports](https://github.com/yourname/automata-lab/issues)
- ✨ [Feature Requests](https://github.com/yourname/automata-lab/discussions)

---

**Status**: 🟡 70% Complete (MVP Ready)  
**Next**: Implement Frontend JavaScript (9-14 hours)  
**Then**: Deploy! 🚀

Made with ❤️ for teaching automata theory.
