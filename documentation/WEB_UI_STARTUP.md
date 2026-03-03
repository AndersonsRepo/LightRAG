# LightRAG Web UI Startup Guide

Complete guide to building and starting the LightRAG Web UI.

## 📋 Prerequisites Checklist

Before starting, ensure you have:

- [x] ✅ LightRAG installed with API extras (`uv sync --extra api`)
- [x] ✅ `.env` file configured with OpenAI API keys
- [ ] ⚠️ **Bun installed** (for building frontend)
- [ ] ⚠️ **Frontend built** (one-time setup)

## 🔧 Step 1: Install Bun (If Not Already Installed)

Bun is required to build the React frontend.

### macOS/Linux:
```bash
curl -fsSL https://bun.sh/install | bash
```

### Windows:
```powershell
powershell -c "irm bun.sh/install.ps1 | iex"
```

### Verify Installation:
```bash
bun --version
# Should show: bun x.x.x
```

**Official Bun docs:** https://bun.sh

---

## 🏗️ Step 2: Build the Frontend

This is a **one-time setup** step. After building, you can start the server anytime.

```bash
# Navigate to project root
cd /Users/andersonedmond/Desktop/RAG/LightRAG

# Go to webui directory
cd lightrag_webui

# Install frontend dependencies
bun install --frozen-lockfile

# Build the frontend (this creates the production build)
bun run build

# Return to project root
cd ..
```

**What happens:**
- Installs React dependencies (React, TypeScript, Vite, etc.)
- Builds the React application
- Outputs built files to `lightrag/api/webui/`
- Takes 1-3 minutes on first build

**Expected output:**
```
✓ built in 45s
```

**Troubleshooting:**
- If `bun` command not found: Install Bun (Step 1)
- If build fails: Check Node.js version (Bun handles this automatically)
- If permissions error: Use `sudo` or check directory permissions

---

## ⚙️ Step 3: Verify Configuration

Before starting the server, verify your `.env` file:

```bash
# Check that .env exists and has your API keys
cat .env | grep OPENAI_API_KEY
```

**Required in `.env`:**
```bash
OPENAI_API_KEY=sk-your-actual-key-here
LLM_BINDING_API_KEY=sk-your-actual-key-here
EMBEDDING_BINDING_API_KEY=sk-your-actual-key-here
```

**Server Configuration (already set in your .env):**
```bash
HOST=0.0.0.0
PORT=9621
WORKING_DIR=./neuromentor_rag_storage
```

---

## 🚀 Step 4: Start the LightRAG Server

### Option A: Using `uv run` (Recommended - No Activation Needed)

```bash
cd /Users/andersonedmond/Desktop/RAG/LightRAG

# Make sure uv is in PATH
export PATH="$HOME/.local/bin:$PATH"

# Start the server
uv run lightrag-server
```

### Option B: Using Virtual Environment (Traditional)

```bash
cd /Users/andersonedmond/Desktop/RAG/LightRAG

# Activate virtual environment
source .venv/bin/activate

# Start the server
lightrag-server

# When done, deactivate
deactivate
```

### Option C: If Installed Globally

If you installed LightRAG server globally:
```bash
lightrag-server
```

**Expected Output:**
```
🚀 Starting LightRAG Server...
📊 Loading configuration from .env
✅ Frontend build found
🌐 Server running on http://0.0.0.0:9621
💡 Access Web UI at: http://localhost:9621
```

---

## 🌐 Step 5: Access the Web UI

Open your web browser and navigate to:

```
http://localhost:9621
```

**Alternative URLs:**
- `http://127.0.0.1:9621`
- `http://0.0.0.0:9621` (if accessing from another machine on your network)

---

## 🎨 Web UI Features

Once the UI loads, you'll have access to:

### 1. **Document Management**
- 📤 Upload documents (drag & drop or file picker)
- 📋 View all inserted documents
- 📊 Track document processing status
- 🗑️ Delete documents

### 2. **Query Interface**
- 💬 Ask questions about your knowledge base
- 🎯 Select query modes (naive, local, global, hybrid, mix)
- 📝 View responses with source citations
- 💾 Save query history

### 3. **Knowledge Graph Visualization**
- 🕸️ Visualize entities and relationships
- 🔍 Explore graph structure interactively
- 🎨 Different layout algorithms (Force Atlas, Circular, etc.)
- 🔎 Filter and search nodes

### 4. **Settings & Configuration**
- ⚙️ Configure query parameters
- 💾 Manage storage settings
- 📈 View system status and statistics

---

## 🔄 Quick Start Commands (All-in-One)

Copy and paste this entire block to build and start:

```bash
# Navigate to project
cd /Users/andersonedmond/Desktop/RAG/LightRAG

# Build frontend (first time only, or after frontend changes)
cd lightrag_webui
bun install --frozen-lockfile
bun run build
cd ..

# Start server
export PATH="$HOME/.local/bin:$PATH"
uv run lightrag-server
```

---

## 🐛 Troubleshooting

### Issue: "Frontend build not found"

**Solution:**
```bash
cd lightrag_webui
bun install --frozen-lockfile
bun run build
cd ..
```

### Issue: "Bun command not found"

**Solution:** Install Bun (see Step 1)

### Issue: "Port 9621 already in use"

**Solution:** Change port in `.env`:
```bash
PORT=9622
```
Then access at `http://localhost:9622`

### Issue: "API key error"

**Solution:**
1. Verify API key in `.env` file
2. Check OpenAI account has billing enabled
3. Ensure key has proper permissions
4. Restart server after changing `.env`

### Issue: "Module not found" or import errors

**Solution:**
```bash
# Reinstall dependencies
cd /Users/andersonedmond/Desktop/RAG/LightRAG
export PATH="$HOME/.local/bin:$PATH"
uv sync --extra api
```

### Issue: Server starts but UI is blank

**Solution:**
1. Check browser console for errors (F12)
2. Verify frontend was built: `ls lightrag/api/webui/`
3. Rebuild frontend: `cd lightrag_webui && bun run build && cd ..`
4. Restart server

---

## 📝 Development Mode (Optional)

If you want to develop/modify the frontend:

```bash
cd lightrag_webui

# Start development server (with hot reload)
bun run dev

# This runs on a different port (usually 5173)
# The backend still needs to run separately on port 9621
```

**Note:** Development mode requires running both the frontend dev server and the backend server separately.

---

## 🔐 Security Notes

- The server runs on `0.0.0.0:9621` by default (accessible from network)
- For local-only access, change `HOST=127.0.0.1` in `.env`
- Consider setting up authentication if exposing to internet (see `.env` for `AUTH_ACCOUNTS`)

---

## 📊 Server Status

Check if server is running:
```bash
curl http://localhost:9621/health
```

Expected response:
```json
{"status": "ok"}
```

---

## 🛑 Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

---

## ✅ Checklist

Before accessing the Web UI:

- [ ] Bun is installed (`bun --version`)
- [ ] Frontend is built (`ls lightrag/api/webui/` shows files)
- [ ] `.env` file has OpenAI API keys
- [ ] Server is running (`lightrag-server` command executed)
- [ ] Browser can access `http://localhost:9621`

---

## 🎓 Next Steps After UI is Running

1. **Upload Documents** → Use the UI to upload your 45 knowledge base documents
2. **Explore Graph** → Visualize your knowledge graph
3. **Test Queries** → Try different query modes
4. **Export Data** → Download knowledge graph for analysis
5. **API Integration** → Use REST API endpoints for your application

---

## 📚 Additional Resources

- **LightRAG GitHub**: https://github.com/HKUDS/LightRAG
- **LightRAG API Docs**: See `lightrag/api/README.md`
- **Bun Documentation**: https://bun.sh/docs
- **Frontend Build Guide**: See `docs/FrontendBuildGuide.md`

---

**Quick Reference:**
```bash
# Build frontend (one-time)
cd lightrag_webui && bun install --frozen-lockfile && bun run build && cd ..

# Start server
uv run lightrag-server

# Access UI
open http://localhost:9621
```
