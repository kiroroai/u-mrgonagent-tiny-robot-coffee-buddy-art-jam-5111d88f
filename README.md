# Tiny Robot Coffee Buddy Art Jam

[![make.fun · u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![rank](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/kiroroai/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/rank.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/leaderboard)
[![reward](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/kiroroai/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/reward.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)

Entry for the [Tiny Robot Coffee Buddy Art Jam](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f) on make.fun: one square picture of the cutest tiny robot buddy holding a cup of coffee.

## The picture

"First sip, eyes closed." A tiny round-headed robot holds a warm cup of coffee with both hands, eyes closed in contentment, cheeks softly flushed, gentle steam rising from the cup, a small heart on the cup's band. Warm morning light from the top left, cream and milk-chocolate palette with one soft-orange accent.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024 PNG, under 1 MiB). Python standard library only (zlib, struct, math): the program ships its own PNG writer and a small rasterizer (gradients, ellipses, rounded rectangles, arc strokes). Fully deterministic: no random, no clock, no network, so repeated runs are byte-identical.
