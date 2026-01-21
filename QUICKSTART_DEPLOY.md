# Quick Deployment Guide - ABS AI Portfolio

This guide provides step-by-step instructions to deploy all 3 full-stack MVPs.

---

##  Prerequisites

### 1. Neo4j Aura (Free Tier)
1. Go to https://neo4j.com/cloud/platform/aura-graph-database/
2. Sign up for free account
3. Create a new database
4. **Save credentials**:
   - URI: `neo4j+s://xxxxx.databases.neo4j.io`
   - Username: `neo4j`
   - Password: `<generated-password>`

### 2. OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Create new API key
3. **Save key**: `sk-xxxxx...`

---

## Part 1: Deploy Backends (Render)

### NaviGraph-RAG Backend

1. Go to https://render.com/new/web-service
2. Connect GitHub account if needed
3. Select repository: `abs-ai-portfolio`
4. Configure service:
   ```
   Name: navigraph-rag-api
   Region: Oregon (US West)
   Branch: main
   Root Directory: navigraph-rag/backend
   Runtime: Python 3
   Build Command: pip install -r requirements.txt
   Start Command: uvicorn api:app --host 0.0.0.0 --port $PORT
   Instance Type: Free
   ```
5. Add environment variables:
   ```
   NEO4J_URI = <your-neo4j-uri>
   NEO4J_USER = neo4j
   NEO4J_PASSWORD = <your-neo4j-password>
   OPENAI_API_KEY = <your-openai-key>
   ```
6. Click "Create Web Service"
7. **Wait 5-10 minutes** for first deployment
8. **Copy the URL**: `https://navigraph-rag-api.onrender.com`

### Marine-Twin Backend

Repeat above steps with:
```
Name: marine-twin-api
Root Directory: marine-twin/backend
```

No environment variables needed (model is included).

**Copy URL**: `https://marine-twin-api.onrender.com`

### CarbonStream Backend

Repeat above steps with:
```
Name: carbonstream-api
Root Directory: carbonstream/backend
```

No environment variables needed.

**Copy URL**: `https://carbonstream-api.onrender.com`

---

## Part 2: Deploy Frontends (Vercel)

### NaviGraph-RAG Frontend

Project already created, just update environment:

1. Go to https://vercel.com/fernando-martinezs-projects-c8adb87e/abs-navigraph-rag-frontend/settings/environment-variables
2. Click "Add" → "Environment Variable"
3. Set:
   ```
   Key: NEXT_PUBLIC_API_URL
   Value: https://navigraph-rag-api.onrender.com
   Environments: Production, Preview, Development (check all)
   ```
4. Click "Save"
5. Go to "Deployments" tab
6. Click "..." menu → "Redeploy"
7. **Wait 2-3 minutes**
8. **Live URL**: `https://abs-navigraph-rag-frontend.vercel.app`

### Marine-Twin Frontend

1. Go to https://vercel.com/new
2. Import repository: `abs-ai-portfolio`
3. Configure:
   ```
   Project Name: abs-marine-twin
   Root Directory: marine-twin/frontend (click Edit → select this directory)
   Framework Preset: Next.js (auto-detected)
   ```
4. Add environment variable:
   ```
   NEXT_PUBLIC_API_URL = https://marine-twin-api.onrender.com
   ```
5. Click "Deploy"
6. **Wait 2-3 minutes**
7. **Live URL**: `https://abs-marine-twin.vercel.app`

### CarbonStream Frontend

Repeat Marine-Twin steps with:
```
Project Name: abs-carbonstream
Root Directory: carbonstream/frontend
NEXT_PUBLIC_API_URL = https://carbonstream-api.onrender.com
```

**Live URL**: `https://abs-carbonstream.vercel.app`

---

## Part 3: Update Portfolio README

1. Open `/home/fernando/ABS_AI/README.md`
2. Replace the "Live Demos" section with actual URLs:
   ```markdown
   ### Live Demos
   - **NaviGraph-RAG**: [https://abs-navigraph-rag-frontend.vercel.app](https://abs-navigraph-rag-frontend.vercel.app)
   - **Marine-Twin**: [https://abs-marine-twin.vercel.app](https://abs-marine-twin.vercel.app)
   - **CarbonStream**: [https://abs-carbonstream.vercel.app](https://abs-carbonstream.vercel.app)
   ```
3. Commit and push:
   ```bash
   cd /home/fernando/ABS_AI
   git add README.md
   git commit -m "Add live demo URLs"
   git push
   ```

---

## Verification

Test each application:

### NaviGraph-RAG
1. Open frontend URL
2. Enter query: "What are the requirements for hull structural analysis?"
3. Verify response from GPT-4 + Neo4j

### Marine-Twin
1. Open frontend URL
2. Adjust beam parameters (length, load, Young's modulus)
3. Click "Run Prediction"
4. Verify deflection and stress charts appear

### CarbonStream
1. Open frontend URL
2. Upload sample voyage report or enter manual data
3. Click "Calculate Emissions"
4. Verify CO2, EEOI, and CII calculations

---

## Troubleshooting

### Backend not responding (502/503)
- Check Render logs for errors
- Verify environment variables are set correctly
- Wait 30 seconds for first cold start (free tier sleeps)

### Frontend shows "API connection error"
- Verify `NEXT_PUBLIC_API_URL` matches Render backend URL
- Redeploy frontend after changing env vars

### Neo4j connection failed
- Verify URI format: `neo4j+s://xxxxx.databases.neo4j.io`
- Check firewall allows connections from Render IPs
- Confirm database is running (not paused)

---

## Cost Estimate

| Service | Tier | Cost |
|---------|------|------|
| GitHub | Public Repo | **Free** |
| Vercel | Hobby (3 projects) | **Free** |
| Render | Free Tier (3 backends) | **Free** |
| Neo4j Aura | Free Tier | **Free** |
| OpenAI | Pay-per-use | ~$5-10/month (light usage) |

**Total monthly**: **$5-10** (OpenAI API only)

---

## Timeline

| Task | Duration |
|------|----------|
| Get Neo4j/OpenAI credentials | 10 min |
| Deploy 3 backends (Render) | 15 min |
| Deploy 3 frontends (Vercel) | 10 min |
| Update README | 2 min |
| Verification testing | 5 min |

**Total**: ~40 minutes

---

## Support

If you encounter issues:
1. Check Render logs: https://dashboard.render.com
2. Check Vercel logs: Project → Deployments → Click deployment → View Function Logs
3. Verify all environment variables are set correctly

---

**You're almost there! The portfolio is 95% deployed, just needs the final API keys and URL updates.**
