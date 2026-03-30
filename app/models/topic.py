from sqlalchemy import Column, Integer, String, Table, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

# Association table for many-to-many relationship between topics (prerequisites)
topic_prerequisites = Table(
    'topic_prerequisites', Base.metadata,
    Column('topic_id', Integer, ForeignKey('topics.id'), primary_key=True),
    Column('prerequisite_id', Integer, ForeignKey('topics.id'), primary_key=True)
)

class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    subject = Column(String, index=True)
    name = Column(String, index=True)
    description = Column(String, nullable=True)
    bloom_level = Column(Integer, default=1) # 1: Remember, 2: Understand, 3: Apply, etc.
    order_index = Column(Integer, default=0)

    # Self-referential many-to-many relationship
    prerequisites = relationship(
        "Topic",
        secondary=topic_prerequisites,
        primaryjoin=id == topic_prerequisites.c.topic_id,
        secondaryjoin=id == topic_prerequisites.c.prerequisite_id,
        backref="required_by"
    )

    def __repr__(self):
        return f"<Topic(name={self.name}, level={self.bloom_level})>"
