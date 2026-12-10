#!/bin/bash
S=/tmp/claude-0/s/881650502438/scratchpad/review33; M=$(cat $S/model.txt); MIC=$1
M2=${M/mic=playerR/mic=$MIC}
for vel in 40 80 115; do for k in $(seq 21 108); do echo "$k $vel"; done; done | xargs -P4 -n2 sh -c '
f='$S'/keys/'$MIC'_$0_$1; printf "0.1 2.0 $0 $1\n" > $f.txt; '$S'/api "'"$M2"'" 48000 3.6 $f.txt $f.f32 128 "24=2,28=2"'
