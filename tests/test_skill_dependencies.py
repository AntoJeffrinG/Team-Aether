from app.domain.skill_dependencies import (
    SKILL_DEPENDENCIES,
)


def test_python_has_no_prerequisites():

    assert (
        SKILL_DEPENDENCIES["python"]
        == []
    )


def test_data_processing_requires_python():

    assert (
        "python"
        in SKILL_DEPENDENCIES["data_processing"]
    )


def test_machine_learning_requires_python_and_data_processing():

    assert (
        SKILL_DEPENDENCIES["machine_learning"]
        == [
            "python",
            "data_processing",
        ]
    )


def test_deep_learning_requires_machine_learning():

    assert (
        "machine_learning"
        in SKILL_DEPENDENCIES["deep_learning"]
    )


def test_algorithms_requires_foundational_skills():

    assert (
        SKILL_DEPENDENCIES["algorithms"]
        == [
            "python",
            "data_structures",
        ]
    )


def test_data_structures_requires_python():

    assert (
        SKILL_DEPENDENCIES["data_structures"]
        == [
            "python",
        ]
    )