# LightRAG Setup Guide for NeuroMentor

This guide helps you set up and test LightRAG based on the NeuroMentor paper specifications.

## Quick Start

### 1. Install Dependencies

The dependencies are already installed via `uv sync --extra api`. If you need to reinstall:

```bash
cd /Users/andersonedmond/Desktop/RAG/LightRAG
export PATH="$HOME/.local/bin:$PATH"
source .venv/bin/activate
```

### 2. Configure API Keys

Edit the `.env` file and add your OpenAI API key:

```bash
# For OpenAI (GPT-4o)
OPENAI_API_KEY=your_openai_api_key_here
LLM_BINDING_API_KEY=your_openai_api_key_here
EMBEDDING_BINDING_API_KEY=your_openai_api_key_here
```

Get an OpenAI API key from: https://platform.openai.com/api-keys

### 3. Run Basic Test

Test the setup with a simple script:

```bash
python test_lightrag_setup.py
```

This will:
- Initialize LightRAG with GPT-4o
- Test embedding functionality with text-embedding-3-large
- Insert sample text about neurodiversity mentoring
- Test different query modes (naive, local, global, hybrid)

## Configuration Options

### Storage Backends

**For Initial Testing (Default - Local Storage):**
- Uses local JSON files and NetworkX for graph storage
- No additional setup required
- Good for testing and development

**For Production (As specified in paper):**

1. **Neo4j for Graph Storage:**
   - Install Neo4j: https://neo4j.com/download/
   - Or use Docker: `docker run -p 7474:7474 -p 7687:7687 neo4j:latest`
   - Uncomment Neo4j settings in `.env`

2. **Qdrant for Vector Storage:**
   - Install Qdrant: https://qdrant.tech/documentation/guides/installation/
   - Or use Docker: `docker run -p 6333:6333 qdrant/qdrant`
   - Uncomment Qdrant settings in `.env`

### LLM Options

The configuration uses GPT-4o as the primary LLM. To switch to Gemini 2.5 Flash:

1. Comment out OpenAI settings in `.env`
2. Uncomment Gemini settings
3. Set your `GEMINI_API_KEY`

## Paper Specifications

Based on the NeuroMentor paper:

- **LLMs**: GPT-4o (primary)
- **Embedding**: OpenAI text-embedding-3-large (3072 dimensions)
- **Graph Database**: Neo4j (for production)
- **Vector Database**: Pinecone (mentioned in paper, but LightRAG uses Qdrant as alternative)
- **Knowledge Base**: 
  - 30 scholarly sources on neurodiversity-friendly coaching
  - 15 sources on STEM project mentorship

## Next Steps

1. **Test the basic setup** with `test_lightrag_setup.py`
2. **Set up Neo4j** (optional, for production)
3. **Set up Qdrant** (optional, for production)
4. **Insert your knowledge base documents** when ready

## Troubleshooting

### API Key Issues
- Make sure your API key is set in `.env`
- Check that the API key has proper permissions
- For OpenAI, ensure you have credits/billing set up in your OpenAI account

### Storage Issues
- If using local storage, ensure the working directory is writable
- If using Neo4j/Qdrant, ensure the services are running and accessible

### Import Errors
- Make sure you've activated the virtual environment: `source .venv/bin/activate`
- Ensure all dependencies are installed: `uv sync --extra api`

## Example Usage

```python
import asyncio
from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import openai_complete_if_cache, openai_embed
from lightrag.utils import wrap_embedding_func_with_attrs
import numpy as np

async def main():
    # Initialize RAG (same as in test script)
    rag = await initialize_rag()
    
    # Insert documents
    await rag.ainsert("Your document text here")
    
    # Query
    result = await rag.aquery(
        "Your question here",
        param=QueryParam(mode="hybrid")
    )
    print(result)

asyncio.run(main())
```
