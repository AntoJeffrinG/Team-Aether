import random
import hashlib
from typing import List

from sqlalchemy.orm import Session

from .db import Base, engine, get_db
from .models import Course
from .schemas import CourseResponse, RecommendResponse

# Ensure tables exist
Base.metadata.create_all(bind=engine)

EMBED_DIM = 768

def _random_embedding(dim: int = EMBED_DIM) -> List[float]:
    """Generate a deterministic random embedding for a course.
    Uses the global random generator (seeded per process)."""
    return [random.random() for _ in range(dim)]

def _skill_embedding(skill_name: str, rank: float, dim: int = EMBED_DIM) -> List[float]:
    """Create a deterministic embedding for a skill.
    The hash of the skill name seeds a RNG, then the resulting vector is scaled by ``rank``.
    ``rank`` (0‑1) biases similarity – higher rank makes the vector larger, pushing similarity
    scores upward for matching courses.
    """
    # Use SHA256 to get a stable integer seed from the skill name
    seed = int(hashlib.sha256(skill_name.encode("utf-8")).hexdigest(), 16) % (2**32)
    rng = random.Random(seed)
    vec = [rng.random() for _ in range(dim)]
    # Scale by rank (0‑1) – keep magnitude sensible by also adding a small constant
    return [v * rank + 0.001 for v in vec]

def _cosine_similarity(a: List[float], b: List[float]) -> float:
    """Return cosine similarity between two equal‑length vectors."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(y * y for y in b) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)

# ---------------------------------------------------------------------------
# Course population (run once on import)
# ---------------------------------------------------------------------------

def _populate_initial_courses(session: Session) -> None:
    """Create 100 simulated courses across several domains.
    This runs only when the table is empty.
    """
    existing = session.query(Course).count()
    if existing >= 100:
        return

    domains = [
        "Artificial Intelligence",
        "Data Science",
        "Full Stack Web Development",
        "Cloud Engineering",
        "MLOps",
        "DevOps",
        "Backend Engineering",
        "Frontend Engineering",
        "Software Engineering",
        "Data Engineering",
    ]

    adjectives = [
        "Practical",
        "Comprehensive",
        "Hands‑On",
        "Accelerated",
        "Fundamental",
        "Advanced",
    ]

    topics = [
        "Python",
        "Machine Learning",
        "Docker & Kubernetes",
        "React",
        "SQL & Data Modeling",
        "Deep Learning",
        "CI/CD Pipelines",
        "Cloud Deployment",
        "MLOps Monitoring",
        "Data Visualization",
    ]

    for i in range(1, 101):
        domain = random.choice(domains)
        title = f"{random.choice(adjectives)} {random.choice(topics)} Course"
        description = f"A {random.choice(adjectives).lower()} course covering {title.lower()} with real‑world projects."
        url = f"https://example.com/courses/{i}"
        embedding = _random_embedding()
        course = Course(
            title=title,
            description=description,
            domain=domain,
            url=url,
            embedding=embedding,
        )
        session.add(course)
    session.commit()

# Populate on module import (fastapi reload will trigger this once)
with Session(bind=engine) as s:
    _populate_initial_courses(s)

# ---------------------------------------------------------------------------
# Recommendation API
# ---------------------------------------------------------------------------

def recommend_courses(skill_name: str, skill_rank: float = 0.5, top_k: int = 5) -> List[CourseResponse]:
    """Return the top‑k courses most similar to the supplied skill.
    The similarity is based on cosine similarity between the skill embedding and each
    course's pre‑generated random embedding.
    """
    skill_vec = _skill_embedding(skill_name, max(0.0, min(1.0, skill_rank)))

    with Session(bind=engine) as session:
        # Ensure we have courses (the populate function already ran, but safety check)
        _populate_initial_courses(session)
        courses = session.query(Course).all()

        # Compute similarity for each course
        scored = []
        for c in courses:
            sim = _cosine_similarity(skill_vec, c.embedding)
            scored.append((sim, c))
        # Sort descending and take top_k
        top = sorted(scored, key=lambda x: x[0], reverse=True)[:top_k]
        # Convert to Pydantic response objects
        result = [CourseResponse.from_orm(c) for _, c in top]
        return result
