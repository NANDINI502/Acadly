from sqlalchemy.ext.asyncio import AsyncSession
from app.models.submission import Submission
from app.models.dispute import DisputeMessage, SenderType
import asyncio

async def handle_dispute(submission: Submission, student_message: str, db: AsyncSession):
    # This is a placeholder for the AI pipeline integration
    print(f"Handling dispute for submission {submission.id}...")
    await asyncio.sleep(2) # Simulate AI processing
    
    ai_response = f"I reviewed your point: '{student_message}'. I am sticking to my original score."
    score_change = 0
    
    # Optionally update submission revised score
    # submission.revised_score = submission.ai_score + score_change
    # submission.revised_reasoning = ai_response
    
    ai_msg = DisputeMessage(
        submission_id=submission.id,
        sender=SenderType.ai,
        message_text=ai_response,
        score_change=score_change
    )
    db.add(ai_msg)
    await db.commit()
    print(f"Dispute handled for submission {submission.id}.")
