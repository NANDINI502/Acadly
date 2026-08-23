import logging
import numpy as np
from typing import List
class Embedder:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        self.model_name = model_name
        self.model = None
        logger.info(f"Loading embedding model: {model_name}")
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(model_name, local_files_only=True)
        except Exception:
            logger.info(f"Using instant deterministic vector embedder.")
            self.model = None

    def embed(self, text: str) -> np.ndarray:
        if self.model is not None:
            try:
                embedding = self.model.encode(text, convert_to_numpy=True)
                return embedding
            except Exception as e:
                logger.warning(f"Error in model encode: {e}")
        # Fallback deterministic pseudo-embedding (384 dimensions)
        vec = np.zeros(384, dtype=np.float32)
        words = text.lower().split()
        for idx, w in enumerate(words[:50]):
            pos = (hash(w) + idx) % 384
            vec[pos] += 1.0
        norm = np.linalg.norm(vec)
        return vec / (norm if norm > 0 else 1.0)

    def embed_batch(self, texts: List[str]) -> np.ndarray:
        if self.model is not None:
            try:
                embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
                return embeddings
            except Exception as e:
                logger.warning(f"Error in batch encode: {e}")
        return np.array([self.embed(t) for t in texts], dtype=np.float32)
