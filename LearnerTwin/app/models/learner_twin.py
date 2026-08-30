from datetime import datetime
from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from LearnerTwin.app.database import Base


class LearnerTwinModel(Base):
    __tablename__ = "learner_twins"

    learner_id = Column(String, primary_key=True, index=True)
    goal = Column(JSON, nullable=True)
    experience = Column(JSON, nullable=True)
    preferences = Column(JSON, nullable=True)
    constraints = Column(JSON, nullable=True)
    profile_completeness = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    skills = relationship("LearnerSkillModel", back_populates="twin", cascade="all, delete-orphan")


class LearnerSkillModel(Base):
    __tablename__ = "learner_skills"

    id = Column(Integer, primary_key=True, autoincrement=True)
    learner_id = Column(String, ForeignKey("learner_twins.learner_id", ondelete="CASCADE"), nullable=False, index=True)
    skill_name = Column(String, nullable=False, index=True)
    mastery = Column(Float, nullable=False, default=0.0)
    confidence = Column(Float, nullable=False, default=0.75)
    source = Column(String, nullable=False, default="self_reported")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    twin = relationship("LearnerTwinModel", back_populates="skills")

    __table_args__ = (
        UniqueConstraint("learner_id", "skill_name", name="uq_learner_skill"),
    )
