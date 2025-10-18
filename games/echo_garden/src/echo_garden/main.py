"""Stub for sound-reactive growth simulation.
Replace with AR frontend; keep CLI sim for fast iter."""

import time
import random


def run():
    height = 0.0
    print("Echo Garden prototype stub running...")
    for t in range(5):
        noise = random.random()
        height += noise * 0.5
        print(f"Sprout height: {height:.2f}")
        time.sleep(0.2)


if __name__ == "__main__":
    run()
