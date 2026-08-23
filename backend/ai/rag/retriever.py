import logging
from typing import List, Dict, Any
from .index_manager import FAISSIndexManager
from .embedder import Embedder

logger = logging.getLogger(__name__)

class Retriever:
    def __init__(self, index_manager: FAISSIndexManager, embedder: Embedder):
        self.index_manager = index_manager
        self.embedder = embedder

    def retrieve(self, query: str, topic_filter: str = None, k: int = 5) -> List[Dict[str, Any]]:
        logger.info(f"Retrieving for query: '{query}', filter: {topic_filter}")
        query_vector = self.embedder.embed(query)
        
        fetch_k = k * 5 if topic_filter else k
        raw_results = self.index_manager.search(query_vector, k=fetch_k)
        
        if topic_filter:
            norm_filter = topic_filter.strip().lower()
            filtered = [
                res for res in raw_results 
                if res.get('metadata', {}).get('topic', '').strip().lower() == norm_filter or
                   norm_filter in res.get('metadata', {}).get('topic', '').strip().lower()
            ]
            if filtered:
                return filtered[:k]
            # Graceful fallback to semantic search results
            return raw_results[:k]
            
        return raw_results[:k]
