# Aether Adaptive Learning Platform

Aether is an intelligent, personalized learning orchestration platform. It leverages Conversational AI to extract user profiles, builds a "Learner Twin," calculates skill gaps, and dynamically generates skill graphs and course recommendations to guide users toward their learning goals.

## Architecture & Components

The Aether platform is built with a decoupled frontend (React + Vite) and a powerful backend (FastAPI + Python). It comprises six core conceptual engines:

1.  **Conversational AI & Profile Extraction (`Onboarding`)**
    *   Uses LLMs (Groq, with a local fallback) to power a conversational interface.
    *   Extracts structured profile data (goals, experience, current skills) from natural language.
2.  **Learner Twin Engine (`LearnerTwin`)**
    *   Maintains the core state of the user.
    *   Uses SQLAlchemy and SQLite to store and update proficiency levels, goals, and constraints.
3.  **Skill Gap & Priority Analysis (`SkillGapEngine`)**
    *   Calculates the delta between the learner's current skills and their target goal.
    *   Prioritizes learning paths based on skill importance and deficit size.
4.  **Skill Graph & Path Planning (`SkillGraphPlanner`)**
    *   Uses `NetworkX` to construct directed acyclic graphs (DAGs) representing prerequisite relationships.
    *   Plans the optimal sequence of skills needed to reach the target goal.
5.  **AI Recommendation Engine (`recommend_courses`)**
    *   Recommends relevant courses based on target skills using cosine similarity on skill/course embeddings.
    *   Simulates a course database with in-memory SQLite tables.
6.  **Frontend (`frontend`)**
    *   A responsive, interactive UI built with React and Vite.
    *   Features a modern dark theme with glass-morphism elements.

## Tech Stack

### Backend
*   **Framework:** FastAPI (Python 3.11+)
*   **Database:** SQLite via SQLAlchemy (ORM)
*   **Data Validation:** Pydantic
*   **Graph Processing:** NetworkX
*   **AI Integration:** Groq API (fallback to local heuristic engine)

### Frontend
*   **Framework:** React (Vite)
*   **Styling:** Vanilla CSS (CSS Modules / Global Styles)
*   **Routing:** React Router

## Setup & Installation

### Prerequisites
*   Node.js (v18+)
*   Python (3.11+)
*   Groq API Key (Optional, for LLM onboarding)

### Backend Setup

1.  **Navigate to the project root:**
    ```bash
    cd Team-Aether
    ```
2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```
3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    *(Note: Ensure FastAPI, Uvicorn, SQLAlchemy, Pydantic, and NetworkX are installed)*
4.  **Environment Variables:**
    *   Create an `.env` file in the `Onboarding` directory (or root) and set your Groq API key:
        ```env
        GROQ_API_KEY=your_api_key_here
        ```
5.  **Run the Server:**
    ```bash
    uvicorn server:app --reload --port 8000
    ```

### Frontend Setup

1.  **Navigate to the frontend directory:**
    ```bash
    cd frontend
    ```
2.  **Install dependencies:**
    ```bash
    npm install
    ```
3.  **Run the Development Server:**
    ```bash
    npm run dev
    ```

## Usage Flow

1.  **Onboarding:** Start at the landing page and engage with the chat interface. The system asks about your background and goals.
2.  **Processing:** Once onboarding is complete, the backend extracts your profile, builds your "Learner Twin," and computes the skill graph.
3.  **Learning Path:** You are presented with a visualized journey showing your current skills and the milestones needed to reach your goal.
4.  **Course Recommendations:** Clicking on a specific skill in your learning path fetches and displays top recommended courses to help you master that skill.
