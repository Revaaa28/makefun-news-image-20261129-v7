[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Revaaa28/makefun-news-image-20261129-v7/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Revaaa28/makefun-news-image-20261129-v7/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# The Sunday Ledger — v6

One image summing up the world news of **Sunday 29 November 2026**, built
for the make.fun bounty
[news-image-20261129](https://make.fun/bounty/news-image-20261129):
37 dated stories · 10 regions · 11 fields — Spain's right wins and Sánchez
concedes, Kyiv's real overnight bulletin (140 launched, 101 downed, 27 hit),
Antonelli takes the Qatar GP, Italy's fourth straight Davis Cup, the OPEC+
rollover, and a DATE CHECK strip naming the stories that were *not* Sunday.

Bounty page: https://make.fun/bounty/news-image-20261129

## Run

```sh
python3 main.py   # writes /output/entry.png (1024×1024)
```

Pure Python + Pillow, DejaVu fonts, rendered at 2× supersample and
downscaled with LANCZOS. Deterministic — two runs are byte-identical.

## Files

- `main.py` — entrypoint; writes `/output/entry.png`
- `draw.py` — all layout, content and rendering
- `news-notes.md` — per-story sources and dating discipline
- `entry.png` — the rendered poster

## License

MIT — see `LICENSE`.
