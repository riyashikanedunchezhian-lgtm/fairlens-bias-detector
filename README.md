# FairLens — AI Bias Detection System

## 🚀 Deploy Live on Render.com (Free — Get a public URL in 5 minutes)

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/fairlens.git
git push -u origin main
```

### Step 2 — Deploy on Render
1. Go to https://render.com → Sign up free
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repo
4. Render auto-detects settings from `render.yaml`
5. Add Environment Variable:
   - Key: `ANTHROPIC_API_KEY`
   - Value: your key from https://console.anthropic.com
6. Click **"Create Web Service"**

✅ Your live URL: `https://fairlens-bias-detector.onrender.com`

---

## 💻 Run Locally
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here
python app.py
# → http://localhost:5000
```

## Project Structure
```
bias-detector/
├── app.py              # Flask backend + Claude API
├── templates/
│   └── index.html      # Full frontend UI
├── requirements.txt    # Python dependencies
├── Procfile            # Gunicorn start command
└── render.yaml         # Render deployment config
```
