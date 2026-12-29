#!/bin/bash
# Xuat phim: chay "bash xuat.sh" trong thu muc nay
set -e; cd "$(dirname "$0")"; mkdir -p tam; rm -f tam/*
node tieng.mjs
P=8; F=720; S=$((F/P)); pids=()
for i in $(seq 0 $((P-1))); do node phim.mjs xuat $((i*S)) $(((i+1)*S)) tam/p$i.mp4 & pids+=($!); done
for p in "${pids[@]}"; do wait $p; done
for i in $(seq 0 $((P-1))); do echo "file 'p$i.mp4'"; done > tam/ds.txt
ffmpeg -v error -y -f concat -safe 0 -i tam/ds.txt -i ../audio/tieng-dong-ban-code.wav -i ../audio/bgm-teller-of-the-tales.mp3 -i ../audio/loi-dan-timeline.wav -filter_complex "[1:a]aformat=channel_layouts=stereo[n];[2:a]atrim=0:23,asetpts=PTS-STARTPTS,afade=t=in:d=0.5,afade=t=out:st=22.4:d=0.6,volume=0.30,aresample=48000,apad=whole_dur=30[m];[n][m]amix=inputs=2:normalize=0[bed];[3:a]asplit[vo][k];[bed][k]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300[d];[d][vo]amix=inputs=2:normalize=0,volume=1.6,alimiter=limit=0.8:level=0,atrim=0:30[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart ../output/phat-minh-ra-lua-ban-code-1080p.mp4
rm -r tam
