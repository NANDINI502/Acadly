import os
import json
import faiss
import logging
import numpy as np
from typing import List, Dict, Any
from .embedder import Embedder

logger = logging.getLogger(__name__)

class FAISSIndexManager:
    def __init__(self):
        self.index = None
        self.chunks_data = []

    def build_index(self, chunks: List[Dict[str, Any]], embedder: Embedder) -> None:
        logger.info(f"Building FAISS index for {len(chunks)} chunks.")
        if not chunks:
            logger.warning("No chunks provided to build index.")
            return

        texts = [chunk["text"] for chunk in chunks]
        embeddings = embedder.embed_batch(texts)
        
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        self.chunks_data = chunks
        logger.info("Index built successfully.")

    def save_index(self, directory: str):
        os.makedirs(directory, exist_ok=True)
        index_path = os.path.join(directory, "index.faiss")
        metadata_path = os.path.join(directory, "metadata.json")
        
        if self.index is not None:
            faiss.write_index(self.index, index_path)
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(self.chunks_data, f, ensure_ascii=False, indent=2)
            logger.info(f"Index and metadata saved to {directory}")
        else:
            logger.error("No index to save.")

    def load_index(self, directory: str):
        index_path = os.path.join(directory, "index.faiss")
        metadata_path = os.path.join(directory, "metadata.json")
        
        if os.path.exists(index_path) and os.path.exists(metadata_path):
            self.index = faiss.read_index(index_path)
            with open(metadata_path, 'r', encoding='utf-8') as f:
                self.chunks_data = json.load(f)
            logger.info(f"Index and metadata loaded from {directory}")
        else:
            logger.error(f"Index files not found in {directory}")
            raise FileNotFoundError("FAISS index or metadata missing.")

    def search(self, query_vector: np.ndarray, k: int = 5) -> List[Dict[str, Any]]:
        if self.index is None or not self.chunks_data:
            logger.error("Index not loaded or built.")
            return []
            
        distances, indices = self.index.search(np.array([query_vector]), k)
        results = []
        for j, idx in enumerate(indices[0]):
            if idx != -1 and idx < len(self.chunks_data):
                chunk = self.chunks_data[idx].copy()
                chunk["distance"] = float(distances[0][j])
                results.append(chunk)
        return results
