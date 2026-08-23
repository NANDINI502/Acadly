import os
import logging
from typing import Dict, Any, List
from .rag.index_manager import FAISSIndexManager
from .rag.embedder import Embedder
from .rag.retriever import Retriever
from .llm.ollama_client import OllamaClient
from .llm.prompts import (
    QUESTION_GEN_SYSTEM, QUESTION_GEN_TEMPLATE,
    EVALUATION_SYSTEM, EVALUATION_TEMPLATE,
    DISPUTE_SYSTEM, DISPUTE_TEMPLATE
)

logger = logging.getLogger(__name__)

class AIPipeline:
    def __init__(self, retriever: Retriever, ollama_client: OllamaClient):
        self.retriever = retriever
        self.llm = ollama_client

    def _format_context(self, chunks: List[Dict[str, Any]]) -> str:
        return "\n\n".join([f"--- Chunk ---\n{c['text']}" for c in chunks])

    async def generate_question(self, topic: str, difficulty: str, marks: float, variation_seed: int) -> Dict[str, Any]:
        chunks = self.retriever.retrieve(query=f"{topic} questions exam", topic_filter=topic, k=3)
        context = self._format_context(chunks)
        
        prompt = QUESTION_GEN_TEMPLATE.format(
            retrieved_context=context,
            topic=topic,
            difficulty=difficulty,
            marks=marks,
            variation_seed=variation_seed
        )
        
        result = await self.llm.generate_json(prompt, system=QUESTION_GEN_SYSTEM)
        result["source_chunks"] = chunks
        return result

    async def evaluate_answer(self, question_text: str, rubric: str, ideal_answer: str, student_answer: str, max_marks: float) -> Dict[str, Any]:
        chunks = self.retriever.retrieve(query=question_text, k=2)
        context = self._format_context(chunks)
        
        prompt = EVALUATION_TEMPLATE.format(
            retrieved_context=context,
            question=question_text,
            max_marks=max_marks,
            rubric=rubric,
            ideal_answer=ideal_answer,
            student_answer=student_answer
        )
        
        result = await self.llm.generate_json(prompt, system=EVALUATION_SYSTEM)
        return result

    async def handle_dispute(self, question_text: str, rubric: str, student_answer: str, original_score: float, original_reasoning: str, student_argument: str, conversation_history: list) -> Dict[str, Any]:
        chunks = self.retriever.retrieve(query=student_argument, k=2)
        context = self._format_context(chunks)
        
        prompt = DISPUTE_TEMPLATE.format(
            retrieved_context=context,
            question=question_text,
            rubric=rubric,
            student_answer=student_answer,
            original_score=original_score,
            original_reasoning=original_reasoning,
            student_argument=student_argument,
            conversation_history=conversation_history
        )
        
        result = await self.llm.generate_json(prompt, system=DISPUTE_SYSTEM)
        return result


_pipeline_instance = None

def get_pipeline(index_dir: str = None) -> AIPipeline:
    global _pipeline_instance
    if _pipeline_instance is not None:
        return _pipeline_instance

    if index_dir is None:
        # Default index directory based on standard layout
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        index_dir = os.path.join(base_dir, "data", "faiss_index")
        
    embedder = Embedder()
    index_manager = FAISSIndexManager()
    
    try:
        index_manager.load_index(index_dir)
    except Exception as e:
        logger.warning(f"FAISS index at {index_dir} not loaded ({e}). Semantic searches will return empty fallback.")
        
    retriever = Retriever(index_manager, embedder)
    client = OllamaClient()
    
    _pipeline_instance = AIPipeline(retriever, client)
    return _pipeline_instance
