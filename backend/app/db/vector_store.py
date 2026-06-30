"""ChromaDB vector store for RAG knowledge base."""
import uuid
import chromadb
from chromadb.config import Settings as ChromaSettings


class VectorStore:
    def __init__(self, persist_dir: str = "./chroma_data"):
        self._client = chromadb.PersistentClient(
            path=persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )

    def get_or_create_collection(self, agent_id: str):
        """Each agent gets its own collection."""
        name = f"agent_{agent_id}"
        try:
            return self._client.get_collection(name)
        except Exception:
            return self._client.create_collection(name)

    def add_documents(
        self,
        agent_id: str,
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict],
    ) -> list[str]:
        """Add document chunks with embeddings. Returns chunk IDs."""
        collection = self.get_or_create_collection(agent_id)
        ids = [str(uuid.uuid4()) for _ in texts]
        collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return ids

    def search(
        self,
        agent_id: str,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[dict]:
        """Search for relevant chunks. Returns list of {doc, metadata, distance}."""
        collection = self.get_or_create_collection(agent_id)
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
        )
        items = []
        if results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                items.append({
                    "id": results["ids"][0][i],
                    "doc": results["documents"][0][i] if results["documents"] else "",
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0,
                })
        return items

    def delete_collection(self, agent_id: str):
        """Remove all documents for an agent."""
        name = f"agent_{agent_id}"
        try:
            self._client.delete_collection(name)
        except Exception:
            pass

    def count(self, agent_id: str) -> int:
        """Return number of chunks in the collection."""
        try:
            collection = self.get_or_create_collection(agent_id)
            return collection.count()
        except Exception:
            return 0

    def list_documents(self, agent_id: str) -> list[dict]:
        """List unique source documents for an agent."""
        try:
            collection = self.get_or_create_collection(agent_id)
            if collection.count() == 0:
                return []
            all_data = collection.get()
            # Deduplicate by source filename
            seen = {}
            if all_data["metadatas"]:
                for meta in all_data["metadatas"]:
                    key = meta.get("source", "unknown")
                    if key not in seen:
                        seen[key] = {"filename": key, "chunks": 1}
                    else:
                        seen[key]["chunks"] += 1
            return list(seen.values())
        except Exception:
            return []


# Global singleton
vector_store = VectorStore()
