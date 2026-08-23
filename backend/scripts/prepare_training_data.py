import os
import sys
import json
import logging
import random

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from ai.rag.chunker import SemanticChunker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_question_example(chunk: dict) -> dict:
    topic = chunk['metadata']['topic']
    marks = random.choice([5, 10, 15])
    difficulty = random.choice(["medium", "hard", "easy"])
    
    # We simulate a question based on chunk content
    # For real production, we'd use a strong LLM to generate these examples
    instruction = "Generate a question on the topic with the provided difficulty and marks."
    input_text = f"Context: {chunk['text'][:1000]}\nTopic: {topic}\nDifficulty: {difficulty}\nMarks: {marks}"
    
    question_text = f"Explain the key concepts of {topic} as detailed in the text."
    if chunk['metadata']['chunk_type'] == 'algorithm':
        question_text = f"Describe the algorithm and analyze its complexity: {chunk['text'][:100]}..."
        
    output_dict = {
        "question_text": question_text,
        "rubric": "1. Correctness (40%) 2. Complexity Analysis (30%) 3. Example (30%)",
        "ideal_answer": f"The ideal answer should cover the following points from the text: {chunk['text'][:200]}..."
    }
    
    return {
        "instruction": instruction,
        "input": input_text,
        "output": json.dumps(output_dict)
    }

def generate_evaluation_example(chunk: dict) -> dict:
    instruction = "Evaluate the student's answer using the rubric and context."
    question = f"Discuss the concepts of {chunk['metadata']['topic']}."
    rubric = "Accuracy (50%), Depth (50%)"
    student_answer = f"The text says: {chunk['text'][:100]}... but I'm not sure about the rest."
    
    input_text = f"Context: {chunk['text'][:1000]}\nQuestion: {question}\nRubric: {rubric}\nStudent Answer: {student_answer}"
    
    output_dict = {
        "score": random.choice([2.0, 5.0, 7.5]),
        "reasoning": "The student mentioned the basic premise but lacked depth in complexity analysis.",
        "conceptual_gaps": ["Missing complexity bounds", "Incomplete algorithm steps"]
    }
    
    return {
        "instruction": instruction,
        "input": input_text,
        "output": json.dumps(output_dict)
    }

def main():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    pdf_path = os.path.join(base_dir, '..', 'content', 'Introduction_to_algorithms_3rd_edition.pdf')
    out_path = os.path.join(base_dir, 'data', 'training_data.jsonl')
    
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    
    if not os.path.exists(pdf_path):
        logger.error(f"PDF not found at {pdf_path}. Cannot generate training data.")
        return

    logger.info("Extracting chunks for training data generation...")
    chunker = SemanticChunker()
    chunks = chunker.chunk_pdf(pdf_path)
    
    logger.info("Generating Alpaca JSONL dataset...")
    dataset = []
    
    for chunk in chunks:
        # Skip small chunks
        if len(chunk['text']) < 200:
            continue
            
        dataset.append(generate_question_example(chunk))
        dataset.append(generate_evaluation_example(chunk))
        
    with open(out_path, 'w', encoding='utf-8') as f:
        for ex in dataset:
            f.write(json.dumps(ex) + "\n")
            
    logger.info(f"Generated {len(dataset)} examples and saved to {out_path}")

if __name__ == "__main__":
    main()
