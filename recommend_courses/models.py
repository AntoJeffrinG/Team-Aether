import os
import json
import random
import hashlib
from typing import List

from sqlalchemy import Column, Integer, String, Float, JSON
from .db import Base

class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    domain = Column(String, nullable=False)
    url = Column(String, nullable=False)
    embedding = Column(JSON, nullable=False)  # list of floats

    def __repr__(self) -> str:
        return f"<Course id={self.id} title={self.title}>"
