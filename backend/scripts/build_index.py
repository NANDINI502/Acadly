import os
import sys
import logging

# Ensure backend module can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ai.rag.chunker import SemanticChunker
from ai.rag.embedder import Embedder
from ai.rag.index_manager import FAISSIndexManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    pdf_path = os.path.join(base_dir, '..', 'content', 'Introduction_to_algorithms_3rd_edition.pdf')
    index_dir = os.path.join(base_dir, 'data', 'faiss_index')
    
    if not os.path.exists(pdf_path):
        logger.error(f"PDF not found at {pdf_path}")
        return

    logger.info("Starting chunking process...")
    chunker = SemanticChunker()
    chunks = chunker.chunk_pdf(pdf_path)
    
    topic_counts = {}
    for c in chunks:
        topic = c['metadata']['topic']
        topic_counts[topic] = topic_counts.get(topic, 0) + 1
        
    logger.info(f"Total chunks generated: {len(chunks)}")
    for topic, count in topic_counts.items():
        logger.info(f"  - {topic}: {count} chunks")

    logger.info("Embedding chunks and building index...")
    embedder = Embedder()
    index_manager = FAISSIndexManager()
    
    index_manager.build_index(chunks, embedder)
    index_manager.save_index(index_dir)
    
    logger.info(f"Index successfully saved to {index_dir}")

if __name__ == "__main__":
    main()
