#!/bin/bash
# ./render.sh <quality: l|h> <tag>   l = 540px 15fps draft, h = 1080px 30fps
set -e
cd "$(dirname "$0")"
MANIM=${MANIM:-manim}   # Manim CE 0.20
SCENES="S1Dots S2Ref S3Ref2025 S4Date S5Deadline S6Proof"
Q=${1:-l}; TAG=${2:-draft}; VLANG=${VLANG:-hr}; export VLANG
if [ "$Q" = h ]; then R=1080,1080; F=30; else R=540,540; F=15; fi
$MANIM -r $R --frame_rate $F --disable_caching -v WARNING --media_dir media-$VLANG script.py $SCENES
DIR=media-$VLANG/videos/script/${R#*,}p$F
: > concat.txt
for s in $SCENES; do echo "file '$PWD/$DIR/$s.mp4'" >> concat.txt; done
mkdir -p out stills
ffmpeg -v error -y -f concat -safe 0 -i concat.txt -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart out/leanlaw-$VLANG-$TAG.mp4
t=0; for s in $SCENES; do d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $DIR/$s.mp4); printf "%-12s starts@%5.1fs  dur %4.1fs\n" $s $t $d; t=$(python3 -c "print($t+$d)"); done
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/leanlaw-$VLANG-$TAG.mp4); echo "total ${D}s"
ffmpeg -v error -y -i out/leanlaw-$VLANG-$TAG.mp4 -vf "fps=16/$D,scale=360:-1,tile=4x4" -frames:v 1 stills/contact-$TAG.png
echo "out/leanlaw-$VLANG-$TAG.mp4"
