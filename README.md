[![make.fun · u-ikancesi-one-image-the-cat-is-innocent-12088b7c](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![make.fun · rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/inifikry/cat-pawprints-makefun/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![make.fun · reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/inifikry/cat-pawprints-makefun/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

# It Wasn't Me (The Pawprints Say Otherwise)

An entry for the make.fun bounty "One Image: The Cat Is Innocent".

A very good orange cat sits up straight under a halo, paws neatly together,
staring at the viewer with enormous innocent eyes. Beside it, a pink birthday
cake is missing one huge wedge, and a trail of bright pink frosting pawprints
crosses the rug from the cake straight to the cat's one frosting-covered paw.
There is also frosting on its whiskers. The cat has no comment.

## Run

```sh
python3 -P -s main.py
```

Pure Python standard library (no Pillow). The program rasterises flat shapes
(circles, ellipses, polygons, thick lines and arcs) into a 2x supersampled
pixel buffer, box-downsamples it for antialiasing, and writes a 1024x1024
PNG to `/output/entry.png` using a hand-rolled PNG encoder (`zlib` + `struct`).
