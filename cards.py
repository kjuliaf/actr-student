import random

Card = tuple[str, str, str]

# 20 Swahili-English flashcards by Nelson and Dunlosky (1994)
# No hint since every card has only one meaning, i.e. no fan effect
CARDS = [
    ("mbwa", "-", "dog"),
    ("lulu", "-", "pearl"),
    ("wingu", "-", "cloud"),
    ("iktisadi", "-", "economy"),
    ("goti", "-", "knee"),
    ("yai", "-", "egg"),
    ("pombe", "-", "beer"),
    ("godoro", "-", "mattress"),
    ("fagio", "-", "broom"),
    ("tabibu", "-", "doctor"),
    ("buu", "-", "maggot"),
    ("ndoo", "-", "bucket"),
    ("nyanya", "-", "tomato"),
    ("sumu", "-", "poison"),
    ("roho", "-", "soul"),
    ("chakula", "-", "food"),
    ("farasi", "-", "horse"),
    ("leso", "-", "scarf"),
    ("hariri", "-", "silk"),
    ("malkia", "-", "queen"),
]

# 10 one meaning cards mixed with 10 two meaning cards, shuffled so order is random
# For the Swahili words with two meanings the hint tells which one is asked for
ONE_MEANING_CARDS = CARDS[:10]
TWO_MEANING_CARDS = [
    ("ndege", "animal", "bird"),
    ("ndege", "vehicle", "airplane"),
    ("mbuzi", "kitchen", "coconut grater"),
    ("mbuzi", "animal", "goat"),
    ("mto", "nature", "river"),
    ("mto", "bed", "pillow"),
    ("kaa", "beach", "crab"),
    ("kaa", "element", "charcoal"),
    ("taa", "interior", "lamp"),
    ("taa", "animal", "fish"),
]
MIXED_CARDS = ONE_MEANING_CARDS + TWO_MEANING_CARDS
random.seed(2)
random.shuffle(MIXED_CARDS)
