# StudyPilot AI — Render Cloud Deployment Guide

This guide is for your internal reference to deploy StudyPilot AI to the cloud on **Render** (or **Streamlit Community Cloud**).

---

## 1. Why Render (vs Netlify)?
- **Netlify**: Specifically designed for static Jamstack frontends (HTML, React, Next.js static exports). It **cannot run long-running Python server runtimes** like Streamlit.
- **Render**: Supports persistent Python Web Services, background workers, and Docker containers with dynamic `$PORT` binding.
- **Streamlit Community Cloud**: Free 1-click hosting platform built by Streamlit, linked directly to your GitHub repo.

---

## 2. Step-by-Step Deployment on Render

### Step 1: Initialize Git and Push to GitHub
```bash
cd "/Users/aarohwankhade/Desktop/all resl estate kalyan related /StudyPilot_AI"
git init
git add .
git commit -m "Deploy StudyPilot AI Series 1"
# Create a new repository on https://github.com called 'StudyPilot_AI'
git remote add origin https://github.com/<your-username>/StudyPilot_AI.git
git branch -M main
git push -u origin main
```

### Step 2: Create a Web Service on Render
1. Visit **[https://render.com](https://render.com)** and sign in with GitHub.
2. In the top-right header, click **New +** ➔ **Web Service**.
3. Connect your `StudyPilot_AI` repository.

### Step 3: Configure Settings
- **Name:** `studypilot-ai`
- **Region:** Any close region (e.g., `Singapore` or `Frankfurt`)
- **Branch:** `main`
- **Runtime:** `Python 3`
- **Build Command:**
  ```bash
  pip install -r requirements.txt
  ```
- **Start Command:**
  ```bash
  streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true
  ```
- **Plan:** `Free`

*(Alternatively, use **Blueprint Deploy** and Render will automatically parse the included `render.yaml` with zero manual configuration).*

### Step 4: Deploy & Verify
- Click **Create Web Service**.
- Render will build the environment and provide your live HTTPS URL:
  `https://studypilot-ai.onrender.com`

---

## 3. Alternative 1-Click: Streamlit Community Cloud (Free Forever)
1. Go to **[https://share.streamlit.io](https://share.streamlit.io)**.
2. Sign in with GitHub ➔ Click **New app**.
3. Select your repository: `<your-username>/StudyPilot_AI`.
4. Set **Main file path:** `app.py`.
5. Click **Deploy!**

---

## 4. Optional MongoDB Atlas Cloud Database Sync
While local SQLite provides zero-latency offline persistence, StudyPilot AI can mirror study sessions to MongoDB Atlas:
1. Create a free M0 cluster at [mongodb.com/atlas](https://www.mongodb.com/cloud/atlas).
2. Install the client: `pip install pymongo dnspython`.
3. In `core/database.py`, add a hook to mirror session records using `pymongo.MongoClient(os.getenv("MONGO_URI"))`.
