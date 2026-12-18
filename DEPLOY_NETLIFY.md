# Netlify Deployment Guide

This project includes a dedicated, production-ready static web build configured specifically for **Netlify**.

---

## Why This Architecture?

Traditional Python applications like Streamlit require a persistent, long-running Python server process with continuous WebSocket connections (`streamlit run app.py` on port 8501). **Netlify** is a static hosting and edge-serverless platform (CDN).

To deliver a reliable deployment on Netlify, we provide two deployment avenues inside the `public/` folder:

1. **Standalone Production Scientific Dashboard (`public/index.html`)**:
   - Ultra-fast, zero spin-up time, instantaneous client-side calculations.
   - Implements the exact scikit-learn Linear Regression model weights ($\text{Intercept} = -72.4179$, coefficients, interaction terms: $FC/VM$, $VM/FC$, Combustible Ratio).
   - Real-time ASTM D3172 mass-balance closure check ($M + Ash + VM + FC \approx 100 \pm 2\%$).
   - Dual-unit conversion ($1\text{ MJ/kg} = 238.8459\text{ kcal/kg}$).
   - Interactive Chart.js parity plots and feature importance charts.
   - Training domain boundary checks ($3\sigma$).

2. **WebAssembly Streamlit Engine (`public/stlite.html`)**:
   - Runs genuine Python, NumPy, Pandas, and Streamlit directly inside the client's web browser using **Pyodide** and **Stlite** (WebAssembly).
   - Zero backend server needed!

---

## 3 Ways to Deploy to Netlify

### Method 1: Netlify Drop (Fastest — 30 Seconds, No Code)

1. Open your browser and go to: **[https://app.netlify.com/drop](https://app.netlify.com/drop)** (log in or sign up for free).
2. Open File Explorer on your computer and navigate to:
   ```
   calorific-value-predictor
   ```
3. Drag and drop the **`public`** folder directly into the designated area on the Netlify Drop webpage.
4. Netlify will deploy your site in ~5 seconds and give you a live production URL (e.g., `https://calorific-predictor-iet.netlify.app`).

---

### Method 2: Netlify CLI (Command Line)

If you have Node.js installed, you can deploy in one command:

```bash
# Navigate to the project root
cd calorific-value-predictor

# Deploy the public directory directly to Netlify Production
npx netlify-cli deploy --prod --dir=public
```

- When prompted, log in with your Netlify account in your browser.
- Select "Create & configure a new site" (or link to an existing one).
- Netlify will output your live URL immediately.

---

### Method 3: GitHub + Netlify CI/CD (Continuous Deployment)

1. Push your repository to your GitHub account:
   ```bash
   git init
   git add .
   git commit -m "feat: complete solid fuel calorific value predictor"
   git remote add origin https://github.com/YOUR_USERNAME/calorific-value-predictor.git
   git branch -M main
   git push -u origin main
   ```
2. Log in to [Netlify Dashboard](https://app.netlify.com).
3. Click **"Add new site"** &rarr; **"Import an existing project"** &rarr; Select **GitHub**.
4. Select your `calorific-value-predictor` repository.
5. Netlify will automatically detect [`netlify.toml`](./netlify.toml) with:
   - **Publish directory:** `public`
   - **Build command:** `echo 'Static assets ready'`
6. Click **"Deploy site"**. Every future `git push` will automatically trigger a new deployment.

---

## Alternative: Deploy Native Python Streamlit on Streamlit Community Cloud

If you specifically want the native Python server running `app.py`:

1. Push this repository to GitHub.
2. Visit **[share.streamlit.io](https://share.streamlit.io)** (free forever).
3. Click **"New app"**.
4. Select your repository, Branch: `main`, Main file path: `app.py`.
5. Click **"Deploy!"**.
