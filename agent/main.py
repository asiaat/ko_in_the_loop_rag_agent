"""FastAPI entry point for the Interactive RAG Agent.

This wraps the AGUI app with CORS and additional endpoints.
"""

import uvicorn
from fastapi import FastAPI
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
    created_at: Optional[Any] = None
    updated_at: Optional[Any] = None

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
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@api.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint for load balancers."""
    return {"status": "healthy", "service": "rag-agent"}


@api.get("/api/documents", response_model=DocumentListResponse, tags=["Knowledge Base"])
async def get_documents(limit: int = 100, offset: int = 0):
    """Fetch indexed documents from the database."""
    pool = await DatabasePool.get_pool()
    documents = await list_documents(pool, limit=limit, offset=offset)
    return {"documents": documents}


# Mount AGUIApp at root - this handles the AG-UI protocol
# Note: Mount this LAST to ensure documentation and custom endpoints are matched first
api.mount("/", agui_app)


if __name__ == "__main__":
    uvicorn.run(api, host="0.0.0.0", port=8000)
