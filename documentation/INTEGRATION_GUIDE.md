# LightRAG Web UI Integration Guide for NeuroMentor

This guide covers three approaches to integrate LightRAG's document management and query capabilities into your NeuroMentor application.

## 📋 Table of Contents

1. [Overview](#overview)
2. [Option 1: Iframe Embedding with Proxy](#option-1-iframe-embedding-with-proxy)
3. [Option 2: Custom UI Using API (Recommended)](#option-2-custom-ui-using-api-recommended)
4. [Option 3: Component Extraction](#option-3-component-extraction)
5. [API Endpoints Reference](#api-endpoints-reference)
6. [Workspace Isolation](#workspace-isolation)

---

## Overview

The LightRAG Web UI provides:
- **Document Management**: Upload, list, delete documents
- **Query Interface**: Ask questions with different query modes
- **Knowledge Graph Visualization**: Explore entities and relationships
- **Pipeline Status**: Monitor document processing progress

**Key Challenge**: The default LightRAG Web UI doesn't support dynamic workspace selection. It uses a single workspace configured at startup. For NeuroMentor's multi-user, multi-project architecture, you need to inject the `LIGHTRAG-WORKSPACE` header based on the current user/project context.

---

## Option 1: Iframe Embedding with Proxy

### Overview
Embed the full LightRAG Web UI in an iframe, with a proxy server that injects the `LIGHTRAG-WORKSPACE` header based on the authenticated user's context.

### Architecture
```
NeuroMentor Frontend
    ↓ (iframe)
NeuroMentor Backend Proxy
    ↓ (adds LIGHTRAG-WORKSPACE header)
LightRAG Server (port 9621)
```

### Implementation

#### Step 1: Create Proxy Endpoint in NeuroMentor Backend

**File**: `neuromentor-backend/routes/lightrag_proxy.py`

```python
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import StreamingResponse
import httpx
from typing import Optional

router = APIRouter(prefix="/api/lightrag-proxy", tags=["lightrag-proxy"])

# LightRAG server URL (configure via environment variable)
LIGHTRAG_BASE_URL = "http://localhost:9621"

async def get_current_user():
    """Your existing authentication dependency"""
    # Return user object with id, role, project_id
    pass

async def get_current_project():
    """Your existing project dependency"""
    # Return project object with id
    pass

def get_workspace(user_id: str, user_role: str, project_id: str) -> str:
    """Generate workspace name based on NeuroMentor context"""
    return f"project_{project_id}_{user_role}_{user_id}"

@router.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_lightrag(
    path: str,
    request: Request,
    user = Depends(get_current_user),
    project = Depends(get_current_project),
):
    """
    Proxy all requests to LightRAG server, injecting LIGHTRAG-WORKSPACE header.
    
    This allows the LightRAG Web UI to work with workspace isolation without
    modifying the UI code.
    """
    workspace = get_workspace(user.id, user.role, project.id)
    
    # Get the full URL path
    url = f"{LIGHTRAG_BASE_URL}/{path}"
    
    # Forward query parameters
    if request.url.query:
        url += f"?{request.url.query}"
    
    # Prepare headers (exclude host and connection)
    headers = {
        key: value
        for key, value in request.headers.items()
        if key.lower() not in ["host", "connection", "content-length"]
    }
    
    # CRITICAL: Inject workspace header
    headers["LIGHTRAG-WORKSPACE"] = workspace
    
    # Get request body if present
    body = await request.body()
    
    async with httpx.AsyncClient() as client:
        try:
            # Forward the request
            response = await client.request(
                method=request.method,
                url=url,
                headers=headers,
                content=body,
                timeout=300.0,  # Long timeout for file uploads
            )
            
            # Stream the response back
            return StreamingResponse(
                content=response.iter_bytes(),
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.headers.get("content-type"),
            )
        except httpx.RequestError as e:
            raise HTTPException(status_code=502, detail=f"LightRAG server error: {str(e)}")
```

#### Step 2: Update NeuroMentor Frontend

**File**: `neuromentor-frontend/components/LightRAGEmbedded.tsx`

```tsx
import React, { useEffect, useRef } from 'react';

interface LightRAGEmbeddedProps {
  projectId: string;
  userId: string;
  userRole: 'mentor' | 'mentee';
}

export const LightRAGEmbedded: React.FC<LightRAGEmbeddedProps> = ({
  projectId,
  userId,
  userRole,
}) => {
  const iframeRef = useRef<HTMLIFrameElement>(null);

  useEffect(() => {
    // Ensure iframe loads with proper authentication context
    // The proxy will handle workspace injection
  }, [projectId, userId, userRole]);

  return (
    <div style={{ width: '100%', height: '100vh' }}>
      <iframe
        ref={iframeRef}
        src={`/api/lightrag-proxy/webui`}
        style={{
          width: '100%',
          height: '100%',
          border: 'none',
        }}
        title="LightRAG Knowledge Base"
        allow="fullscreen"
      />
    </div>
  );
};
```

### Pros & Cons

**Pros:**
- ✅ Full UI functionality without custom development
- ✅ Automatic updates when LightRAG UI improves
- ✅ Rich features (graph visualization, etc.)

**Cons:**
- ❌ Requires proxy server (additional complexity)
- ❌ Less control over UI/UX
- ❌ Potential iframe security restrictions
- ❌ Harder to customize styling to match NeuroMentor

---

## Option 2: Custom UI Using API (Recommended)

### Overview
Build custom React components in NeuroMentor that call LightRAG's REST API directly. This gives you full control over the UI while leveraging LightRAG's backend.

### Architecture
```
NeuroMentor Frontend (Custom Components)
    ↓ (REST API calls)
NeuroMentor Backend (LightRAG Client)
    ↓ (adds LIGHTRAG-WORKSPACE header)
LightRAG Server (port 9621)
```

### Implementation

#### Step 1: Create LightRAG Client in Backend

**File**: `neuromentor-backend/services/lightrag_client.py`

```python
import httpx
from typing import Optional, List, Dict, Any
from fastapi import HTTPException

class LightRAGClient:
    """Client for interacting with LightRAG API"""
    
    def __init__(self, base_url: str = "http://localhost:9621"):
        self.base_url = base_url.rstrip("/")
        self.client = httpx.AsyncClient(timeout=300.0)
    
    def _get_workspace(self, project_id: str, user_id: str, user_role: str) -> str:
        """Generate workspace name based on NeuroMentor context"""
        return f"project_{project_id}_{user_role}_{user_id}"
    
    async def query(
        self,
        project_id: str,
        user_id: str,
        user_role: str,
        query: str,
        mode: str = "hybrid",
        **kwargs
    ) -> Dict[str, Any]:
        """Query the knowledge base"""
        workspace = self._get_workspace(project_id, user_id, user_role)
        
        response = await self.client.post(
            f"{self.base_url}/query",
            headers={"LIGHTRAG-WORKSPACE": workspace},
            json={
                "query": query,
                "mode": mode,
                **kwargs
            }
        )
        response.raise_for_status()
        return response.json()
    
    async def upload_document(
        self,
        project_id: str,
        user_id: str,
        user_role: str,
        file_content: bytes,
        filename: str,
    ) -> Dict[str, Any]:
        """Upload a document"""
        workspace = self._get_workspace(project_id, user_id, user_role)
        
        response = await self.client.post(
            f"{self.base_url}/documents/upload",
            headers={"LIGHTRAG-WORKSPACE": workspace},
            files={"file": (filename, file_content)},
        )
        response.raise_for_status()
        return response.json()
    
    async def list_documents(
        self,
        project_id: str,
        user_id: str,
        user_role: str,
    ) -> List[Dict[str, Any]]:
        """List all documents"""
        workspace = self._get_workspace(project_id, user_id, user_role)
        
        response = await self.client.get(
            f"{self.base_url}/documents/list",
            headers={"LIGHTRAG-WORKSPACE": workspace},
        )
        response.raise_for_status()
        return response.json()
    
    async def delete_document(
        self,
        project_id: str,
        user_id: str,
        user_role: str,
        doc_ids: List[str],
    ) -> Dict[str, Any]:
        """Delete documents by IDs"""
        workspace = self._get_workspace(project_id, user_id, user_role)
        
        response = await self.client.post(
            f"{self.base_url}/documents/delete_document",
            headers={"LIGHTRAG-WORKSPACE": workspace},
            json={"doc_ids": doc_ids},
        )
        response.raise_for_status()
        return response.json()
    
    async def get_pipeline_status(
        self,
        project_id: str,
        user_id: str,
        user_role: str,
    ) -> Dict[str, Any]:
        """Get document processing pipeline status"""
        workspace = self._get_workspace(project_id, user_id, user_role)
        
        response = await self.client.get(
            f"{self.base_url}/documents/pipeline_status",
            headers={"LIGHTRAG-WORKSPACE": workspace},
        )
        response.raise_for_status()
        return response.json()
    
    async def get_track_status(
        self,
        project_id: str,
        user_id: str,
        user_role: str,
        track_id: str,
    ) -> Dict[str, Any]:
        """Get status of a document processing track"""
        workspace = self._get_workspace(project_id, user_id, user_role)
        
        response = await self.client.get(
            f"{self.base_url}/track_status/{track_id}",
            headers={"LIGHTRAG-WORKSPACE": workspace},
        )
        response.raise_for_status()
        return response.json()
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()

# Singleton instance
lightrag_client = LightRAGClient()
```

#### Step 2: Create Backend Routes

**File**: `neuromentor-backend/routes/rag_routes.py`

```python
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from typing import List
from services.lightrag_client import lightrag_client

router = APIRouter(prefix="/api/rag", tags=["rag"])

# Your existing auth dependencies
async def get_current_user():
    """Return authenticated user"""
    pass

async def get_current_project():
    """Return current project context"""
    pass

@router.post("/query")
async def query_knowledge_base(
    query: str,
    mode: str = "hybrid",
    user = Depends(get_current_user),
    project = Depends(get_current_project),
):
    """Query the knowledge base"""
    try:
        result = await lightrag_client.query(
            project_id=project.id,
            user_id=user.id,
            user_role=user.role,
            query=query,
            mode=mode,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    user = Depends(get_current_user),
    project = Depends(get_current_project),
):
    """Upload a document to the knowledge base"""
    try:
        file_content = await file.read()
        result = await lightrag_client.upload_document(
            project_id=project.id,
            user_id=user.id,
            user_role=user.role,
            file_content=file_content,
            filename=file.filename,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents")
async def list_documents(
    user = Depends(get_current_user),
    project = Depends(get_current_project),
):
    """List all documents in the knowledge base"""
    try:
        documents = await lightrag_client.list_documents(
            project_id=project.id,
            user_id=user.id,
            user_role=user.role,
        )
        return {"documents": documents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/documents")
async def delete_documents(
    doc_ids: List[str],
    user = Depends(get_current_user),
    project = Depends(get_current_project),
):
    """Delete documents from the knowledge base"""
    try:
        result = await lightrag_client.delete_document(
            project_id=project.id,
            user_id=user.id,
            user_role=user.role,
            doc_ids=doc_ids,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents/status")
async def get_pipeline_status(
    user = Depends(get_current_user),
    project = Depends(get_current_project),
):
    """Get document processing pipeline status"""
    try:
        status = await lightrag_client.get_pipeline_status(
            project_id=project.id,
            user_id=user.id,
            user_role=user.role,
        )
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents/track/{track_id}")
async def get_track_status(
    track_id: str,
    user = Depends(get_current_user),
    project = Depends(get_current_project),
):
    """Get status of a specific document processing track"""
    try:
        status = await lightrag_client.get_track_status(
            project_id=project.id,
            user_id=user.id,
            user_role=user.role,
            track_id=track_id,
        )
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

#### Step 3: Create Frontend Components

**File**: `neuromentor-frontend/components/KnowledgeBaseManager.tsx`

```tsx
import React, { useState, useEffect } from 'react';
import { useAuth } from '../hooks/useAuth';
import { useProject } from '../hooks/useProject';

interface Document {
  doc_id: string;
  filename: string;
  status: string;
  created_at: string;
  summary?: string;
}

export const KnowledgeBaseManager: React.FC = () => {
  const { user } = useAuth();
  const { project } = useProject();
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [pipelineStatus, setPipelineStatus] = useState<any>(null);

  useEffect(() => {
    loadDocuments();
    loadPipelineStatus();
    // Poll pipeline status every 2 seconds
    const interval = setInterval(loadPipelineStatus, 2000);
    return () => clearInterval(interval);
  }, [project, user]);

  const loadDocuments = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/rag/documents', {
        headers: {
          'Authorization': `Bearer ${user.token}`,
        },
      });
      const data = await response.json();
      setDocuments(data.documents || []);
    } catch (error) {
      console.error('Failed to load documents:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadPipelineStatus = async () => {
    try {
      const response = await fetch('/api/rag/documents/status', {
        headers: {
          'Authorization': `Bearer ${user.token}`,
        },
      });
      const data = await response.json();
      setPipelineStatus(data);
    } catch (error) {
      console.error('Failed to load pipeline status:', error);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      setUploading(true);
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch('/api/rag/documents/upload', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${user.token}`,
        },
        body: formData,
      });

      if (response.ok) {
        const result = await response.json();
        console.log('Upload successful:', result);
        // Reload documents after upload
        setTimeout(loadDocuments, 1000);
      } else {
        throw new Error('Upload failed');
      }
    } catch (error) {
      console.error('Upload error:', error);
      alert('Failed to upload document');
    } finally {
      setUploading(false);
      event.target.value = ''; // Reset input
    }
  };

  const handleDelete = async (docIds: string[]) => {
    if (!confirm(`Delete ${docIds.length} document(s)?`)) return;

    try {
      const response = await fetch('/api/rag/documents', {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${user.token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ doc_ids: docIds }),
      });

      if (response.ok) {
        loadDocuments();
      } else {
        throw new Error('Delete failed');
      }
    } catch (error) {
      console.error('Delete error:', error);
      alert('Failed to delete documents');
    }
  };

  return (
    <div className="knowledge-base-manager">
      <h2>Knowledge Base Documents</h2>

      {/* Upload Section */}
      <div className="upload-section">
        <input
          type="file"
          onChange={handleFileUpload}
          disabled={uploading}
          accept=".pdf,.txt,.docx,.md"
        />
        {uploading && <span>Uploading...</span>}
      </div>

      {/* Pipeline Status */}
      {pipelineStatus?.busy && (
        <div className="pipeline-status">
          <p>Processing: {pipelineStatus.job_name}</p>
          <p>{pipelineStatus.latest_message}</p>
          {pipelineStatus.docs > 0 && (
            <p>
              Progress: {pipelineStatus.cur_batch} / {pipelineStatus.batchs} batches
            </p>
          )}
        </div>
      )}

      {/* Documents List */}
      {loading ? (
        <p>Loading documents...</p>
      ) : (
        <div className="documents-list">
          {documents.length === 0 ? (
            <p>No documents uploaded yet.</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Filename</th>
                  <th>Status</th>
                  <th>Created</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {documents.map((doc) => (
                  <tr key={doc.doc_id}>
                    <td>{doc.filename}</td>
                    <td>{doc.status}</td>
                    <td>{new Date(doc.created_at).toLocaleDateString()}</td>
                    <td>
                      <button onClick={() => handleDelete([doc.doc_id])}>
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
};
```

**File**: `neuromentor-frontend/components/MentorCopilot.tsx`

```tsx
import React, { useState } from 'react';
import { useAuth } from '../hooks/useAuth';
import { useProject } from '../hooks/useProject';

export const MentorCopilot: React.FC = () => {
  const { user } = useAuth();
  const { project } = useProject();
  const [query, setQuery] = useState('');
  const [response, setResponse] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [mode, setMode] = useState<'hybrid' | 'local' | 'global' | 'naive'>('hybrid');

  const handleQuery = async () => {
    if (!query.trim()) return;

    try {
      setLoading(true);
      const result = await fetch('/api/rag/query', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${user.token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: query,
          mode: mode,
        }),
      });

      const data = await result.json();
      setResponse(data.response || data.answer || 'No response');
    } catch (error) {
      console.error('Query error:', error);
      setResponse('Error: Failed to query knowledge base');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mentor-copilot">
      <h2>Mentor Copilot</h2>
      <p>Ask questions about neurodiversity and STEM mentorship</p>

      <div className="query-controls">
        <select value={mode} onChange={(e) => setMode(e.target.value as any)}>
          <option value="hybrid">Hybrid Mode</option>
          <option value="local">Local Mode</option>
          <option value="global">Global Mode</option>
          <option value="naive">Naive Mode</option>
        </select>
      </div>

      <div className="query-input">
        <textarea
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter your question..."
          rows={4}
        />
        <button onClick={handleQuery} disabled={loading || !query.trim()}>
          {loading ? 'Querying...' : 'Ask'}
        </button>
      </div>

      {response && (
        <div className="response">
          <h3>Response:</h3>
          <div className="response-content">{response}</div>
        </div>
      )}
    </div>
  );
};
```

### Pros & Cons

**Pros:**
- ✅ Full control over UI/UX
- ✅ Seamless integration with NeuroMentor design
- ✅ Easy to customize features
- ✅ No iframe limitations
- ✅ Better performance (no proxy overhead)

**Cons:**
- ❌ Requires building custom components
- ❌ Need to maintain UI code
- ❌ No built-in graph visualization (would need separate library)

---

## Option 3: Component Extraction

### Overview
Extract React components from LightRAG's WebUI source code and adapt them for NeuroMentor. This is the most complex but most integrated approach.

### Implementation Steps

1. **Locate Components**: Browse `lightrag_webui/src/components/`
2. **Extract Needed Components**: Copy relevant components (DocumentList, QueryInterface, etc.)
3. **Adapt API Calls**: Replace direct API calls with your backend proxy/client
4. **Update Styling**: Match NeuroMentor's design system
5. **Handle Workspace**: Inject workspace context into all API calls

**Note**: This approach requires significant development effort and ongoing maintenance as LightRAG updates.

---

## API Endpoints Reference

### Document Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/documents/upload` | POST | Upload a document (multipart/form-data) |
| `/documents/list` | GET | List all documents |
| `/documents/delete_document` | POST | Delete documents by IDs |
| `/documents/pipeline_status` | GET | Get processing pipeline status |
| `/documents/scan` | POST | Scan input directory for new documents |
| `/track_status/{track_id}` | GET | Get status of a specific processing track |

### Query

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/query` | POST | Query the knowledge base |
| `/query/stream` | POST | Stream query response |
| `/query/data` | POST | Get query data with references |

### Query Modes

- `naive`: Simple vector search
- `local`: Entity-focused retrieval
- `global`: Relationship-focused retrieval
- `hybrid`: Combines local and global (recommended)
- `mix`: Default mode, balances all approaches

---

## Workspace Isolation

### Workspace Naming Strategy

For NeuroMentor, use this pattern:
```
project_{project_id}_{user_role}_{user_id}
```

**Examples:**
- `project_123_mentor_456` - Mentor's workspace in project 123
- `project_123_mentee_789` - Mentee's workspace in project 123
- `project_123_shared` - Shared workspace for project 123 (optional)

### Header Injection

All API requests to LightRAG must include:
```http
LIGHTRAG-WORKSPACE: project_{project_id}_{user_role}_{user_id}
```

### Automatic Workspace Creation

LightRAG automatically creates storage structures when a workspace is first accessed. No manual setup required.

---

## Recommendation

**For NeuroMentor, we recommend Option 2 (Custom UI Using API)** because:

1. **Full Control**: Match NeuroMentor's design language exactly
2. **Simpler Architecture**: Direct API calls, no proxy complexity
3. **Better UX**: Seamless integration with existing NeuroMentor features
4. **Maintainable**: Clear separation of concerns
5. **Scalable**: Easy to add custom features (e.g., document sharing between mentors)

The custom components can be built incrementally:
1. Start with document upload/list/delete
2. Add query interface
3. Add advanced features (graph visualization, etc.) as needed

---

## Next Steps

1. **Choose Integration Approach**: Decide on Option 1, 2, or 3
2. **Set Up LightRAG Server**: Ensure it's running on port 9621
3. **Implement Backend Client/Routes**: Create the integration layer
4. **Build Frontend Components**: Create UI components
5. **Test Workspace Isolation**: Verify data separation works correctly
6. **Deploy**: Integrate into your production environment

---

## Additional Resources

- **LightRAG API Documentation**: `lightrag/api/README.md`
- **LightRAG WebUI Source**: `lightrag_webui/src/`
- **Workspace Isolation Demo**: See `workspace_isolation_demo.py` (if created)

---

## Questions?

If you need help with:
- Specific API endpoint details
- Workspace naming strategies
- Error handling
- Performance optimization

Refer to the LightRAG source code or API documentation for detailed information.
