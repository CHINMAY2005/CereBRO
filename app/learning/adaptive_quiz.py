import json
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.backend.llm_client import groq_client
from app.config import GROQ_MODEL

class AdaptiveQuestion(BaseModel):
    id: str = Field(description="Unique string ID for the question")
    text: str = Field(description="The question text")
    options: List[str] = Field(description="List of multiple choice options")
    correct_option: str = Field(description="The exact text of the correct option")
    difficulty: float = Field(description="Difficulty from 0.0 to 1.0 (estimated by IRT or heuristic)")
    explanation: str = Field(description="Explanation of the correct answer")

class AdaptiveQuizContext(BaseModel):
    topic_name: str
    current_mastery: float
    recent_performance: List[bool] = []

async def generate_adaptive_question(context: AdaptiveQuizContext) -> Optional[AdaptiveQuestion]:
    """
    Generates a single adaptive question based on the student's current mastery level.
    If mastery is high, generate a harder question (higher Bloom's level, more distractors).
    """
    system_prompt = (
        "You are an adaptive learning quiz engine. Based on the student's mastery level, "
        "generate an appropriate multiple-choice question for the specified topic.\n\n"
        f"Topic: {context.topic_name}\n"
        f"Student Mastery (0.0=Beginner, 1.0=Expert): {context.current_mastery:.2f}\n\n"
        "Guidelines:\n"
        "1. If mastery < 0.3, generate a foundational question (Recall/Understand).\n"
        "2. If mastery >= 0.3 and < 0.7, generate an application/analysis question.\n"
        "3. If mastery >= 0.7, generate a challenging synthesis/evaluation question.\n"
        "4. Estimate the difficulty of the question (0.0 to 1.0).\n"
        "5. Output MUST be valid JSON adhering exactly to the requested schema.\n"
    )

    if not groq_client:
        return None

    try:
        completion = await groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Please generate the next adaptive question in JSON format."}
            ],
            response_format={"type": "json_object"},
            temperature=0.4
        )
        
        response_content = completion.choices[0].message.content
        data = json.loads(response_content)
        return AdaptiveQuestion(**data)
        
    except Exception as e:
        print(f"Error generating adaptive question: {e}")
        return None

def update_mastery(current_mastery: float, question_difficulty: float, is_correct: bool) -> float:
    """
    Updates student mastery using a simplified Item Response Theory (IRT) approach.
    """
    # Simple Elo-like rating approach
    # K-factor determines how much the score changes per question
    K = 0.1 
    
    # Probability of correct response based on difference between mastery and difficulty
    expected_score = 1.0 / (1.0 + 10 ** ((question_difficulty - current_mastery) * 2))
    
    actual_score = 1.0 if is_correct else 0.0
    
    # Update mastery
    new_mastery = current_mastery + K * (actual_score - expected_score)
    
    # Clamp between 0.0 and 1.0
    return max(0.0, min(1.0, new_mastery))
