"""RAG tool - search local knowledge base."""
from app.tools.base import BaseTool
from app.core.embedding import ONNXEmbeddingProvider
from app.db.vector_store import vector_store


class KnowledgeSearchTool(BaseTool):
    name = "knowledge_search"
    description = (
        "Search the uploaded knowledge base documents for relevant information. "
        "Use this FIRST before web_search when the user asks about topics covered "
        "in your uploaded documents. Always cite the source filename in your answer."
    )
    parameters = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search query for the knowledge base"},
            "top_k": {"type": "integer", "description": "Number of results", "default": 5},
        },
        "required": ["query"],
    }

    def __init__(self, agent_id: str = ""):
        self.agent_id = agent_id
        self._embedder: ONNXEmbeddingProvider | None = None

    def _get_embedder(self) -> ONNXEmbeddingProvider:
        if self._embedder is None:
            self._embedder = ONNXEmbeddingProvider()
        return self._embedder

    async def execute(self, query: str, top_k: int = 5) -> str:
        if not self.agent_id:
            return "Error: Knowledge base not configured for this agent."

        count = vector_store.count(self.agent_id)
        if count == 0:
            return "Knowledge base is empty. Upload documents first."

        embedder = self._get_embedder()
        q_embedding = embedder.embed_query(query)

        results = vector_store.search(self.agent_id, q_embedding, top_k=top_k)

        if not results:
            return "No relevant information found in the knowledge base."

        lines = []
        for i, r in enumerate(results):
            source = r["metadata"].get("source", "unknown")
            distance = r["distance"]
            # distance is cosine distance; convert to similarity score
            score = max(0, 1 - distance)
            lines.append(
                f"[{i + 1}] Source: {source} (relevance: {score:.0%})\n"
                f"{r['doc'][:600]}"
            )

        return "\n\n---\n\n".join(lines)
