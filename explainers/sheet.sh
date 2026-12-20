#!/bin/sh
# contact sheet of stills: sh explainers/sheet.sh 8001 "t1,t2,..." out.jpg
id=$1; ts=$2; out=${3:-out/sheet.jpg}; node explainers/render.mjs --id $id --frames $ts ${4:-} >/dev/null || exit 1
n=$(echo $ts | tr ',' '\n' | wc -l); in=""; for t in $(echo $ts | tr ',' ' '); do in="$in -i out/x$id-$t.jpg"; done
ffmpeg -v error -y $in -filter_complex "$(i=0; for t in $(echo $ts | tr ',' ' '); do printf "[$i:v]scale=432:-1[a$i];"; i=$((i+1)); done; i=0; for t in $(echo $ts | tr ',' ' '); do printf "[a$i]"; i=$((i+1)); done)hstack=inputs=$n" -q:v 3 $out && echo $out
