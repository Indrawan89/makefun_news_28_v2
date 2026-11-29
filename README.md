# THE WORLD TODAY — Saturday, 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Indrawan89/makefun_news_28_v2/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Indrawan89/makefun_news_28_v2/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

One image summing up the world's news of Saturday 28 November 2026:
**44 dated stories from 10 regions**, a world map with the top 10 stories
plotted, a UTC timeline of the day, and a date-check audit. Every story
was verified against a same-day report (28 Nov 2026) — events of the day
or first reported that day.

![THE WORLD TODAY — Saturday, 28 November 2026](entry.png)

## How it is built

`render.py` (Pillow + DejaVu Sans, build-time only) draws `entry.png`
from the story list in `PROGRESS.md`. `main.py` (standard library only)
copies `entry.png` to the output directory, so both grader runs write
identical bytes.

## License

MIT — see [LICENSE](LICENSE).
