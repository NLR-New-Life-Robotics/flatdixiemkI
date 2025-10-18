"""Maze generator + 5s room timer stub.
Replace with touch input + renderer later."""

import time
import random


def gen_room(seed: int):
    random.seed(seed)
    return [[1 if random.random() < 0.2 else 0 for _ in range(8)] for _ in range(8)]


def run():
    print("Thumb Labyrinth prototype stub running...")
    room = gen_room(seed=42)
    for row in room:
        print("".join("#" if c else "." for c in row))
    print("Room ends in 5s...")
    time.sleep(1)


if __name__ == "__main__":
    run()
