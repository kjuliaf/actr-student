from dataclasses import dataclass
from statistics import mean, stdev

import numpy as np
from tabulate import tabulate

from cards import Card
from student_model import StudentModel

N_STUDENTS = 60
N_ROUNDS = 5
SECONDS_PER_CARD = 6
BREAK_BETWEEN_ROUNDS = 60

# Time between sessions is scaled by 0.025 into psychological time. A test five minutes
# later is within the same session, whereas a day or week later is another session
TIME_SCALE = 0.025
FIVE_MINS = 5 * 60
ONE_DAY = 24 * 60 * 60 * TIME_SCALE
ONE_WEEK = 7 * ONE_DAY


@dataclass
class StudentResult:
    """Results consists of whether a card was recalled or not for all rounds, number of self-tests per
    card and result of the final tests."""

    rounds: list[dict[Card, bool]]
    n_self_tests: dict[Card, int]
    tests: dict[str, dict[Card, bool]]


class StudySession:
    """Student studies cards and a final test is done after a specified delay. Drops the
    card after n correct recalls according to drop condition, otherwise never drops."""

    def __init__(
        self,
        cards: list[Card],
        test_delays: dict[str, float],
        drop_condition: int | None = None,
    ):
        """Initiates a study session."""
        self.cards = cards
        self.test_delays = test_delays
        self.drop_condition = drop_condition

    def run(self, seed: int) -> StudentResult:
        """Simulates one student. Seed is set for reproducibility."""
        np.random.seed(seed)
        self.student = StudentModel()
        self.time = 0
        self.read_cards()
        rounds, self_tests = self.practice()
        return StudentResult(rounds, self_tests, self.final_tests(seed))

    def run_students(self, n: int = N_STUDENTS) -> list[StudentResult]:
        """Simulates n students, seeds set to 0 to n-1."""
        return [self.run(seed) for seed in range(n)]

    def read_cards(self) -> None:
        """Initial study of all cards."""
        for card in self.cards:
            self.student.study(card, self.time)
            self.time += SECONDS_PER_CARD

    def practice(self) -> tuple[list[dict[Card, bool]], dict[Card, int]]:
        """Self-test every card in the deck."""
        deck = list(self.cards)
        correct_recalls = {card: 0 for card in self.cards}
        n_self_tests = {card: 0 for card in self.cards}
        rounds = []
        for _ in range(N_ROUNDS):
            if not deck:
                # No cards left to study
                break
            self.time += BREAK_BETWEEN_ROUNDS
            this_round = {}
            for card in list(deck):
                this_round[card] = self.student.self_test(card, self.time)
                correct_recalls[card] += this_round[card]
                n_self_tests[card] += 1
                self.time += SECONDS_PER_CARD
                # Remove card if drop condition is met
                if (
                    self.drop_condition is not None
                    and correct_recalls[card] >= self.drop_condition
                ):
                    deck.remove(card)
            rounds.append(this_round)
        return rounds, n_self_tests

    def final_tests(self, seed: int) -> dict[str, dict[Card, bool]]:
        """Test every card after the specified delays. Memory is saved before and restored after each
        test, so the tests don't affect each other. Seed is set for reproducibility."""
        saved = self.student.save_memory()
        results = {}
        for name, delay in self.test_delays.items():
            self.student.restore_memory(saved)
            np.random.seed([seed, int(delay)])
            test_time = self.time + delay
            results[name] = {}
            for card in self.cards:
                results[name][card] = self.student.self_test(card, test_time)
                test_time += SECONDS_PER_CARD
        return results


# ------ For calculating and printing results ------


def calc_proportion(
    recalled: dict[Card, bool], cards: list[Card] | None = None
) -> float:
    """Calculates proportion of cards recalled, only of specified cards if given."""
    return float(
        mean(ok for card, ok in recalled.items() if cards is None or card in cards)
    )


def calc_round_recall(
    students: list[StudentResult], i: int, cards: list[Card] | None = None
) -> list[float]:
    """Calculates proportion recalled by each student in practice round i."""
    return [calc_proportion(s.rounds[i], cards) for s in students]


def calc_test_recall(
    students: list[StudentResult], test: str, cards: list[Card] | None = None
) -> list[float]:
    """Calculates proportion recalled by each student in the final test."""
    return [calc_proportion(s.tests[test], cards) for s in students]


def calc_sd_mean(values: list[float], decimals: int = 2) -> str:
    """Calculates mean and standard deviation for results."""
    return f"{mean(values):.{decimals}f} ± {stdev(values):.{decimals}f}"


def print_table(header: list[str], rows: list[list[str]]) -> None:
    """Prints a table."""
    print(
        tabulate(
            rows, headers=header, colalign=["left"] + ["right"] * (len(header) - 1)
        )
        + "\n"
    )
