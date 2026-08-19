# 🌐 Deploy to GitHub Pages — Complete Guide

**Automata Lab on GitHub Pages: Two Approaches**

---

## The Challenge

Automata Lab has two parts:
- **Frontend**: HTML/CSS/JavaScript (✅ Can go on GitHub Pages)
- **Backend**: Python Flask API (❌ Cannot go on GitHub Pages directly)

---

## Option 1: GitHub Pages + Separate Backend (RECOMMENDED)

**Approach**: Frontend on GitHub Pages, Backend on Vercel/Heroku

### Architecture
```
GitHub Pages (Static Frontend)
    ↓ API calls to ↓
Vercel/Heroku (Python Backend)
```

### Step 1: Deploy Backend to Vercel

```bash
# Install Vercel CLI
npm install -g vercel

# From project root
vercel

# Follow prompts:
# - Framework: Flask
# - Build: (leave blank)
# - Start: python app.py

# You'll get: https://your-app.vercel.app/api/presets
```

### Step 2: Update Frontend to Use Remote API

Edit `static/js/simulate.js` (and other JS files):

```javascript
// Change this:
const API_BASE = "http://localhost:5000";

// To this:
const API_BASE = "https://your-app.vercel.app";  // Your Vercel URL
```

Do the same for all JS files:
- `static/js/simulate.js`
- `static/js/convert.js`
- `static/js/minimize.js`
- `static/js/regex.js`

### Step 3: Build Static Site

```bash
# Create docs folder for GitHub Pages
mkdir -p docs

# Copy static files
Copy-Item -Path templates -Destination docs -Recurse
Copy-Item -Path static -Destination docs -Recurse

# Or on Unix:
cp -r templates/* docs/
cp -r static/* docs/
```

### Step 4: Update HTML to Fix Paths

In `docs/index.html`, `docs/convert.html`, etc.:

```html
<!-- Change from: -->
<link rel="stylesheet" href="/static/css/style.css">
<script src="/static/js/graph.js"></script>

<!-- To: -->
<link rel="stylesheet" href="static/css/style.css">
<script src="static/js/graph.js"></script>
```

(Remove leading slash for relative paths)

### Step 5: Commit Static Site

```powershell
git add docs/
git commit -m "Add static site for GitHub Pages"
git push origin main
```

### Step 6: Enable GitHub Pages

1. Go to GitHub repo Settings
2. Scroll to "Pages" section
3. Source: `main` branch
4. Folder: `/docs`
5. Click Save

**You'll get**: `https://username.github.io/automata-lab`

---

## Option 2: GitHub Pages Only (Frontend Limited)

**WARNING**: No backend API - won't have full functionality!

### What Works:
- ✅ UI displays
- ✅ Forms appear
- ✅ Graphs render (but no algorithm results)
- ❌ Buttons don't work (no API)

### What Doesn't Work:
- ❌ Simulate button (no backend)
- ❌ Convert button (no backend)
- ❌ Minimize button (no backend)
- ❌ Regex button (no backend)

**Not recommended unless you implement algorithms in JavaScript!**

---

## Option 3: Full Static Implementation (Advanced)

**Implement all algorithms in JavaScript instead of Python**

### Requires:
- ❌ Rewrite 2500+ lines of Python → JavaScript
- ❌ Reimplement all 6 algorithms
- ❌ Rewrite all tests
- ⏳ 40+ hours of work

**Not recommended** - Python implementation is superior

---

## BEST APPROACH: Option 1 ⭐

**Frontend**: GitHub Pages (free, fast, always on)  
**Backend**: Vercel (free tier, auto-deploys, serverless)

---

## Complete Step-by-Step for Option 1

### Phase 1: Deploy Backend

```powershell
# 1. Deploy to Vercel
npm install -g vercel
vercel

# 2. Copy the URL you get (e.g., https://automata-lab-abc123.vercel.app)
```

### Phase 2: Update Frontend Config

Create `config.js` in `static/`:

```javascript
// static/js/config.js
const CONFIG = {
  // Development
  DEV_API: "http://localhost:5000",
  
  // Production (GitHub Pages + Vercel)
  PROD_API: "https://automata-lab-abc123.vercel.app"  // Your Vercel URL
};

// Detect environment
const API_BASE = window.location.hostname === "localhost" 
  ? CONFIG.DEV_API 
  : CONFIG.PROD_API;
```

Then in all JS files:

```javascript
// Instead of hardcoding:
// const API_BASE = "/api";

// Use the config:
// const API_BASE = "http://localhost:5000";

// Import from config
// (or include script tag first)
```

Actually, simpler approach - just one file:

Create `static/js/api.js`:

```javascript
// Detect if we're on GitHub Pages or localhost
const isLocal = window.location.hostname === 'localhost' || 
                window.location.hostname === '127.0.0.1';

const API_BASE = isLocal 
  ? 'http://localhost:5000' 
  : 'https://YOUR-VERCEL-URL.vercel.app';

// Export for use in other files
window.API_BASE = API_BASE;
```

Include in all templates:

```html
<script src="static/js/api.js"></script>
<script src="static/js/simulate.js"></script>
```

### Phase 3: Build Static Site

```powershell
# Create docs directory
mkdir -p docs

# Copy everything (Windows)
Copy-Item -Path templates -Destination docs -Recurse -Force
Copy-Item -Path static -Destination docs -Recurse -Force

# Or (PowerShell):
Get-ChildItem -Path templates -Recurse | 
  Copy-Item -Destination { Join-Path docs $_.FullName.Substring($PSScriptRoot.Length) } -Force

# Or just copy manually:
# 1. Copy templates folder to docs
# 2. Copy static folder to docs
```

### Phase 4: Fix Relative Paths

In all HTML files in `docs/`:

```html
<!-- OLD (won't work on GitHub Pages) -->
<link rel="stylesheet" href="/static/css/style.css">
<script src="/static/js/graph.js"></script>

<!-- NEW (relative paths) -->
<link rel="stylesheet" href="static/css/style.css">
<script src="static/js/graph.js"></script>
```

Quick sed/replace commands:

```powershell
# In docs/index.html and all HTML files:
(Get-Content docs/index.html) -replace 'href="/', 'href="' | Set-Content docs/index.html
(Get-Content docs/index.html) -replace 'src="/', 'src="' | Set-Content docs/index.html
```

### Phase 5: Push to GitHub

```powershell
git add docs/
git commit -m "Add GitHub Pages static site with remote API"
git push origin main
```

### Phase 6: Enable GitHub Pages

1. Settings → Pages
2. Source: main / docs
3. Save
4. Wait 2-5 minutes
5. Visit: `https://username.github.io/automata-lab` ✅

---

## Testing Both Environments

### Local Development
```bash
python run.py
# Opens http://localhost:5000
# JS automatically uses localhost:5000
```

### GitHub Pages Production
```
https://username.github.io/automata-lab
# JS automatically uses Vercel API
```

---

## File Structure After Setup

```
automata-lab/
├── app.py                      # Backend (on Vercel)
├── api/                        # Backend (on Vercel)
├── templates/                  # Source
├── static/                     # Source
│   ├── css/style.css
│   ├── js/
│   │   ├── api.js             # NEW: API endpoint config
│   │   ├── graph.js
│   │   └── ...
│   └── ...
└── docs/                       # GitHub Pages (copied from templates + static)
    ├── index.html
    ├── convert.html
    ├── minimize.html
    ├── regex.html
    └── static/
        ├── css/style.css
        └── js/
            ├── api.js
            └── ...
```

---

## Deployment URLs

### Development (Local)
- Frontend: `http://localhost:5000`
- Backend: `http://localhost:5000/api/presets`
- API auto-detected ✅

### Production (GitHub Pages + Vercel)
- Frontend: `https://username.github.io/automata-lab`
- Backend: `https://your-app.vercel.app/api/presets`
- API configured in `static/js/api.js`

---

## Cost Analysis

| Option | Cost | Pros | Cons |
|--------|------|------|------|
| **Option 1: GitHub Pages + Vercel** | $0 | ✅ Free, ✅ Production-ready, ✅ Easy | Split infrastructure |
| **Option 1b: Full Vercel** | $0 | ✅ Simple, ✅ All in one place | Overkill for static |
| **Option 2: GitHub Pages Only** | $0 | ✅ Simple | ❌ No functionality |
| **Custom Server** | $5-50/mo | ✅ Full control | ❌ Paid |

---

## Step-by-Step Implementation

### TODAY (Right Now)

**Step 1**: Create `static/js/api.js`

```javascript
// Detect environment and set API base URL
const isLocal = window.location.hostname === 'localhost' || 
                window.location.hostname === '127.0.0.1';

const API_BASE = isLocal 
  ? 'http://localhost:5000' 
  : 'https://automata-lab-abc123.vercel.app';  // Replace with your Vercel URL

console.log('API Base:', API_BASE);
console.log('Environment:', isLocal ? 'Local' : 'Production');
```

**Step 2**: Create `docs/.nojekyll` (tells GitHub Pages not to process as Jekyll)

```
(empty file)
```

**Step 3**: Manual build for now

```powershell
# Later, after pushing to GitHub:
mkdir docs
# Manually copy templates to docs/
# Manually copy static to docs/
# Fix relative paths (remove leading /)
```

### NEXT (After JavaScript Implementation)

**Step 4**: Deploy backend to Vercel

```bash
vercel
```

**Step 5**: Update API_BASE in `static/js/api.js`

**Step 6**: Build static site for GitHub Pages

**Step 7**: Enable GitHub Pages in Settings

---

## Automated GitHub Pages Build (Future)

Later, you could add GitHub Actions to auto-build:

```yaml
# .github/workflows/build.yml
name: Build GitHub Pages

on:
  push:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Copy to docs
        run: |
          mkdir -p docs
          cp -r templates/* docs/
          cp -r static/* docs/
      - name: Fix paths
        run: |
          sed -i 's|href="/|href="|g' docs/*.html
          sed -i 's|src="/|src="|g' docs/*.html
      - name: Commit
        run: |
          git add docs/
          git commit -m "Update GitHub Pages" || true
          git push
```

---

## Quick Commands Summary

```powershell
# 1. Deploy backend to Vercel
vercel

# 2. Create docs folder
mkdir docs

# 3. Copy files (manually or with script)
Copy-Item -Path templates -Destination docs -Recurse
Copy-Item -Path static -Destination docs -Recurse

# 4. Fix paths (remove leading /)
# Edit HTML files manually or use sed

# 5. Create .nojekyll
"" | Out-File -FilePath docs/.nojekyll

# 6. Commit and push
git add docs/
git commit -m "Add GitHub Pages"
git push origin main

# 7. Enable in GitHub Settings (Settings → Pages → main/docs)
```

---

## Final Result

✅ **Two URLs**:
1. **GitHub Pages** (Frontend): `https://username.github.io/automata-lab`
2. **Vercel** (Backend): `https://automata-lab.vercel.app/api/presets`

✅ **Fully functional**:
- Frontend served from GitHub Pages (free CDN)
- Backend API from Vercel (free serverless)
- All features working
- Zero cost

✅ **Auto-deploy**:
- Push to GitHub → Pages auto-updates
- Push to GitHub → Vercel auto-deploys (if connected)

---

## Recommendation

**Use OPTION 1** ⭐⭐⭐

- Free
- Fast
- Production-ready
- Easy to maintain
- Best of both worlds

---

## Need Help?

1. Deploy backend first: `vercel`
2. Get the URL: `https://your-app.vercel.app`
3. Update `api.js` with that URL
4. Build static site in `docs/`
5. Enable GitHub Pages
6. Test at `https://username.github.io/automata-lab`

**Done!** 🎉

