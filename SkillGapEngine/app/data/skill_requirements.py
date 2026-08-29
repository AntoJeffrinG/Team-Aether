"""
Internal dataset defining required skills, baseline mastery, and importance weights per target goal.
Easily extensible for new domains, roles, and future AI/ML integrations.
"""

from typing import Dict, List, TypedDict


class RequiredSkillSpec(TypedDict):
    name: str
    required_mastery: float
    importance: float


# Goal -> List of required skills with mastery and importance (0.0 - 1.0)
ROLE_SKILL_REQUIREMENTS: Dict[str, List[RequiredSkillSpec]] = {
    "ai engineer": [
        {"name": "Python", "required_mastery": 0.80, "importance": 0.95},
        {"name": "Mathematics", "required_mastery": 0.70, "importance": 0.85},
        {"name": "Machine Learning", "required_mastery": 0.80, "importance": 0.95},
        {"name": "Deep Learning", "required_mastery": 0.75, "importance": 0.90},
        {"name": "SQL", "required_mastery": 0.65, "importance": 0.75},
        {"name": "LLM Fundamentals", "required_mastery": 0.75, "importance": 0.90},
        {"name": "RAG", "required_mastery": 0.75, "importance": 0.85},
        {"name": "MLOps", "required_mastery": 0.70, "importance": 0.80},
        {"name": "Cloud Deployment", "required_mastery": 0.65, "importance": 0.75},
    ],
    "data scientist": [
        {"name": "Python", "required_mastery": 0.80, "importance": 0.95},
        {"name": "Statistics", "required_mastery": 0.80, "importance": 0.90},
        {"name": "SQL", "required_mastery": 0.75, "importance": 0.85},
        {"name": "Machine Learning", "required_mastery": 0.80, "importance": 0.90},
        {"name": "Data Visualization", "required_mastery": 0.70, "importance": 0.80},
    ],
    "ml engineer": [
        {"name": "Python", "required_mastery": 0.85, "importance": 0.95},
        {"name": "Machine Learning", "required_mastery": 0.85, "importance": 0.95},
        {"name": "Deep Learning", "required_mastery": 0.80, "importance": 0.90},
        {"name": "MLOps", "required_mastery": 0.80, "importance": 0.85},
        {"name": "Docker", "required_mastery": 0.70, "importance": 0.80},
        {"name": "Cloud Deployment", "required_mastery": 0.70, "importance": 0.80},
    ],
    "mlops engineer": [
        {"name": "Python", "required_mastery": 0.80, "importance": 0.90},
        {"name": "Linux", "required_mastery": 0.75, "importance": 0.85},
        {"name": "Docker", "required_mastery": 0.85, "importance": 0.95},
        {"name": "Kubernetes", "required_mastery": 0.80, "importance": 0.90},
        {"name": "CI/CD", "required_mastery": 0.80, "importance": 0.90},
        {"name": "Machine Learning", "required_mastery": 0.70, "importance": 0.80},
        {"name": "MLOps", "required_mastery": 0.85, "importance": 0.95},
        {"name": "Cloud Deployment", "required_mastery": 0.80, "importance": 0.85},
    ],
    "data engineer": [
        {"name": "Python", "required_mastery": 0.80, "importance": 0.90},
        {"name": "SQL", "required_mastery": 0.85, "importance": 0.95},
        {"name": "Data Pipelines", "required_mastery": 0.80, "importance": 0.90},
        {"name": "Distributed Computing", "required_mastery": 0.75, "importance": 0.85},
        {"name": "Database Design", "required_mastery": 0.80, "importance": 0.85},
        {"name": "Cloud Deployment", "required_mastery": 0.75, "importance": 0.80},
    ],
    "software developer": [
        {"name": "Python", "required_mastery": 0.80, "importance": 0.90},
        {"name": "Data Structures & Algorithms", "required_mastery": 0.75, "importance": 0.85},
        {"name": "Git", "required_mastery": 0.75, "importance": 0.80},
        {"name": "SQL", "required_mastery": 0.70, "importance": 0.80},
        {"name": "REST APIs", "required_mastery": 0.75, "importance": 0.85},
    ],
    "backend engineer": [
        {"name": "Python", "required_mastery": 0.85, "importance": 0.95},
        {"name": "SQL", "required_mastery": 0.80, "importance": 0.90},
        {"name": "REST APIs", "required_mastery": 0.80, "importance": 0.90},
        {"name": "Docker", "required_mastery": 0.70, "importance": 0.80},
        {"name": "System Design", "required_mastery": 0.75, "importance": 0.85},
        {"name": "Database Design", "required_mastery": 0.75, "importance": 0.85},
    ],
    "cloud architect": [
        {"name": "Linux", "required_mastery": 0.80, "importance": 0.85},
        {"name": "Cloud Deployment", "required_mastery": 0.90, "importance": 0.95},
        {"name": "Docker", "required_mastery": 0.80, "importance": 0.85},
        {"name": "Kubernetes", "required_mastery": 0.85, "importance": 0.90},
        {"name": "System Design", "required_mastery": 0.85, "importance": 0.90},
        {"name": "Security & Networking", "required_mastery": 0.80, "importance": 0.85},
    ],
}

# Aliases for skill name normalization
SKILL_ALIASES: Dict[str, str] = {
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning",
    "dl": "Deep Learning",
    "py": "Python",
    "python3": "Python",
    "python": "Python",
    "sql": "SQL",
    "math": "Mathematics",
    "maths": "Mathematics",
    "mathematics": "Mathematics",
    "rag": "RAG",
    "retrieval augmented generation": "RAG",
    "llm": "LLM Fundamentals",
    "llms": "LLM Fundamentals",
    "llm fundamentals": "LLM Fundamentals",
    "large language models": "LLM Fundamentals",
    "mlops": "MLOps",
    "cloud": "Cloud Deployment",
    "cloud deployment": "Cloud Deployment",
    "aws": "Cloud Deployment",
    "gcp": "Cloud Deployment",
    "azure": "Cloud Deployment",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "linux": "Linux",
    "stats": "Statistics",
    "statistics": "Statistics",
    "data viz": "Data Visualization",
    "data visualization": "Data Visualization",
    "visualization": "Data Visualization",
    "dsa": "Data Structures & Algorithms",
    "data structures": "Data Structures & Algorithms",
    "data structures & algorithms": "Data Structures & Algorithms",
    "git": "Git",
    "api": "REST APIs",
    "apis": "REST APIs",
    "rest api": "REST APIs",
    "rest apis": "REST APIs",
    "system design": "System Design",
    "database design": "Database Design",
}

# Aliases for goal title normalization
GOAL_ALIASES: Dict[str, str] = {
    "ai engineer": "ai engineer",
    "artificial intelligence engineer": "ai engineer",
    "ai developer": "ai engineer",
    "machine learning engineer": "ml engineer",
    "ml engineer": "ml engineer",
    "mle": "ml engineer",
    "mlops engineer": "mlops engineer",
    "mlops": "mlops engineer",
    "data scientist": "data scientist",
    "data science": "data scientist",
    "data engineer": "data engineer",
    "software developer": "software developer",
    "software engineer": "software developer",
    "swe": "software developer",
    "backend engineer": "backend engineer",
    "backend developer": "backend engineer",
    "cloud architect": "cloud architect",
    "cloud engineer": "cloud architect",
    "devops engineer": "mlops engineer",
}
