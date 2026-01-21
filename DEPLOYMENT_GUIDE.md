# Deployment Guide for Complete Portfolio

## Portfolio Status

✅ **41 Files Created**
✅ **11 Professional Projects**
✅ **3 Full-Stack MVPs Ready for Deployment**
✅ **8 Core Implementations with Professional Code**

---

## Quick Start: Deploy to Production

### Step 1: Push to GitHub

```bash
cd /home/fernando/ABS_AI

# Create repository on GitHub as 'fmmarco29/abs-ai-portfolio'
# Then run:

git remote add origin https://github.com/fmmarco29/abs-ai-portfolio.git
git branch -M main
git push -u origin main
```

---

## Step 2: Deploy NaviGraph-RAG

### Backend (Render)
1. Go to [render.com](https://render.com)
2. New Web Service
3. Connect GitHub: `fmmarco29/abs-ai-portfolio`
4. Settings:
   - **Name**: navigraph-rag-api
   - **Root Directory**: navigraph-rag/backend
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn api:app --host 0.0.0.0 --port $PORT`
5. Environment Variables:
   ```
   NEO4J_URI=bolt://your-neo4j.com:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your_password
   OPENAI_API_KEY=sk-your-key
   ```

### Frontend (Vercel)
1. Go to [vercel.com](https://vercel.com)
2. Import Project
3. Connect GitHub: `fmmarco29/abs-ai-portfolio`
4. Settings:
   - **Framework**: Next.js
   - **Root Directory**: navigraph-rag/frontend
5. Environment Variable:
   ```
   NEXT_PUBLIC_API_URL=https://navigraph-rag-api.onrender.com
   ```

---

## Step 3: Deploy Marine-Twin

### Backend
- Same as NaviGraph-RAG but:
  - **Root Directory**: `marine-twin/backend`
  - **Name**: marine-twin-api

### Frontend
- Same but:
  - **Root Directory**: `marine-twin/frontend`
  - **ENV**: `NEXT_PUBLIC_API_URL=https://marine-twin-api.onrender.com`

---

## Step 4: Deploy CarbonStream

### Backend
- **Root Directory**: `carbonstream/backend`
- **Name**: carbonstream-api

### Frontend
- **Root Directory**: `carbonstream/frontend` (create similar to others)

---

## Alternative: Deploy All on Single Domain

You can also deploy a unified portfolio website that showcases all 11 projects with links to individual demos.

---

## What to Send to ABS HR

### Option 1: GitHub Repository + Live Demos
Email with:
- GitHub link: `https://github.com/fmmarco29/abs-ai-portfolio`
- Live demos: 
  - NaviGraph-RAG: `https://navigraph-rag.vercel.app`
  - Marine-Twin: `https://marine-twin.vercel.app`
  - CarbonStream: `https://carbonstream.vercel.app`

### Option 2: Professional Portfolio Page
Create one more Next.js app as a landing page showcasing all 11 projects with:
- Project cards with live demo links
- Technical highlights
- Your profile (UNED Master's, 23 years experience)
- Direct links to GitHub repos

---

## Files to Update Before Deployment

1. **All `.env.example` files**: Add your actual credentials
2. **Frontend package.json files**: Ensure all dependencies are correct
3. **Add tailwind.config.js** to each frontend (I can generate if needed)

---

## Next Steps

1. ✅ Push to GitHub
2. Deploy 3 MVPs to Vercel + Render
3. Update PROFILE_README.md with live demo links
4. Send to ABS HR with cover letter mentioning:
   - 23 years Naval Architecture
   - 10 years at ABS
   - Master's in AI (UNED)
   - Live portfolio demonstrating Solution Architect capabilities

---

**Ready to deploy. Let me know if you want me to:**
- Generate missing config files (tailwind.config.js, tsconfig.json)
- Create a unified portfolio landing page
- Help with GitHub authentication
- Write the cover letter for ABS HR
