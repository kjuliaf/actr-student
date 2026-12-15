import warnings
from functools import cache

import numpy as np

warnings.filterwarnings("ignore")
import pyactr as actr

from cards import Card

# Word in Swahili, multiple meanings create the fan effect
actr.chunktype("word", "form")
# Card consists of the Swahili word, hint for muliple meaning words, and English answer
actr.chunktype("card", "word, hint, answer")
# Goal is the recall state with the card being tested
actr.chunktype("goal", "state, word, hint, answer")


@cache
def word_chunk(word: str):
    """Chunk containing Swahili word, cards with multiple meanings share a chunk."""
    return actr.makechunk(nameofchunk=word, typename="word", form=word)


def card_chunk(card: Card):
    """Chunk containing Swahili word, hint for multiple meaning words, and English answer."""
    word, hint, answer = card
    return actr.makechunk(
        typename="card", word=word_chunk(word), hint=hint, answer=answer
    )


class StudentModel:
    DECAY = 0.5
    RETRIEVAL_THRESHOLD = -2.5
    NOISE = 0.35
    STRENGTH_OF_ASSOCIATION = np.log(2)
    RESTUDY_DELAY = 4

    def __init__(self):
        """Initiates student and rules."""
        self.student = actr.ACTRModel(
            subsymbolic=True,
            decay=self.DECAY,
            retrieval_threshold=self.RETRIEVAL_THRESHOLD,
            instantaneous_noise=self.NOISE,
            strength_of_association=self.STRENGTH_OF_ASSOCIATION,
            buffer_spreading_activation={"g": 1},
        )

        # Rule for seeing the word and hint, and trying to recall the answer
        self.student.productionstring(
            name="try_recall",
            string="""
            =g>
            isa goal
            state start
            word =w
            hint =h
            ==>
            =g>
            isa goal
            state retrieving
            +retrieval>
            isa card
            word =w
            hint =h
        """,
        )

        # Rule for when recall succeeded
        self.student.productionstring(
            name="recalled",
            string="""
            =g>
            isa goal
            state retrieving
            =retrieval>
            isa card
            answer =a
            ==>
            =g>
            isa goal
            state recalled
            answer =a
            ~retrieval>
        """,
        )

        # Rule for when recall failed
        self.student.productionstring(
            name="failed",
            string="""
            =g>
            isa goal
            state retrieving
            ?retrieval>
            state error
            ==>
            =g>
            isa goal
            state failed
        """,
        )

    def study(self, card: Card, time: float) -> None:
        """Studies a card by adding a presentation of it to declarative memory."""
        self.student.decmem.add(card_chunk(card), time=time)  # type: ignore

    def self_test(self, card: Card, time: float) -> bool:
        """Self-tests one card. Returns whether it was recalled or not."""
        word, hint, answer = card
        # Set the goal
        self.student.goals["g"].add(
            actr.makechunk(
                typename="goal", state="start", word=word_chunk(word), hint=hint
            )
        )
        # Do one recall attempt
        self.student.simulation(trace=False, gui=False, initial_time=time).run(  # type: ignore
            max_time=time + 30  # type: ignore
        )
        # Restudy card if recall failed, return result
        result = list(self.student.goals["g"])[0]
        recalled = str(result.state) == "recalled" and str(result.answer) == answer
        if not recalled:
            self.study(card, time + self.RESTUDY_DELAY)
        return recalled

    def save_memory(self) -> dict:
        """Save declarative memory."""
        return {
            chunk: np.array(times, copy=True)
            for chunk, times in self.student.decmem.items()
        }

    def restore_memory(self, saved: dict) -> None:
        """Restore declarative memory from saved."""
        for chunk in list(self.student.decmem):
            if chunk not in saved:
                del self.student.decmem[chunk]
        for chunk, times in saved.items():
            self.student.decmem[chunk] = np.array(times, copy=True)
