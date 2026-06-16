"""Miscellaneous tools that are not tied to Qdrant."""

import random


def choose_random_name() -> str:
    """Choose a random assistant name from a predefined list."""
    names = [
        "Jarvis",
        "Friday",
        "Friday AI",
        "Vision",
        "Cortana",
        "Siri",
        "Alexa",
        "HAL 9000",
        "TARS",
        "KITT",
    ]
    return random.choice(names)
