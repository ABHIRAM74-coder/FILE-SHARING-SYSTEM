import random

WORDS = [
    "shadow", "crystal", "neon", "galaxy", "storm", "quantum",
    "onyx", "matrix", "ember", "raven", "nova", "zenith"
]

def generate_code():
    return f"{random.choice(WORDS)}-{random.choice(WORDS)}-{random.randint(10, 99)}"
