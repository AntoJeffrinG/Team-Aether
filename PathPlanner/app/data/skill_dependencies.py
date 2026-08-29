"""
Internal skill dependency & prerequisite knowledge base for learning path generation.
Easily extensible for custom domains and advanced DAG planning.
"""

from typing import Dict, List

# Skill -> Direct prerequisites needed before starting this skill
SKILL_PREREQUISITES: Dict[str, List[str]] = {
    "Machine Learning": ["Python", "Mathematics", "Statistics"],
    "Deep Learning": ["Python", "Machine Learning"],
    "LLM Fundamentals": ["Deep Learning", "Machine Learning"],
    "Embeddings": ["LLM Fundamentals"],
    "RAG": ["LLM Fundamentals", "Embeddings"],
    "MLOps": ["Python", "Machine Learning"],
    "Docker": ["Python"],
    "Cloud Deployment": ["Docker", "MLOps"],
    "System Design": ["REST APIs", "SQL"],
    "Data Structures & Algorithms": ["Python"],
    "Data Visualization": ["Python", "Statistics"],
}

# Educational reason templates explaining why each skill is needed
SKILL_REASONS: Dict[str, str] = {
    "Python": "Fundamental programming language required across all modern AI and software tracks.",
    "Mathematics": "Essential mathematical foundation for optimization and machine learning algorithms.",
    "Statistics": "Provides statistical modeling and probabilistic intuition for data analysis and ML.",
    "Machine Learning": "Core foundation required for advanced AI and intelligent system development.",
    "Deep Learning": "Builds on Machine Learning to enable neural network and modern AI architectures.",
    "LLM Fundamentals": "Required for modern Transformer architectures and LLM-based application development.",
    "Embeddings": "Foundation for semantic retrieval, vector search, and RAG architectures.",
    "RAG": "Enables retrieval-augmented generation and contextual enterprise AI systems.",
    "MLOps": "Required to test, deploy, monitor, and maintain production AI/ML pipelines.",
    "Docker": "Containerization standard required for reproducible environments and cloud workloads.",
    "Cloud Deployment": "Enables scalable deployment and hosting of models and backend APIs on cloud infrastructure.",
    "SQL": "Core relational query language for data extraction, analytics, and feature stores.",
    "REST APIs": "Standard communication interface for building client-accessible AI and backend services.",
    "System Design": "Architectural principles for scalable, fault-tolerant production applications.",
    "Data Structures & Algorithms": "Core problem-solving foundation for efficient code and algorithmic thinking.",
    "Data Visualization": "Key skill to explore, validate, and communicate data distributions and insights.",
}

# Goal to skill requirements catalog for inspection API
GOAL_SKILL_CATALOG: Dict[str, List[str]] = {
    "ai engineer": [
        "Python",
        "Mathematics",
        "Machine Learning",
        "Deep Learning",
        "LLM Fundamentals",
        "Embeddings",
        "RAG",
        "MLOps",
        "Cloud Deployment",
    ],
    "ml engineer": [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "MLOps",
        "Docker",
        "Cloud Deployment",
    ],
    "data scientist": [
        "Python",
        "Statistics",
        "SQL",
        "Machine Learning",
        "Data Visualization",
    ],
    "backend engineer": [
        "Python",
        "SQL",
        "REST APIs",
        "Docker",
        "System Design",
    ],
    "software developer": [
        "Python",
        "Data Structures & Algorithms",
        "Git",
        "SQL",
        "REST APIs",
    ],
}
