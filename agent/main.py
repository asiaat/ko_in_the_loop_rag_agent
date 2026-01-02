"""FastAPI entry point for the Interactive RAG Agent.

This wraps the AGUI app with CORS and additional endpoints.
"""

import json
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Any

from agent import app as agui_app
from utils.db_utils import DatabasePool, list_documents

# API Models for Swagger Documentation
class DocumentMetadata(BaseModel):
    id: str
    title: str
    source: str
    metadata: Optional[Any] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

class DocumentListResponse(BaseModel):
    documents: List[DocumentMetadata]

# Create FastAPI wrapper for additional endpoints and CORS
api = FastAPI(
    title="Interactive RAG Agent API",
    description="RAG agent with human-in-the-loop source validation via AG-UI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware for frontend communication
api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@api.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint for load balancers."""
    return {"status": "healthy", "service": "rag-agent"}


@api.get("/api/documents", tags=["Knowledge Base"])
async def get_documents(limit: int = 100, offset: int = 0):
    """Fetch indexed documents from the database."""
    try:
        pool = await DatabasePool.get_pool()
        async with pool.acquire() as conn:
            # Query as plain JSON strings to bypass all Python type issues
            rows = await conn.fetch(
                """
                SELECT json_build_object(
                    'id', id::text,
                    'title', title,
                    'source', source,
                    'metadata', metadata,
                    'created_at', created_at::text,
                    'updated_at', updated_at::text
                ) as doc_json 
                FROM documents 
                ORDER BY created_at DESC 
                LIMIT $1 OFFSET $2
                """,
                limit, offset
            )
            
            # rows[0]['doc_json'] is already a dict or a string depending on driver
            serializable_docs = []
            for row in rows:
                doc = row["doc_json"]
                if isinstance(doc, str):
                    serializable_docs.append(json.loads(doc))
                else:
                    serializable_docs.append(doc)
                    
            return {"documents": serializable_docs}
    except Exception as e:
        import traceback
        import sys
        print(f"CRITICAL ERROR in get_documents: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        raise HTTPException(status_code=500, detail=f"SQL error: {str(e)}")


# Mount AGUIApp at root - this handles the AG-UI protocol
# Note: Mount this LAST to ensure documentation and custom endpoints are matched first
api.mount("/", agui_app)


if __name__ == "__main__":
    uvicorn.run(api, host="0.0.0.0", port=8000)
