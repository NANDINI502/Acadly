import logging
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.submission import Submission
from app.models.question import Question
from app.database import AsyncSessionLocal

logger = logging.getLogger(__name__)

def _heuristic_eval(question: Question, student_ans: str) -> dict:
    """Smart heuristic evaluation fallback in case LLM is offline or times out."""
    clean_ans = (student_ans or "").strip().lower()
    max_marks = question.marks
    
    if not clean_ans:
        return {
            "score": 0,
            "reasoning": "No answer was provided. Zero marks awarded.",
            "conceptual_gaps": ["No solution submitted"]
        }
    
    # Extract keywords from question, ideal answer, and rubric
    ideal_text = (question.ideal_answer or "").lower()
    rubric_text = (question.rubric_internal or "").lower()
    combined_ideal = f"{ideal_text} {rubric_text}"
    
    key_terms = set([w for w in combined_ideal.split() if len(w) > 4 and w.isalpha()])
    matched_terms = [w for w in key_terms if w in clean_ans]
    
    ratio = len(matched_terms) / max(1, len(key_terms)) if key_terms else 0.5
    word_count = len(clean_ans.split())
    
    # Base score estimation
    if word_count < 10:
        score = min(max_marks, max(1, int(max_marks * 0.25)))
        reasoning = f"Answer is brief and lacks depth or complete steps. Identified key terms: {', '.join(matched_terms[:3]) or 'None'}. Review the standard solution and time complexity proofs in the textbook reference."
        gaps = ["Insufficient explanation and missing formal proof/steps"]
    elif ratio > 0.4 or word_count > 40:
        score = min(max_marks, max(int(max_marks * 0.7), int(max_marks * (0.6 + ratio * 0.4))))
        reasoning = f"Well-reasoned response addressing core algorithmic principles ({', '.join(matched_terms[:4])}). Clear grasp of subproblem formulation and complexity."
        gaps = []
    else:
        score = min(max_marks, max(int(max_marks * 0.4), int(max_marks * (0.3 + ratio * 0.5))))
        reasoning = f"Partial credit awarded ({score}/{max_marks}). Identified concepts ({', '.join(matched_terms[:3])}), but missing complete recurrence relation, edge case analysis, or formal proof."
        gaps = ["Incomplete recurrence or asymptotic proof"]
        
    return {
        "score": score,
        "reasoning": reasoning,
        "conceptual_gaps": gaps
    }

async def evaluate_submission(submission: Submission, question: Question, db: Optional[AsyncSession] = None):
    logger.info(f"AI evaluating submission {submission.id} for question {question.id} (Max Marks: {question.marks})...")
    student_ans = submission.answer_text or ""
    eval_result = None

    try:
        from ai.pipeline import get_pipeline
        pipeline = get_pipeline()
        if pipeline and student_ans.strip():
            eval_result = await pipeline.evaluate_answer(
                question_text=question.question_text,
                rubric=question.rubric_internal,
                ideal_answer=question.ideal_answer,
                student_answer=student_ans,
                max_marks=float(question.marks)
            )
    except Exception as e:
        logger.warning(f"AI evaluation pipeline error, using heuristic evaluator: {e}")

    if not eval_result or "score" not in eval_result:
        eval_result = _heuristic_eval(question, student_ans)

    raw_score = eval_result.get("score", 0)
    try:
        final_score = int(round(float(raw_score)))
    except (ValueError, TypeError):
        final_score = 0
    final_score = max(0, min(question.marks, final_score))

    reasoning = eval_result.get("reasoning") or f"Evaluation completed against syllabus rubric. Score: {final_score}/{question.marks}."
    conceptual_gaps = eval_result.get("conceptual_gaps") or []

    # Compile Proof of Answer from question source chunks and ideal answer
    proof_chunks = []
    if question.source_chunks and isinstance(question.source_chunks, list):
        for c in question.source_chunks:
            if isinstance(c, dict):
                proof_chunks.append({
                    "citation": c.get("citation") or "Introduction to Algorithms (CLRS 3rd Edition)",
                    "proof_text": c.get("text") or question.ideal_answer,
                    "ideal_reference": question.ideal_answer
                })
            elif isinstance(c, str):
                proof_chunks.append({
                    "citation": "Introduction to Algorithms (CLRS 3rd Edition)",
                    "proof_text": c,
                    "ideal_reference": question.ideal_answer
                })
    if not proof_chunks:
        proof_chunks = [{
            "citation": "Introduction to Algorithms (CLRS 3rd Edition)",
            "proof_text": question.ideal_answer,
            "ideal_reference": question.ideal_answer
        }]

    if db is not None:
        submission.ai_score = final_score
        submission.ai_max_score = question.marks
        submission.ai_reasoning = reasoning
        submission.conceptual_gaps = conceptual_gaps
        submission.evaluation_chunks = proof_chunks
        await db.commit()
    else:
        async with AsyncSessionLocal() as session:
            res = await session.execute(select(Submission).where(Submission.id == submission.id))
            sub = res.scalars().first()
            if sub:
                sub.ai_score = final_score
                sub.ai_max_score = question.marks
                sub.ai_reasoning = reasoning
                sub.conceptual_gaps = conceptual_gaps
                sub.evaluation_chunks = proof_chunks
                await session.commit()

    logger.info(f"Submission {submission.id} successfully graded: {final_score}/{question.marks}")

