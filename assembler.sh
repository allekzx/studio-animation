#!/bin/bash
# Son + montage. Usage : ./assembler.sh nom-de-la-video
set -e
cd "$(dirname "$0")/travail"; python3 audio.py
ffmpeg -y -loglevel error -i mix.wav -af loudnorm=I=-14:TP=-1.2:LRA=11 -ar 48000 -c:a aac -b:a 192k mix.m4a
for f in $(ls seg | grep -v tmp | sort); do echo "file 'seg/$f'"; done > liste.txt
D=$(python3 -c "import json;print(json.load(open('tl.json'))['dur'])")
ffmpeg -y -loglevel error -f concat -safe 0 -i liste.txt -i mix.m4a -map 0:v -map 1:a -c copy -t $D -movflags +faststart $1.mp4
ffmpeg -v error -i $1.mp4 -f null - && ls -la $1.mp4
