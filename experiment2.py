"""Experiment 2: Dropping cards after 1 or 2 correct recalls, compared to no dropping (5 rounds)."""

from cards import CARDS
from study_session import (
    FIVE_MINS,
    ONE_DAY,
    SECONDS_PER_CARD,
    StudentResult,
    StudySession,
    calc_sd_mean,
    calc_test_recall,
    print_table,
)

# Number of correct recalls before a card is dropped
CONDITIONS = {
    "drop after 1 correct recall": 1,
    "drop after 2 correct recalls": 2,
    "no dropping (5 rounds)": None,
}
# Test delays
TESTS = {"5 minutes": FIVE_MINS, "one day": ONE_DAY}


def run() -> dict[str, list[StudentResult]]:
    """Runs experiment 2."""
    return {
        condition: StudySession(CARDS, TESTS, drop_after).run_students()
        for condition, drop_after in CONDITIONS.items()
    }


def study_minutes(students: list[StudentResult]) -> list[float]:
    """Time each student spent studying in minutes."""
    return [sum(s.n_self_tests.values()) * SECONDS_PER_CARD / 60 for s in students]


if __name__ == "__main__":
    """Runs and prints results."""
    results = run()

    header = [
        "Stopping condition",
        *(f"Final test after {test}" for test in TESTS),
        "Study time (min)",
    ]
    rows = [
        [
            condition,
            *(calc_sd_mean(calc_test_recall(students, test)) for test in TESTS),
            calc_sd_mean(study_minutes(students), 1),
        ]
        for condition, students in results.items()
    ]
    print_table(header, rows)
