from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from .database import Base

class Flashcard(Base):
    __tablename__ = "flashcards"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey('students.id'))
    topic_id = Column(Integer, ForeignKey('topics.id'))
    source_file = Column(String, nullable=True, index=True)
    
    # Content
    front = Column(Text, nullable=False)
    back = Column(Text, nullable=False)
    
    # FSRS fields maps to py-fsrs parameters
    state = Column(Integer, default=0) # 0: New, 1: Learning, 2: Review, 3: Relearning
    difficulty = Column(Float, default=0.0)
    stability = Column(Float, default=0.0)
    
    # Deprecated/computed in standard FSRS, but can keep for custom metrics
    retrievability = Column(Float, nullable=True) 
    
    # Scheduling
    reps = Column(Integer, default=0)
    lapses = Column(Integer, default=0) 
    last_review = Column(DateTime, nullable=True)
    due_date = Column(DateTime, nullable=True, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<Flashcard(id={self.id}, reps={self.reps}, state={self.state})>"
