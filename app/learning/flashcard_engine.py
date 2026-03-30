import json
from typing import List, Dict, Any
from datetime import datetime, timezone
from pydantic import BaseModel, Field
from fsrs import Scheduler as FSRS, Card, Rating
from app.backend.llm_client import groq_client
from app.config import GROQ_MODEL

class FlashcardGeneration(BaseModel):
    front: str = Field(description="The question or prompt for the flashcard")
    back: str = Field(description="The concise answer for the flashcard")

class FlashcardGenOutput(BaseModel):
    cards: List[FlashcardGeneration] = Field(description="List of extracted flashcards")

async def generate_flashcards_from_text(text: str, topic_name: str) -> List[FlashcardGeneration]:
    """
    Extracts high-yield flashcards from a learning session text.
    """
    system_prompt = (
        "You are an expert anki card creator. Based on the provided learning material below, "
        "extract the most important concepts and format them as flashcards.\n\n"
        f"Topic: {topic_name}\n"
        f"Text to summarize:\n{text}\n\n"
        "Guidelines:\n"
        "1. Follow the Minimum Information Principle: Keep answers concise and atomized.\n"
        "2. Do not create overlapping or redundant cards.\n"
        "3. Output MUST be valid JSON adhering exactly to the requested schema.\n"
    )

    if not groq_client:
        return []

    try:
        completion = await groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Generate the flashcards in JSON format."}
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )
        
        response_content = completion.choices[0].message.content
        data = json.loads(response_content)
        output = FlashcardGenOutput(**data)
        return output.cards
        
    except Exception as e:
        print(f"Error generating flashcards: {e}")
        return []

def initialize_fsrs_card() -> Card:
    """Returns a completely new FSRS card."""
    return Card()

def review_flashcard(card: Card, rating: str) -> Card:
    """
    Review a flashcard given a rating string: 'again', 'hard', 'good', 'easy'.
    Returns the updated Card object.
    """
    f = FSRS()
    rating_map = {
        "again": Rating.Again,
        "hard": Rating.Hard,
        "good": Rating.Good,
        "easy": Rating.Easy
    }
    
    fsrs_rating = rating_map.get(rating.lower(), Rating.Good)
    
    # schedule returns a dict of Card objects for each possible Rating
    scheduling_cards = f.review(card, fsrs_rating)
    
    # We select the specific rating we need
    updated_card = scheduling_cards[fsrs_rating].card
    return updated_card

def is_due(card: Card, now: datetime = None) -> bool:
    """Checks if a card is due for review."""
    if now is None:
        now = datetime.now(timezone.utc)
    return card.due <= now
