# 🔧 QUICK COMMAND REFERENCE

Copy-paste these commands to deploy Automata Lab.

---

## 1️⃣ START APP LOCALLY

### Windows
```powershell
cd "d:\TOA pbl"
python run.py
```

### Mac/Linux
```bash
cd ~/TOA_pbl
python run.py
```

**Result**: Opens http://localhost:5000 ✨

---

## 2️⃣ PUSH TO GITHUB

### First Time Setup
```bash
cd "d:\TOA pbl"
git config --global user.name "Your Name"
git config --global user.email "your@email.com"
```

### Commit and Push
```bash
git add .
git commit -m "Initial commit: Automata Lab MVP"
git remote add origin https://github.com/YOUR_USERNAME/automata-lab.git
git branch -M main
git push -u origin main
```

**Replace**: `YOUR_USERNAME` with your GitHub username

---

## 3️⃣ DEPLOY TO VERCEL (OPTION A - EASIEST)

### One-Command Deploy
```bash
npm install -g vercel
cd "d:\TOA pbl"
vercel
```

**Follow prompts**:
- Framework: Flask
- Build: (leave blank)
- Start: `python app.py`

**Result**: App at `https://your-app.vercel.app` 🎉

---

## 4️⃣ DEPLOY TO GITHUB PAGES (OPTION B - RECOMMENDED)

### Phase 1: Backend to Vercel
```bash
vercel
# Get your URL: https://your-app.vercel.app
```

### Phase 2: Create Static Site
```bash
mkdir docs
# Manually copy templates to docs/
# Manually copy static to docs/
# Edit HTML files: change href="/" to href=""
# Edit HTML files: change src="/" to src=""
```

### Phase 3: Create Jekyll Ignore
```bash
# On Windows:
"" | Out-File -FilePath docs/.nojekyll

# On Mac/Linux:
touch docs/.nojekyll
```

### Phase 4: Commit and Push
```bash
git add docs/
git commit -m "Add GitHub Pages"
git push origin main
```

### Phase 5: Enable in GitHub
1. Go to Settings → Pages
2. Source: main / docs
3. Save

**Result**: 
- Frontend: `https://username.github.io/automata-lab`
- Backend: `https://your-app.vercel.app`

---

## 📦 INSTALL DEPENDENCIES

### Python (Backend)
```bash
pip install -r requirements.txt
```

### Node/NPM (For Vercel CLI)
```bash
# Download from nodejs.org
# Or use:
choco install nodejs  # Windows (if you have chocolatey)
brew install node    # Mac
apt install nodejs   # Linux
```

### Check Installations
```bash
python --version     # Should be 3.10+
pip --version       # Should work
npm --version       # Should be 8.0+
git --version       # Should be 2.x+
```

---

## 🧪 RUN TESTS

### All Tests
```bash
pytest tests/ -v
```

### Specific Test File
```bash
pytest tests/test_algorithms.py -v
pytest tests/test_regex_parser.py -v
pytest tests/test_validator.py -v
```

### With Coverage
```bash
pytest tests/ --cov=api -v
```

---

## 🔍 HELPFUL INFO

### View Current Config
```bash
git remote -v                    # Show GitHub remote
git status                       # Show staged files
git log --oneline -5             # Show recent commits
vercel --version                 # Check Vercel CLI version
```

### Check Ports
```bash
# Windows
netstat -ano | findstr :5000

# Mac/Linux
lsof -i :5000
```

### Kill Process on Port 5000
```bash
# Windows
taskkill /PID <number> /F

# Mac/Linux
kill -9 <PID>
```

---

## 📝 ENVIRONMENT CONFIG

### Create .env (Optional)
```bash
# .env file (not needed for GitHub Pages/Vercel)
FLASK_ENV=production
FLASK_DEBUG=False
```

### Use in app.py
```python
import os
from dotenv import load_dotenv

load_dotenv()
DEBUG = os.getenv('FLASK_DEBUG', True)
```

---

## 🚀 FULL DEPLOYMENT WORKFLOW

### Step 1: Local Testing
```bash
python run.py
# Test at http://localhost:5000
```

### Step 2: Commit Changes
```bash
git add .
git commit -m "Complete: [feature description]"
git push origin main
```

### Step 3: Deploy Backend
```bash
vercel
# Copy URL
```

### Step 4: Build Frontend (Option B only)
```bash
mkdir docs
# Copy files manually
# Fix paths
```

### Step 5: Enable GitHub Pages
```bash
# GitHub Settings → Pages
# Select main / docs
```

### Step 6: Verify Deployment
```bash
# Option A: Visit https://your-app.vercel.app
# Option B: Visit https://username.github.io/automata-lab
# Test all features
```

---

## 🐛 DEBUGGING

### View Flask Logs
```bash
python app.py
# Logs will show in terminal
```

### Check API from Terminal
```bash
# Windows
curl http://localhost:5000/api/presets

# Mac/Linux
curl http://localhost:5000/api/presets
```

### View Network Requests
```bash
# In browser:
F12 → Network tab
# Watch requests as you use the app
```

### Check Browser Console
```
F12 → Console tab
# See JavaScript errors
```

---

## 📊 FILE STRUCTURE COMMANDS

### Create Docs for GitHub Pages
```bash
# PowerShell
mkdir docs
Copy-Item -Path templates -Destination docs -Recurse
Copy-Item -Path static -Destination docs -Recurse

# Bash
mkdir -p docs
cp -r templates/* docs/
cp -r static/* docs/
```

### Fix Paths in HTML
```bash
# PowerShell
Get-ChildItem docs/*.html | ForEach-Object {
  (Get-Content $_) -replace 'href="/', 'href="' | Set-Content $_
  (Get-Content $_) -replace 'src="/', 'src="' | Set-Content $_
}

# Bash
cd docs
for f in *.html; do
  sed -i 's|href="/|href="|g' "$f"
  sed -i 's|src="/|src="|g' "$f"
done
```

---

## 🔗 USEFUL LINKS

### Development
```
http://localhost:5000              Main app
http://localhost:5000/api/presets  Test API
```

### Deployed (Option A)
```
https://your-app.vercel.app              Main app
https://your-app.vercel.app/api/presets  Test API
```

### Deployed (Option B)
```
https://username.github.io/automata-lab               Frontend
https://your-app.vercel.app/api/presets              Backend API
```

---

## ⚡ ONE-LINER SCRIPTS

### Deploy Everything at Once
```bash
git add . && git commit -m "Deploy" && git push origin main && vercel
```

### Build and Deploy GitHub Pages
```bash
mkdir docs && cp -r templates/* docs/ && cp -r static/* docs/ && touch docs/.nojekyll && git add docs/ && git commit -m "Pages" && git push
```

### Run All Tests
```bash
pytest tests/ -v && echo "✅ All tests passed!"
```

---

## 🎯 QUICK REFERENCE TABLE

| Task | Command |
|------|---------|
| Start locally | `python run.py` |
| Install deps | `pip install -r requirements.txt` |
| Run tests | `pytest tests/ -v` |
| Push to GitHub | `git push origin main` |
| Deploy to Vercel | `vercel` |
| Check port 5000 | `netstat -ano \| findstr :5000` |
| Make commit | `git commit -m "message"` |
| View logs | `python app.py` |
| Kill process | `taskkill /PID <num> /F` |

---

## 💡 TIPS

### Tip 1: Save Your Vercel URL
After `vercel`, save the URL:
```
https://your-app-abc123.vercel.app
```

You need it for frontend config!

### Tip 2: GitHub Username Format
```
❌ https://github.com/my github  (spaces)
✅ https://github.com/my-github  (dashes)
✅ https://github.com/mygithub    (lowercase)
```

### Tip 3: Commit Messages
```
❌ "fix"
✅ "Fix: Handle empty input validation"
✅ "Feature: Add step-through visualization"
✅ "Deploy: Push to Vercel"
```

### Tip 4: Branch Names
```
✅ main           (default branch)
✅ develop        (development)
❌ master         (outdated)
```

---

## 🆘 STUCK?

### If `vercel` command not found
```bash
npm install -g vercel
```

### If `python` command not found
```bash
# Add to PATH or use full path:
"C:\Program Files\Python310\python.exe" run.py
```

### If `git` command not found
```bash
# Download from git-scm.com
# Or use GitHub Desktop
```

### If port 5000 in use
```bash
# Find and kill process
netstat -ano | findstr :5000
taskkill /PID <number> /F
```

---

## ✅ SUCCESS CHECKLIST

After deploying:
- [ ] App loads at your URL
- [ ] All 5 presets load
- [ ] Simulate button works
- [ ] Convert button works
- [ ] Minimize button works
- [ ] Regex button works
- [ ] API endpoints work
- [ ] No console errors
- [ ] Mobile responsive
- [ ] Tests pass

If all checked: **🎉 YOU'RE DONE!**

---

**Copy any command above and paste into terminal!**

Made with ❤️ for easy deployment.
