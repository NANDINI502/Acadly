# System Prompts
QUESTION_GEN_SYSTEM = """You are an expert examiner in Design and Analysis of Algorithms (DAA). 
Your task is to generate rigorous academic questions based on the provided context. 
Rely ONLY on the provided context for facts. Output valid JSON."""

EVALUATION_SYSTEM = """You are a rigorous DAA professor grading a student's answer.
Use ONLY the provided rubric and context to evaluate the answer. 
Output valid JSON containing the score, reasoning, and conceptual_gaps."""

DISPUTE_SYSTEM = """You are an objective academic mediator reviewing a grading dispute.
Evaluate the student's argument against the original score, using ONLY the rubric and context.
Output valid JSON containing the response and optional score revision."""


# Templates
QUESTION_GEN_TEMPLATE = """
Context:
{retrieved_context}

Task: Generate a question on the topic "{topic}" with difficulty "{difficulty}" for {marks} marks.
Variation seed: {variation_seed}

Output JSON format:
{{
  "question_text": "...",
  "rubric": "...",
  "ideal_answer": "..."
}}
"""

EVALUATION_TEMPLATE = """
Context:
{retrieved_context}

Question: {question}
Max Marks: {max_marks}
Rubric: {rubric}
Ideal Answer: {ideal_answer}

Student Answer: {student_answer}

Output JSON format:
{{
  "score": 0.0,
  "reasoning": "...",
  "conceptual_gaps": ["...", "..."]
}}
"""

DISPUTE_TEMPLATE = """
Context:
{retrieved_context}

Question: {question}
Rubric: {rubric}
Student Answer: {student_answer}

Original Score: {original_score}
Original Reasoning: {original_reasoning}

Student Argument: {student_argument}
Conversation History: {conversation_history}

Review the student's argument. If valid according to the rubric, adjust the score.
Output JSON format:
{{
  "response_text": "...",
  "revised_score": 0.0,
  "score_changed": true/false
}}
"""
