"""main.py — entrypoint: renders the poster to /output/entry.png."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import draw


def main():
    os.makedirs("/output", exist_ok=True)
    draw.build("/output/entry.png")
    print("wrote /output/entry.png")


if __name__ == "__main__":
    main()
