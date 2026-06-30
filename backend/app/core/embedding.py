"""Embedding providers: ONNX (local model) or TF-IDF (zero-download fallback)."""
from abc import ABC, abstractmethod
import numpy as np


class EmbeddingProvider(ABC):
    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        """Convert texts to embedding vectors."""

    @abstractmethod
    def embed_query(self, text: str) -> list[float]:
        """Convert a single query text to an embedding vector."""


class TFIDFEmbeddingProvider(EmbeddingProvider):
    """TF-IDF based embeddings using sklearn — pure Python, zero downloads, instant startup."""

    def __init__(self, max_features: int = 384):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self._max_features = max_features
        self._vectorizer: TfidfVectorizer | None = None
        self._corpus: list[str] = []

    def _fit_on_corpus(self, texts: list[str]):
        """Fit TF-IDF on the given text corpus."""
        from sklearn.feature_extraction.text import TfidfVectorizer
        self._vectorizer = TfidfVectorizer(
            max_features=self._max_features,
            lowercase=True,
            strip_accents="unicode",
            analyzer="word",
            ngram_range=(1, 2),
        )
        self._vectorizer.fit(texts)
        self._corpus = texts

    def embed(self, texts: list[str]) -> list[list[float]]:
        all_texts = self._corpus + texts
        self._fit_on_corpus(all_texts)
        vectors = self._vectorizer.transform(texts).toarray()
        # Pad to max_features if needed
        if vectors.shape[1] < self._max_features:
            padded = np.zeros((vectors.shape[0], self._max_features))
            padded[:, :vectors.shape[1]] = vectors
            vectors = padded
        # Normalize
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1
        vectors = vectors / norms
        return vectors.tolist()

    def embed_query(self, text: str) -> list[float]:
        return self.embed([text])[0]


class ONNXEmbeddingProvider(EmbeddingProvider):
    """Local embedding using ChromaDB's built-in ONNX model (requires ~79MB download once)."""

    def __init__(self):
        from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
        self._ef = ONNXMiniLM_L6_V2()

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self._ef(texts)

    def embed_query(self, text: str) -> list[float]:
        return self.embed([text])[0]


# Use TF-IDF as default (zero-download, instant)
# Switch to ONNXEmbeddingProvider for better semantic search quality
def create_embedding_provider(use_onnx: bool = False) -> EmbeddingProvider:
    if use_onnx:
        return ONNXEmbeddingProvider()
    return TFIDFEmbeddingProvider()
