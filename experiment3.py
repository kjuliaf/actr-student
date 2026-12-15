"""Experiment 3: Fan effect. Half of the cards have two meanings."""

import numpy as np

from cards import MIXED_CARDS, ONE_MEANING_CARDS, TWO_MEANING_CARDS
from study_session import (
    N_ROUNDS,
    ONE_DAY,
    StudentResult,
    StudySession,
    calc_round_recall,
    calc_sd_mean,
    calc_test_recall,
    print_table,
)

# Number of correct recalls before a card is dropped
STOPPING_RULES = {
    "1 correct recall": 1,
    "2 correct recall": 2,
    "no dropping (5 rounds)": None,
}
# Test delays
TESTS = {"one day": ONE_DAY}

# Words have either one or two meanings
WORD_TYPES = {"one meaning": ONE_MEANING_CARDS, "two meanings": TWO_MEANING_CARDS}


def run() -> dict[str, list[StudentResult]]:
    """Runs experiment 3."""
    return {
        rule: StudySession(MIXED_CARDS, TESTS, drop_after).run_students()
        for rule, drop_after in STOPPING_RULES.items()
    }


def self_tests_per_card(students: list[StudentResult], cards) -> list[float]:
    """Mean number of self-tests per card, for each student."""
    return [float(np.mean([s.n_self_tests[card] for card in cards])) for s in students]


if __name__ == "__main__":
    """Runs and prints results."""
    results = run()

    # Recall showing learning curve in each practice round without dropping
    print("Learning curve for practice round (no dropping)")
    no_dropping = results["no dropping (5 rounds)"]
    header = ["Word type", *(f"Round {i + 1}" for i in range(N_ROUNDS))]
    rows = [
        [
            word_type,
            *(
                calc_sd_mean(calc_round_recall(no_dropping, i, cards))
                for i in range(N_ROUNDS)
            ),
        ]
        for word_type, cards in WORD_TYPES.items()
    ]
    print_table(header, rows)

    # Final test and number of self-tests for each stopping condition and word type
    header = [
        "Stopping condition",
        "Word type",
        "Final test after one day",
        "Self-tests per card",
    ]
    rows = [
        [
            rule,
            word_type,
            calc_sd_mean(calc_test_recall(students, "one day", cards)),
            calc_sd_mean(self_tests_per_card(students, cards), 1),
        ]
        for rule, students in results.items()
        for word_type, cards in WORD_TYPES.items()
    ]
    print_table(header, rows)
