from sqlalchemy import Column, Integer, String, JSON, DateTime, ForeignKey
from datetime import datetime
from .database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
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
        return f"<Student(username={self.username}, streak={self.study_streak})>"


class UserSession(Base):
    __tablename__ = "user_sessions"

    token = Column(String, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

