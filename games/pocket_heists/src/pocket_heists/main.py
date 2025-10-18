"""Minimal loop stub. Replace with pygame prototype.
Rooms are ~10s; consider input sampling at 60Hz and ghost replay serialization."""

import time


def run():
    print("Pocket Heists prototype stub running...")
    # TODO: swap to pygame; keep this as a CLI fallback.
    for t in range(3):
        print(f"Tick {t+1}")
        time.sleep(0.2)


if __name__ == "__main__":
    run()
