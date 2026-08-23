import os
import json
import logging
import numpy as np
from typing import List, Dict, Any
from .embedder import Embedder

try:
    import faiss
    HAS_FAISS = True
except ImportError:
    HAS_FAISS = False

logger = logging.getLogger(__name__)

class FAISSIndexManager:
    def __init__(self):
        self.index = None
        self.numpy_embeddings = None
        self.chunks_data = []

    def build_index(self, chunks: List[Dict[str, Any]], embedder: Embedder) -> None:
        logger.info(f"Building index for {len(chunks)} chunks.")
        if not chunks:
            logger.warning("No chunks provided to build index.")
            return

        texts = [chunk["text"] for chunk in chunks]
        embeddings = embedder.embed_batch(texts)
        
        dimension = embeddings.shape[1]
        
        if HAS_FAISS:
            self.index = faiss.IndexFlatL2(dimension)
            self.index.add(embeddings)
        else:
            self.numpy_embeddings = embeddings
            
        self.chunks_data = chunks
        logger.info("Index built successfully.")

    def save_index(self, directory: str):
        os.makedirs(directory, exist_ok=True)
        index_path = os.path.join(directory, "index.faiss")
        numpy_path = os.path.join(directory, "embeddings.npy")
        metadata_path = os.path.join(directory, "metadata.json")
        
        if HAS_FAISS and self.index is not None:
            faiss.write_index(self.index, index_path)
        elif self.numpy_embeddings is not None:
            np.save(numpy_path, self.numpy_embeddings)
        else:
            logger.error("No index to save.")
            return

        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(self.chunks_data, f, ensure_ascii=False, indent=2)
        logger.info(f"Index and metadata saved to {directory}")

    def load_index(self, directory: str):
        index_path = os.path.join(directory, "index.faiss")
        numpy_path = os.path.join(directory, "embeddings.npy")
        metadata_path = os.path.join(directory, "metadata.json")
        
        if not os.path.exists(metadata_path):
            raise FileNotFoundError("Metadata missing.")

        with open(metadata_path, 'r', encoding='utf-8') as f:
            self.chunks_data = json.load(f)

        if HAS_FAISS and os.path.exists(index_path):
            self.index = faiss.read_index(index_path)
            logger.info(f"FAISS Index loaded from {directory}")
        elif os.path.exists(numpy_path):
            self.numpy_embeddings = np.load(numpy_path)
            logger.info(f"Numpy embeddings loaded from {directory}")
        else:
            raise FileNotFoundError("Index missing.")

    def search(self, query_vector: np.ndarray, k: int = 5) -> List[Dict[str, Any]]:
        if not self.chunks_data:
            return []
            
        if HAS_FAISS and self.index is not None:
            distances, indices = self.index.search(np.array([query_vector]), k)
            results = []
            for j, idx in enumerate(indices[0]):
                if idx != -1 and idx < len(self.chunks_data):
                    chunk = self.chunks_data[idx].copy()
                    chunk["distance"] = float(distances[0][j])
                    results.append(chunk)
            return results
            
        elif self.numpy_embeddings is not None:
            # Numpy L2 distance fallback
            diff = self.numpy_embeddings - query_vector
            distances = np.sum(diff**2, axis=1)
            indices = np.argsort(distances)[:k]
            
            results = []
            for idx in indices:
                chunk = self.chunks_data[idx].copy()
                chunk["distance"] = float(distances[idx])
                results.append(chunk)
            return results
            
        return []
