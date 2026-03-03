# LightRAG Setup Summary

## 🎯 What We've Set Up

You now have a complete LightRAG testing environment configured for the NeuroMentor project, based on the paper specifications.

### Current Configuration

**Location:** `/Users/andersonedmond/Desktop/RAG/LightRAG/`

**Components Installed:**
- ✅ LightRAG core library (via `uv sync --extra api`)
- ✅ Python virtual environment (`.venv/`)
- ✅ All required dependencies

**Configuration Files Created:**
1. **`.env`** - Main configuration file with:
   - **LLM**: GPT-4o (OpenAI)
   - **Embedding**: text-embedding-3-large (3072 dimensions)
   - **Storage**: Local file-based storage (default, for testing)
   - **Workspace**: `neuromentor_test`
   - **Working Directory**: `./neuromentor_rag_storage`

2. **`test_lightrag_setup.py`** - Test script that:
   - Initializes LightRAG with OpenAI models
   - Tests embedding functionality
   - Inserts sample text about neurodiversity mentoring
   - Tests all query modes (naive, local, global, hybrid)

3. **`README_SETUP.md`** - Complete setup guide

## 📋 What You Need to Do Next

### Step 1: Add Your OpenAI API Key ⚠️ REQUIRED

Edit the `.env` file and replace the placeholder API keys:

```bash
# Open .env file
nano .env  # or use your preferred editor

# Replace these lines:
LLM_BINDING_API_KEY=your_openai_api_key_here
EMBEDDING_BINDING_API_KEY=your_openai_api_key_here

# With your actual OpenAI API key:
LLM_BINDING_API_KEY=sk-your-actual-key-here
EMBEDDING_BINDING_API_KEY=sk-your-actual-key-here
```

**Get your API key from:** https://platform.openai.com/api-keys

**Important:** Make sure you have:
- An OpenAI account with billing enabled
- Sufficient credits for API usage
- The API key has proper permissions

### Step 2: Test the Basic Setup

Run the test script to verify everything works:

```bash
cd /Users/andersonedmond/Desktop/RAG/LightRAG
export PATH="$HOME/.local/bin:$PATH"
source .venv/bin/activate
python test_lightrag_setup.py
```

**What the test does:**
1. ✅ Checks if API key is set
2. ✅ Initializes LightRAG with GPT-4o
3. ✅ Tests embedding generation
4. ✅ Inserts sample text about neurodiversity mentoring
5. ✅ Tests queries in different modes (naive, local, global, hybrid)

**Expected output:** You should see successful initialization, embedding test, text insertion, and query results.

### Step 3: Understand the Storage Options

**Current Setup (Local Storage - Default):**
- ✅ **No external databases needed**
- ✅ **Perfect for testing**
- ✅ Data stored in: `./neuromentor_rag_storage/`
- ✅ Uses JSON files and NetworkX for graph storage

**For Production (As mentioned in paper):**

The paper mentions using **Neo4j** for graph storage and **Pinecone** for vector storage. However, LightRAG doesn't support Pinecone directly, so you can use:

1. **Neo4j** (Graph Storage):
   ```bash
   # Install Neo4j via Docker
   docker run -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:latest
   
   # Then uncomment in .env:
   # LIGHTRAG_GRAPH_STORAGE=Neo4JStorage
   # NEO4J_URI=neo4j://localhost:7687
   # NEO4J_USERNAME=neo4j
   # NEO4J_PASSWORD=password
   ```

2. **Qdrant** (Vector Storage - alternative to Pinecone):
   ```bash
   # Install Qdrant via Docker
   docker run -p 6333:6333 qdrant/qdrant
   
   # Then uncomment in .env:
   # LIGHTRAG_VECTOR_STORAGE=QdrantVectorDBStorage
   # QDRANT_URL=http://localhost:6333
   ```

**Note:** For now, you can continue testing with local storage. Switch to Neo4j/Qdrant when you're ready for production.

## 🔄 How LightRAG Works

### 1. **Document Indexing Process:**
```
Text Documents → Chunking → Entity/Relation Extraction → 
Knowledge Graph Creation → Vector Embeddings → Storage
```

### 2. **Query Process:**
```
User Query → Embedding → Vector Search → Graph Traversal → 
Context Retrieval → LLM Generation → Response
```

### 3. **Query Modes:**
- **`naive`**: Basic vector search (like traditional RAG)
- **`local`**: Focuses on context-dependent information using entities
- **`global`**: Uses global knowledge graph relationships
- **`hybrid`**: Combines local and global retrieval
- **`mix`**: Integrates knowledge graph and vector retrieval (recommended with reranker)

## 📚 Next Steps After Testing

### Option A: Continue Testing Locally
1. Insert your own documents:
   ```python
   # In a Python script
   from lightrag import LightRAG
   import asyncio
   
   async def main():
       rag = await initialize_rag()  # Use function from test script
       await rag.ainsert("Your document text here")
       result = await rag.aquery("Your question", param=QueryParam(mode="hybrid"))
       print(result)
   
   asyncio.run(main())
   ```

2. Test with your knowledge base documents (30 neurodiversity sources + 15 STEM sources)

### Option B: Set Up Production Storage
1. Install Neo4j and Qdrant (or use cloud services)
2. Update `.env` with database connection strings
3. Re-initialize LightRAG to use external storage

### Option C: Launch LightRAG Server (Web UI)
```bash
# Build frontend (if not already built)
cd lightrag_webui
bun install --frozen-lockfile
bun run build
cd ..

# Launch server
lightrag-server
```

Then access the Web UI at: `http://localhost:9621`

## ⚙️ Configuration Details

### Key Settings in `.env`:

**Query Configuration:**
- `TOP_K=60` - Number of entities/relations to retrieve
- `CHUNK_TOP_K=20` - Number of text chunks to retrieve
- `MAX_TOTAL_TOKENS=30000` - Maximum context sent to LLM

**Document Processing:**
- `CHUNK_SIZE=1200` - Tokens per chunk
- `CHUNK_OVERLAP_SIZE=100` - Overlap between chunks
- `ENABLE_LLM_CACHE=true` - Cache LLM responses (saves costs)

**Concurrency:**
- `MAX_ASYNC=4` - Concurrent LLM requests
- `MAX_PARALLEL_INSERT=2` - Parallel document processing

## 🐛 Troubleshooting

### Common Issues:

1. **API Key Error:**
   - Make sure `OPENAI_API_KEY` is set in `.env`
   - Check that the key starts with `sk-`
   - Verify billing is enabled on your OpenAI account

2. **Import Errors:**
   - Activate virtual environment: `source .venv/bin/activate`
   - Ensure you're in the LightRAG directory

3. **Storage Errors:**
   - If switching embedding models, delete `./neuromentor_rag_storage/` directory
   - Keep `kv_store_llm_response_cache.json` if you want to preserve cache

4. **Memory Issues:**
   - Reduce `MAX_ASYNC` if hitting rate limits
   - Reduce `CHUNK_SIZE` for very large documents

## 📖 Resources

- **LightRAG GitHub**: https://github.com/HKUDS/LightRAG
- **LightRAG Paper**: https://arxiv.org/abs/2410.05779
- **OpenAI API Docs**: https://platform.openai.com/docs
- **Neo4j Docs**: https://neo4j.com/docs/
- **Qdrant Docs**: https://qdrant.tech/documentation/

## ✅ Checklist

- [ ] Add OpenAI API key to `.env`
- [ ] Run `test_lightrag_setup.py` successfully
- [ ] Understand the query modes
- [ ] Decide on storage (local vs Neo4j/Qdrant)
- [ ] Prepare knowledge base documents (30 + 15 sources)
- [ ] (Optional) Set up Neo4j for production
- [ ] (Optional) Set up Qdrant for production
- [ ] (Optional) Launch LightRAG Server for Web UI

---

**Current Status:** ✅ Ready for testing (just add API key!)

**Next Action:** Add your OpenAI API key and run the test script.
