# Deployment Guide — Automata Lab

## Is This Static or Dynamic?

### Answer: **HYBRID**

- **Frontend**: Pure static HTML/CSS/JavaScript (can be deployed to GitHub Pages)
- **Backend**: Dynamic Python Flask API (requires server)

### Current Architecture
```
Frontend (Static):
  ✅ HTML templates
  ✅ CSS stylesheets
  ✅ JavaScript files
  → Can run on GitHub Pages

Backend (Dynamic):
  ✅ Python algorithms
  ✅ Flask API endpoints
  ✅ JSON request/response
  → Requires backend server (Vercel, Heroku, etc.)
```

---

## Quick Start (One Command)

### Option 1: Using run.py (Recommended - Auto-Opens Browser)
```bash
cd d:\TOA pbl
python run.py
```
Opens automatically at `http://localhost:5000` ✨

### Option 2: Using app.py
```bash
cd d:\TOA pbl
python app.py
```

### Option 3: Using Flask directly
```bash
cd d:\TOA pbl
flask run
```

---

## Deployment Options

### Option A: Full Stack Deployment (Recommended)

#### Deploy to **Vercel** (Backend + Frontend)
**Easiest option - backend and frontend together**

```bash
# 1. Install Vercel CLI
npm install -g vercel

# 2. From project root
vercel

# 3. Follow prompts
# Settings:
#   - Framework: Flask
#   - Root: ./
#   - Build Command: (leave blank)
#   - Start Command: python app.py
```

**Files needed**:
- ✅ `app.py` - Main Flask app (already created)
- ✅ `vercel.json` - Deployment config (already exists)
- ✅ `requirements.txt` - Python dependencies

**Result**: Full app at `https://yourusername-automata-lab.vercel.app`

---

#### Deploy to **Heroku** (Backend + Frontend)

```bash
# 1. Install Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# 2. Login
heroku login

# 3. Create app
heroku create your-automata-lab

# 4. Add Python buildpack
heroku buildpacks:add heroku/python

# 5. Deploy
git push heroku main

# 6. Open
heroku open
```

---

### Option B: Frontend-Only Deployment (GitHub Pages)

**Split approach**: Frontend on GitHub Pages, Backend on separate server

#### For Frontend Only:

1. **Create minimal HTML files** that call remote API:

```html
<!-- templates/index.html (modified for remote API) -->
<script>
  // Point to remote API instead of localhost
  const API_BASE = "https://api.automata-lab.com";
  
  async function simulate() {
    const response = await fetch(`${API_BASE}/api/simulate`, {
      method: 'POST',
      body: JSON.stringify(automatonData)
    });
    // ... rest of code
  }
</script>
```

2. **Build static site**:
```bash
# Copy templates to docs/
mkdir -p docs
cp -r templates/* docs/
cp -r static/* docs/
```

3. **Push to GitHub**:
```bash
git add docs/
git commit -m "Add static site for GitHub Pages"
git push origin main
```

4. **Enable GitHub Pages**:
   - Go to Settings → Pages
   - Source: `main` branch, `docs/` folder
   - URL: `https://username.github.io/automata-lab`

**⚠️ Limitation**: Still needs backend API running somewhere (Vercel, Heroku, etc.)

---

### Option C: Fully Static (No Backend)

**Not recommended** - Would require compiling Python to WebAssembly or using a client-side implementation. Not practical.

---

## Recommended Deployment Strategy

### Best: **Vercel Full Stack**
```
Frontend (HTML/CSS/JS) → Vercel CDN
                ↓
Backend (Flask/Python) → Vercel Serverless
                ↓
All on one domain
```

**Why**:
- ✅ Easiest setup
- ✅ No CORS issues
- ✅ Free tier available
- ✅ Auto-deploys from GitHub
- ✅ Single domain

**Setup**:
1. Push to GitHub
2. Connect to Vercel
3. `vercel.json` handles everything

---

## Current Repository Status

### ✅ What's Ready to Push
```
d:\TOA pbl\
├── app.py               ✅ Ready (Flask app)
├── run.py              ✅ Ready (startup script)
├── requirements.txt    ✅ Ready (dependencies)
├── vercel.json         ✅ Ready (Vercel config)
├── api/                ✅ Ready (algorithms)
├── templates/          ✅ Ready (HTML)
├── static/             ✅ Ready (CSS/JS)
└── tests/              ✅ Ready (test suite)
```

### ⏳ What Needs Frontend JavaScript
```
static/js/
├── simulate.js         ⏳ Needs implementation
├── convert.js          ⏳ Needs implementation
├── minimize.js         ⏳ Needs implementation
└── regex.js            ⏳ Needs implementation
```

---

## GitHub Deployment Steps

### 1. Initialize Git Repository

```bash
cd d:\TOA pbl

# Initialize git
git init

# Add all files
git add .

# Initial commit
git commit -m "Initial commit: Automata Lab MVP"
```

### 2. Create GitHub Repository

1. Go to **github.com**
2. Click "New repository"
3. Name: `automata-lab`
4. Description: "Interactive DFA/NFA simulator with Thompson's construction"
5. Public (recommended)
6. Click "Create repository"

### 3. Push to GitHub

```bash
# Add remote
git remote add origin https://github.com/YOUR_USERNAME/automata-lab.git

# Rename branch if needed
git branch -M main

# Push
git push -u origin main
```

### 4. Verify Upload

Visit: `https://github.com/YOUR_USERNAME/automata-lab`

You should see:
- ✅ All source files
- ✅ `README.md`
- ✅ `requirements.txt`
- ✅ `app.py`
- ✅ Project structure

---

## Deploy to Vercel from GitHub

### 1. Go to Vercel.com
- Sign up (free)
- Import repository from GitHub

### 2. Configure Project
```
Framework: Flask
Root: ./
Build: (default)
```

### 3. Environment Variables (if needed)
Leave blank for now

### 4. Deploy
Click "Deploy"

**Result**: 
- ✅ App deployed
- ✅ Gets automatic URL
- ✅ Auto-redeploys on push to main

---

## Making It Fully Static (Alternative)

If you want GitHub Pages WITHOUT backend:

1. **Implement algorithms in JavaScript**:
```javascript
// static/js/algorithms.js
function epsilonClosure(nfa, states) {
  // Implement in JS instead of Python
}
```

2. **Build static HTML**:
```bash
npm install
npm run build  # Generates static HTML
```

3. **Deploy to GitHub Pages**:
```bash
git add docs/
git push origin main
```

---

## Troubleshooting Deployments

### "Module not found" on Vercel
- ✅ Check `requirements.txt` has all imports
- ✅ Verify `api/` folder exists
- ✅ Check `sys.path` in `app.py`

### CORS errors in browser
- ✅ Add `flask-cors` to requirements.txt
- ✅ Add `CORS(app)` in `app.py` (already done)

### Static files not loading
- ✅ Check `static_folder` path in Flask
- ✅ Verify `static/css/style.css` exists
- ✅ Check `static/js/` files exist

### Port already in use
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <number> /F
```

---

## Current Status

### ✅ Ready to Deploy Right Now
- Backend: Full Flask app with API
- Frontend: HTML/CSS ready
- Database: None (stateless)
- Static files: CSS and JS included

### ⏳ Before Full Production
- Implement JavaScript interactivity (9-14 hours)
- Run full test suite
- Manual testing on all pages
- Test on Vercel staging

---

## Next Steps

### Option 1: Deploy Now (API Only)
```bash
vercel
# Endpoint at: https://yourapp.vercel.app/api/presets
```

### Option 2: Deploy After JavaScript
```bash
# Complete simulate.js, convert.js, etc.
# Then:
vercel
# Full app at: https://yourapp.vercel.app
```

### Option 3: GitHub Pages + Separate Backend
```bash
# Frontend on GitHub Pages
# Backend on Vercel/Heroku
# Modified JS to point to remote API
```

---

## Summary

| Aspect | Status |
|--------|--------|
| Backend | ✅ Ready to deploy |
| Frontend HTML/CSS | ✅ Ready |
| Frontend JS | ⏳ Needs implementation |
| GitHub Ready | ✅ Yes |
| Vercel Ready | ✅ Yes |
| GitHub Pages Ready | ⚠️ Partial (no interactivity yet) |

**Recommendation**: Deploy to Vercel after JavaScript implementation (~2 hours after JS is done).

---

## One More Thing...

### Make Everything Work with One Command

The `run.py` script already does this! Just:

```bash
python run.py
```

✨ Auto-opens browser, shows startup info, ready to go!

---

For more help, see:
- `README.md` - Full documentation
- `QUICK_START.md` - Installation guide
- `START_HERE.md` - Entry point
