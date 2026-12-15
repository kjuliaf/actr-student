"""Experiment 1: Baseline. The student practices all cards for 5 rounds (no dropping),
and is tested one day and one week later."""

from cards import CARDS
from study_session import (
    N_ROUNDS,
    FIVE_MINS,
    ONE_DAY,
    ONE_WEEK,
    StudentResult,
    StudySession,
    calc_round_recall,
    calc_sd_mean,
    calc_test_recall,
    print_table,
)

# Test delays
TESTS = {"5 minutes": FIVE_MINS, "one day": ONE_DAY, "one week": ONE_WEEK}


def run() -> list[StudentResult]:
    """Runs experiment 1."""
    return StudySession(CARDS, TESTS).run_students()


if __name__ == "__main__":
    """Runs and prints results."""
    results = run()

    rows = [
        [f"round {i + 1}", calc_sd_mean(calc_round_recall(results, i))]
        for i in range(N_ROUNDS)
    ]
    rows += [
        [f"final test after {test}", calc_sd_mean(calc_test_recall(results, test))]
        for test in TESTS
    ]
    print_table(["Round", "Recalled (mean ± SD)"], rows)
