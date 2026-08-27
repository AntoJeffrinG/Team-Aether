from app.schemas.diagnostic import (
    DiagnosticQuestion,
    QuestionType,
)


DIAGNOSTIC_QUESTIONS = [

    DiagnosticQuestion(
        question_id="python_001",
        skill_id="python",
        question=(
            "What is the difference between a Python "
            "list and a tuple?"
        ),
        question_type=QuestionType.CONCEPTUAL,
        difficulty=0.25,
        expected_information_gain=0.45,
        estimated_time_minutes=2,
        prerequisite_skills=[],
    ),

    DiagnosticQuestion(
        question_id="python_002",
        skill_id="python",
        question=(
            "Write a Python function that returns the "
            "frequency of each element in a list."
        ),
        question_type=QuestionType.CODING,
        difficulty=0.45,
        expected_information_gain=0.75,
        estimated_time_minutes=5,
        prerequisite_skills=["python"],
    ),

    DiagnosticQuestion(
        question_id="python_003",
        skill_id="python",
        question=(
            "A Python program processing a large dataset "
            "runs out of memory. Explain two ways you "
            "would reduce memory usage."
        ),
        question_type=QuestionType.SCENARIO,
        difficulty=0.75,
        expected_information_gain=0.90,
        estimated_time_minutes=6,
        prerequisite_skills=[
            "python",
            "data_processing",
        ],
    ),

    DiagnosticQuestion(
        question_id="sql_001",
        skill_id="sql",
        question=(
            "What is the difference between WHERE and "
            "HAVING in SQL?"
        ),
        question_type=QuestionType.CONCEPTUAL,
        difficulty=0.30,
        expected_information_gain=0.45,
        estimated_time_minutes=2,
        prerequisite_skills=[],
    ),

    DiagnosticQuestion(
        question_id="sql_002",
        skill_id="sql",
        question=(
            "Write a SQL query to find the second-highest "
            "salary from an employee table."
        ),
        question_type=QuestionType.CODING,
        difficulty=0.55,
        expected_information_gain=0.80,
        estimated_time_minutes=5,
        prerequisite_skills=["sql"],
    ),
]