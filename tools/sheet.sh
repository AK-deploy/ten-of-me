#!/bin/zsh
# sheet.sh out.png cols width files...   puts pictures side by side
out=$1; cols=$2; w=$3; shift 3; n=$#; i=(); for f in "$@"; do i+=(-i $f); done; rows=$(( (n+cols-1)/cols ))
f=""; l=""; for ((k=0;k<n;k++)); do f+="[$k]scale=$w:-1[v$k];"; l+="[v$k]"; done
lay=""; for ((k=0;k<n;k++)); do c=$((k%cols)); r=$((k/cols)); x="0"; for ((j=0;j<c;j++)); do x+="+w0"; done; y="0"; for ((j=0;j<r;j++)); do y+="+h0"; done; lay+="${x}_${y}|"; done
if ((n==1)); then ffmpeg -y -loglevel error -i $1 -vf scale=$w:-1 $out; else ffmpeg -y -loglevel error $i -filter_complex "$f${l}xstack=inputs=${n}:layout=${lay%|}:fill=black" -frames:v 1 $out; fi
