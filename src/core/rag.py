import numpy as np
from typing import List, Dict, Tuple
import os
import logging

# Silence HF Hub auth-warning noise when downloading models without a token.
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_UPDATE_CHECK", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TQDM_DISABLE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")

logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("transformers.utils").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("datasets").setLevel(logging.ERROR)

class RAGEngine:
    """
    A simple Retrieval-Augmented Generation engine.
    Uses SentenceTransformers for embeddings and cosine similarity for retrieval.
    """
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name)
        self.documents = []
        self.embeddings = None

    def add_documents(self, docs: List[str]):
        """Encode and add documents to the index."""
        if not docs:
            return
        self.documents.extend(docs)
        new_embeddings = self.model.encode(docs, convert_to_numpy=True)
        
        if self.embeddings is None:
            self.embeddings = new_embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, new_embeddings])

    def query(self, text: str, top_k: int = 3) -> List[Tuple[str, float]]:
        """Query the index and return top_k documents with scores."""
        if self.embeddings is None:
            return []
            
        query_embedding = self.model.encode([text], convert_to_numpy=True)
        
        # Compute cosine similarity
        norm_query = query_embedding / np.linalg.norm(query_embedding, axis=1, keepdims=True)
        norm_docs = self.embeddings / np.linalg.norm(self.embeddings, axis=1, keepdims=True)
        
        scores = np.dot(norm_query, norm_docs.T)[0]
        
        # Get top K indices
        idx = np.argsort(scores)[::-1][:top_k]
        
        return [(self.documents[i], float(scores[i])) for i in idx]

def create_rag_engine(model_name: str = "all-MiniLM-L6-v2"):
    """Create a fresh RAG engine instance."""
    return RAGEngine(model_name)

# Singleton instance for shared use when explicit shared state is desired.
_engine = None

def get_rag_engine():
    global _engine
    if _engine is None:
        _engine = RAGEngine()
    return _engine
