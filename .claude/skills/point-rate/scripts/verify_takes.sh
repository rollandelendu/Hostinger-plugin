#!/bin/bash
# Transcribe the first 1.3 s and last 1.6 s of every segment ON ITS OWN, so a clipped first/last word shows up.
# Whole-cut transcripts hide clipped and duplicated words (WhisperX merges/dedupes them).
# usage: verify_takes.sh audio16k.wav segs.txt
A=$1; S=$2; T=$(mktemp -d); i=0
while read s e; do i=$((i+1)); st=$(python3 -c "print(max($s,$e-1.6))")
  ffmpeg -nostdin -v error -y -ss $s -t 1.3 -i $A -af "adelay=500,apad=pad_dur=1" $T/h$i.wav
  ffmpeg -nostdin -v error -y -ss $st -to $e -i $A -af "apad=pad_dur=1" $T/t$i.wav; done < $S
for f in $(ls $T/*.wav | sort -V); do HF_HUB_DISABLE_XET=1 ~/.cache/watch/whisperx-venv/bin/whisperx $f --model small --device cpu --compute_type int8 --language en --vad_method silero --output_format txt --output_dir $T >/dev/null 2>&1
  echo "$(basename $f .wav): $(tr '\n' ' ' < ${f%.wav}.txt)"; done
