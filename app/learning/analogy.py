from typing import List
from app.backend.llm_client import groq_client
from app.config import GROQ_MODEL

async def explain_with_analogy(concept: str, interests: List[str]) -> str:
    """
    Given a concept and a list of student interests, requests the LLM to explain 
    the concept using an analogy based on those interests.
    """
    # Use the primary interest, or fallback if none
    primary_interest = interests[0] if interests else "daily life activities"
    
    system_prompt = (
        f"You are a master teacher who excels at using imaginative and relatable analogies. "
        f"Your task is to explain the following concept by comparing it to an aspect of: {primary_interest}.\n\n"
        "Guidelines:\n"
        "1. Keep it clear, concise, and educational.\n"
        "2. Ensure the analogy accurately reflects the structure or logic of the concept.\n"
        "3. Don't sound generic; be creative and conversational."
    )

    if not groq_client:
        return f"(Mock Analogy: {concept} is like a process in {primary_interest}...)"

    try:
        completion = await groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Please explain the concept: '{concept}'"}
            ],
            temperature=0.6
        )
        
        return completion.choices[0].message.content.strip()
        
    except Exception as e:
        print(f"Error generating analogy: {e}")
        return f"Sorry, I couldn't generate an analogy for '{concept}' right now."
