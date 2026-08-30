"""
Internal skill dependency & prerequisite knowledge base for learning path generation.
Easily extensible for custom domains and advanced DAG planning.
"""

from typing import Dict, List

# Skill -> Direct prerequisites needed before starting this skill
SKILL_PREREQUISITES: Dict[str, List[str]] = {
    "JavaScript": ["HTML & CSS"],
    "TypeScript": ["JavaScript"],
    "React": ["HTML & CSS", "JavaScript"],
    "Node.js": ["JavaScript"],
    "REST APIs": ["JavaScript"],
    "Application Deployment": ["Node.js", "REST APIs"],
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
    "Database Design": ["SQL"],
}

# Educational reason templates explaining why each skill is needed
SKILL_REASONS: Dict[str, str] = {
    "Python": "Fundamental programming language required across all modern AI and software tracks.",
    "HTML & CSS": "Core interface foundation for structuring accessible, responsive learning and product experiences.",
    "JavaScript": "Primary browser programming language for interactive products and modern web application behavior.",
    "TypeScript": "Adds type safety and maintainability for larger professional frontend and full-stack codebases.",
    "React": "Industry-standard component model for building scalable, stateful frontend interfaces.",
    "Node.js": "JavaScript runtime used to build API services, tooling, and full-stack application backends.",
    "Application Deployment": "Covers shipping full-stack apps with environment variables, build outputs, logs, and production hosting.",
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
    "Database Design": "Teaches schema modeling, relationships, indexes, and data consistency for production apps.",
}

# Curated resources (Documentation, Hands-on Project, Interactive Lab, Video) per skill
SKILL_RESOURCES: Dict[str, List[Dict[str, str]]] = {
    "Python": [
        {"title": "Official Python 3 Documentation", "type": "documentation", "url": "https://docs.python.org/3/", "duration": "4 hrs"},
        {"title": "Build a Command-Line Tool", "type": "project", "url": "https://github.com/topics/python-cli", "duration": "6 hrs"},
        {"title": "Python for Beginners Interactive Lab", "type": "lab", "url": "https://python.org", "duration": "3 hrs"},
    ],
    "HTML & CSS": [
        {"title": "MDN HTML and CSS Foundations", "type": "documentation", "url": "https://developer.mozilla.org/en-US/docs/Learn", "duration": "6 hrs"},
        {"title": "Responsive Course Landing Page", "type": "project", "url": "https://developer.mozilla.org/en-US/docs/Learn/CSS/CSS_layout/Responsive_Design", "duration": "5 hrs"},
        {"title": "Flexbox and Grid Practice Lab", "type": "lab", "url": "https://developer.mozilla.org/en-US/docs/Learn/CSS/CSS_layout", "duration": "3 hrs"},
    ],
    "JavaScript": [
        {"title": "MDN JavaScript Guide", "type": "documentation", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "duration": "8 hrs"},
        {"title": "Build an Interactive Study Planner", "type": "project", "url": "https://javascript.info/", "duration": "7 hrs"},
        {"title": "DOM Events and State Lab", "type": "lab", "url": "https://developer.mozilla.org/en-US/docs/Learn/JavaScript", "duration": "4 hrs"},
    ],
    "TypeScript": [
        {"title": "TypeScript Handbook", "type": "documentation", "url": "https://www.typescriptlang.org/docs/handbook/intro.html", "duration": "5 hrs"},
        {"title": "Type a REST Client and Form Workflow", "type": "project", "url": "https://www.typescriptlang.org/docs/", "duration": "5 hrs"},
    ],
    "React": [
        {"title": "React Official Learn Guide", "type": "documentation", "url": "https://react.dev/learn", "duration": "8 hrs"},
        {"title": "Build a Learning Dashboard in React", "type": "project", "url": "https://react.dev/learn/thinking-in-react", "duration": "10 hrs"},
        {"title": "React State and Effects Lab", "type": "lab", "url": "https://react.dev/learn/managing-state", "duration": "4 hrs"},
    ],
    "Node.js": [
        {"title": "Node.js Official Docs", "type": "documentation", "url": "https://nodejs.org/en/learn", "duration": "5 hrs"},
        {"title": "Build an Express API Service", "type": "project", "url": "https://expressjs.com/", "duration": "8 hrs"},
    ],
    "Application Deployment": [
        {"title": "Vercel Deployment Concepts", "type": "documentation", "url": "https://vercel.com/docs", "duration": "3 hrs"},
        {"title": "Deploy a Full-Stack App with Environment Variables", "type": "project", "url": "https://render.com/docs", "duration": "6 hrs"},
        {"title": "Production Logs and Rollback Lab", "type": "lab", "url": "https://docs.github.com/en/actions", "duration": "4 hrs"},
    ],
    "Mathematics": [
        {"title": "Khan Academy Linear Algebra & Calculus", "type": "documentation", "url": "https://www.khanacademy.org/math", "duration": "8 hrs"},
        {"title": "Implement Matrix Operations from Scratch", "type": "project", "url": "https://numpy.org/doc/stable/", "duration": "5 hrs"},
    ],
    "Statistics": [
        {"title": "Introductory Statistics for Data Science", "type": "documentation", "url": "https://openstax.org/details/books/introductory-statistics", "duration": "6 hrs"},
        {"title": "Hypothesis Testing & A/B Experiment Analysis", "type": "project", "url": "https://scipy.org", "duration": "4 hrs"},
    ],
    "Machine Learning": [
        {"title": "Scikit-Learn User Guide & API Reference", "type": "documentation", "url": "https://scikit-learn.org/stable/", "duration": "10 hrs"},
        {"title": "End-to-End Customer Churn Prediction Pipeline", "type": "project", "url": "https://github.com/scikit-learn/scikit-learn", "duration": "8 hrs"},
        {"title": "ML Model Evaluation & Tuning Masterclass", "type": "video", "url": "https://youtube.com", "duration": "3 hrs"},
    ],
    "Deep Learning": [
        {"title": "PyTorch Official Documentation & Tutorials", "type": "documentation", "url": "https://pytorch.org/tutorials/", "duration": "12 hrs"},
        {"title": "Build & Train a CNN Image Classifier", "type": "project", "url": "https://pytorch.org", "duration": "10 hrs"},
    ],
    "LLM Fundamentals": [
        {"title": "Hugging Face Transformers Documentation", "type": "documentation", "url": "https://huggingface.co/docs/transformers", "duration": "8 hrs"},
        {"title": "Fine-Tuning LLaMA 3 with QLoRA & PEFT", "type": "project", "url": "https://huggingface.co", "duration": "12 hrs"},
    ],
    "Embeddings": [
        {"title": "Sentence-Transformers Guide & Vector Search", "type": "documentation", "url": "https://www.sbert.net/", "duration": "5 hrs"},
        {"title": "Build a Vector Database Search Engine", "type": "project", "url": "https://pinecone.io", "duration": "6 hrs"},
    ],
    "RAG": [
        {"title": "LangChain & LlamaIndex Architecture Specs", "type": "documentation", "url": "https://docs.langchain.com/", "duration": "10 hrs"},
        {"title": "Enterprise Knowledge-Base RAG Assistant", "type": "project", "url": "https://github.com/langchain-ai/langchain", "duration": "14 hrs"},
    ],
    "MLOps": [
        {"title": "MLflow & DVC Experiment Tracking Docs", "type": "documentation", "url": "https://mlflow.org/docs/latest/index.html", "duration": "8 hrs"},
        {"title": "Automated Model Deployment Pipeline", "type": "project", "url": "https://github.com", "duration": "10 hrs"},
    ],
    "Docker": [
        {"title": "Docker Official Docs & Container CLI", "type": "documentation", "url": "https://docs.docker.com/", "duration": "5 hrs"},
        {"title": "Containerize a Multi-Container Python Service", "type": "project", "url": "https://docs.docker.com/compose/", "duration": "6 hrs"},
    ],
    "Cloud Deployment": [
        {"title": "Google Cloud & AWS Container Hosting Guide", "type": "documentation", "url": "https://cloud.google.com/run/docs", "duration": "6 hrs"},
        {"title": "Deploy FastAPI Microservice to Cloud Run", "type": "project", "url": "https://cloud.google.com", "duration": "8 hrs"},
    ],
    "SQL": [
        {"title": "PostgreSQL & SQLite Syntax Reference", "type": "documentation", "url": "https://www.postgresql.org/docs/", "duration": "4 hrs"},
        {"title": "Complex Analytical SQL Queries Lab", "type": "lab", "url": "https://sqlzoo.net/", "duration": "5 hrs"},
    ],
    "REST APIs": [
        {"title": "REST API Design Guide", "type": "documentation", "url": "https://restfulapi.net/", "duration": "4 hrs"},
        {"title": "Build a Versioned API with Validation", "type": "project", "url": "https://fastapi.tiangolo.com/tutorial/", "duration": "7 hrs"},
    ],
    "Database Design": [
        {"title": "Database Design Basics", "type": "documentation", "url": "https://www.postgresql.org/docs/current/ddl.html", "duration": "5 hrs"},
        {"title": "Model a Course Platform Schema", "type": "project", "url": "https://www.sqlite.org/docs.html", "duration": "6 hrs"},
    ],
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
    "full stack developer": [
        "HTML & CSS",
        "JavaScript",
        "TypeScript",
        "React",
        "Node.js",
        "REST APIs",
        "SQL",
        "Database Design",
        "Application Deployment",
    ],
}
