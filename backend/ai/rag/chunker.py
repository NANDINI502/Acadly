import fitz  # PyMuPDF
import re
import uuid
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class SemanticChunker:
    def __init__(self):
        self.topic_keywords = {
            'Divide and Conquer': ['divide and conquer', 'merge sort', 'quicksort', 'recurrences', 'master theorem'],
            'Dynamic Programming': ['dynamic programming', 'lcs', 'knapsack', 'matrix chain', 'optimal bst'],
            'Greedy Algorithms': ['greedy', 'activity selection', 'huffman', 'fractional knapsack'],
            'Graph Algorithms': ['graph', 'bfs', 'dfs', 'mst', 'shortest path', 'dijkstra', 'bellman-ford', 'floyd-warshall'],
            'Sorting': ['insertion sort', 'heapsort', 'counting sort', 'radix sort', 'sorting'],
            'Recurrences and Complexity': ['asymptotic', 'recurrence', 'amortized', 'complexity', 'theta', 'big o'],
            'NP-Completeness': ['np-complete', 'p and np', 'np-hard', 'reduction']
        }

    def determine_topic(self, text: str) -> str:
        text_lower = text.lower()
        best_topic = "General"
        max_matches = 0
        for topic, keywords in self.topic_keywords.items():
            matches = sum(1 for kw in keywords if kw in text_lower)
            if matches > max_matches:
                max_matches = matches
                best_topic = topic
        return best_topic
        
    def determine_type(self, text: str) -> str:
        text_lower = text.lower()
        if 'theorem' in text_lower[:100]: return 'theorem'
        if 'proof' in text_lower[:100]: return 'proof'
        if 'algorithm' in text_lower[:100] or 'procedure' in text_lower[:100]: return 'algorithm'
        if 'example' in text_lower[:100]: return 'example'
        if 'complexity' in text_lower[:100] or 'time' in text_lower[:100]: return 'complexity'
        return 'concept'

    def chunk_pdf(self, pdf_path: str) -> List[Dict[str, Any]]:
        logger.info(f"Extracting and chunking PDF: {pdf_path}")
        try:
            doc = fitz.open(pdf_path)
        except Exception as e:
            logger.error(f"Failed to open PDF: {e}")
            return []

        chunks = []
        current_chunk_text = []
        current_chapter = "Unknown"
        current_section = "Unknown"
        current_page_start = 1
        
        # Heuristics for headers
        # ALL CAPS line or lines starting with numbers like 2.1
        header_pattern = re.compile(r'^(\d+\.\d+(?:\.\d+)?\s+.*|[A-Z\s]{5,})$')
        
        def save_chunk(text_lines, page_end):
            text = " ".join(text_lines).strip()
            # Token approximation
            token_count = len(text.split()) / 0.75
            if token_count > 30: # Ignore very small fragments
                topic = self.determine_topic(text)
                chunk_type = self.determine_type(text)
                chunks.append({
                    "chunk_id": str(uuid.uuid4()),
                    "text": text,
                    "metadata": {
                        "topic": topic,
                        "subtopic": current_section,
                        "chunk_type": chunk_type,
                        "chapter": current_chapter,
                        "section": current_section,
                        "page_range": f"{current_page_start}-{page_end}"
                    }
                })

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text")
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            for line in lines:
                if header_pattern.match(line):
                    if current_chunk_text:
                        save_chunk(current_chunk_text, page_num + 1)
                        current_chunk_text = []
                        current_page_start = page_num + 1
                    
                    if re.match(r'^\d+\.\d+', line):
                        current_section = line
                    else:
                        current_chapter = line
                
                current_chunk_text.append(line)
                
                # Split if chunk gets too large (approx 800 tokens = ~600 words)
                if len(" ".join(current_chunk_text).split()) > 600:
                    save_chunk(current_chunk_text, page_num + 1)
                    current_chunk_text = []
                    current_page_start = page_num + 1

        if current_chunk_text:
            save_chunk(current_chunk_text, len(doc))

        logger.info(f"Created {len(chunks)} chunks.")
        return chunks
