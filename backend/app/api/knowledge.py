"""Knowledge base API - document upload, list, delete."""
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.core.document_parser import DocumentParser, chunk_text
from app.core.embedding import ONNXEmbeddingProvider
from app.db.vector_store import vector_store

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])

# Lazy-load embedding model (loaded once on first use)
_embedder: ONNXEmbeddingProvider | None = None


def get_embedder() -> ONNXEmbeddingProvider:
    global _embedder
    if _embedder is None:
        _embedder = ONNXEmbeddingProvider()
    return _embedder


@router.post("/{agent_id}/upload")
async def upload_document(agent_id: str, file: UploadFile = File(...)):
    """Upload a document to an agent's knowledge base."""
    if not file.filename:
        raise HTTPException(400, "No filename provided")

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if f".{ext}" not in DocumentParser.SUPPORTED:
        raise HTTPException(400, f"Unsupported format: .{ext}")

    try:
        content = await file.read()
        text = DocumentParser.parse(content, file.filename)
    except Exception as e:
        raise HTTPException(400, f"Failed to parse file: {e}")

    if not text.strip():
        raise HTTPException(400, "Document contains no extractable text")

    # Split into chunks
    chunks = chunk_text(text, chunk_size=500, overlap=100)
    if not chunks:
        raise HTTPException(400, "Document too short after chunking")

    # Generate embeddings
    embedder = get_embedder()
    embeddings = embedder.embed(chunks)

    # Store in vector DB
    metadatas = [{"source": file.filename, "chunk_index": i} for i in range(len(chunks))]
    ids = vector_store.add_documents(agent_id, chunks, embeddings, metadatas)

    return {
        "filename": file.filename,
        "chunks": len(chunks),
        "ids": ids,
        "status": "ok",
    }


@router.get("/{agent_id}/documents")
async def list_documents(agent_id: str):
    """List documents in an agent's knowledge base."""
    docs = vector_store.list_documents(agent_id)
    total_chunks = vector_store.count(agent_id)
    return {"documents": docs, "total_chunks": total_chunks}


@router.delete("/{agent_id}/documents")
async def clear_knowledge(agent_id: str):
    """Clear all documents for an agent."""
    vector_store.delete_collection(agent_id)
    return {"status": "ok"}
