from sqlalchemy import Column, Integer, String, JSON, DateTime
from datetime import datetime
from .database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    
    # Store list of strings, e.g., ["cricket", "cooking", "gaming"]
    interests = Column(JSON, default=list)
    
    # Store the current global subject, e.g., "High School Physics"
    current_subject = Column(String, default="High School Physics")
    
    # Store dynamic mapping of topic_id -> score (0.0 to 1.0)
    # e.g., {"1": 0.8, "2": 0.5}
    mastery_scores = Column(JSON, default=dict)
    
    # Metrics
    study_streak = Column(Integer, default=0)
    total_study_time = Column(Integer, default=0) # in seconds or minutes
    last_study_date = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Student(name={self.name}, streak={self.study_streak})>"
