#!/bin/bash
# EP017: first minute as a preview, then the full render (resumes finished segments), check of every segment, join, measurements
cd /d/claude/episodes/EP017_testudo/10_EDIT
PY=/d/claude/unfolded-history-studio-v2/.venv/Scripts/python.exe; export PYTHONIOENCODING=utf-8
L=../12_QC/full.log; exec > $L 2>&1
if [ "$1" = "prev" ]; then echo "preview $(date)"; PREVIEW_N=64 $PY preview_17.py; echo "PREVIEW DONE $? $(date)"; fi
echo "start $(date)"; $PY ep17.py render --jobs 11; echo "render exit $? $(date)"
B=$($PY ../12_QC/bad.py 2>&1); echo "bad: $B"
if [ "$(echo "$B" | tail -1 | tr -d '\r')" = "[]" ]; then
  $PY ep17.py mux; echo "mux exit $?"
  V=../11_EXPORT/EP017_la_tortuga_romana_v01.mp4
  ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of compact $V
  ffmpeg -hide_banner -nostats -i $V -vf "scale=480:-2,blackdetect=d=0.15:pix_th=0.05,freezedetect=n=0.0005:d=1.2" -af ebur128=peak=true -f null - > ../12_QC/det_full.txt 2>&1
  grep -E "black_start|freeze_" ../12_QC/det_full.txt; tail -20 ../12_QC/det_full.txt | grep -E "^ +(I:|Peak:)"
fi
echo "FINISHED $(date)"
