"""
Skill dependency definitions for personalized learning paths.

Each key represents a skill, and its value contains the
skills that should generally be learned before it.
"""


SKILL_DEPENDENCIES: dict[str, list[str]] = {

    "python": [],

    "data_processing": [
        "python",
    ],

    "sql": [],

    "machine_learning": [
        "python",
        "data_processing",
    ],

    "deep_learning": [
        "python",
        "machine_learning",
    ],

    "algorithms": [
        "python",
        "data_structures",
    ],

    "data_structures": [
        "python",
    ],
}