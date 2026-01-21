# NaviGraph-RAG Deployment Guide

## Backend Deployment (Render)

### Prerequisites
- Render account
- Neo4j Aura instance (or self-hosted Neo4j)
- OpenAI API key

### Steps

1. **Push code to GitHub repository**

2. **Create Web Service on Render**
   - Go to Render Dashboard
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Name**: `navigraph-rag-api`
     - **Root Directory**: `navigraph-rag/backend`
     - **Environment**: `Python 3`
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn api:app --host 0.0.0.0 --port $PORT`

3. **Set Environment Variables**
   ```
   NEO4J_URI=bolt://your-neo4j-instance:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your_password
   OPENAI_API_KEY=sk-...
   LLM_MODEL=gpt-4
   FRONTEND_URL=https://your-app.vercel.app
   ```

4. **Deploy**
   - Render will automatically build and deploy
   - Your API will be available at: https://navigraph-rag-api.onrender.com

---

## Frontend Deployment (Vercel)

### Prerequisites
- Vercel account
- Deployed backend API URL

### Steps

1. **Push code to GitHub repository**

2. **Import Project on Vercel**
   - Go to Vercel Dashboard
   - Click "Add New Project"
   - Import your GitHub repository
   - Configure:
     - **Framework Preset**: Next.js
     - **Root Directory**: `navigraph-rag/frontend`

3. **Set Environment Variable**
   ```
   NEXT_PUBLIC_API_URL=https://navigraph-rag-api.onrender.com
   ```

4. **Deploy**
   - Click "Deploy"
   - Your app will be live at: https://your-app.vercel.app

---

## Local Development

### Backend
```bash
cd navigraph-rag/backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your credentials
uvicorn api:app --reload
```

### Frontend
```bash
cd navigraph-rag/frontend
npm install
cp .env.local.example .env.local
# Edit .env.local with your API URL
npm run dev
```

Visit http://localhost:3000

---

## Testing the Deployment

1. **Health Check**
   ```bash
   curl https://navigraph-rag-api.onrender.com/health
   ```

2. **Query Test**
   ```bash
   curl -X POST https://navigraph-rag-api.onrender.com/query \
     -H "Content-Type: application/json" \
     -d '{"question": "What inspection requirements apply to bulk carriers?"}'
   ```

3. **Access Frontend**
   - Navigate to https://your-app.vercel.app
   - Try example queries

---

## Architecture

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────┐
│   Vercel        │────────▶│   Render         │────────▶│   Neo4j     │
│  (Next.js UI)   │  HTTPS  │  (FastAPI)       │  Bolt   │  (Graph DB) │
└─────────────────┘         └──────────────────┘         └─────────────┘
                                     │
                                     ▼
                            ┌──────────────────┐
                            │   OpenAI API     │
                            │  (GPT-4)         │
                            └──────────────────┘
```

---

**Author**: Fernando Marco  
**Portfolio**: github.com/fmmarco29
