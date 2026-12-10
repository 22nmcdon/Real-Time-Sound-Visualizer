#!/bin/bash
S=/tmp/claude-0/s/881650502438/scratchpad/review33; cd $S; M=$(cat model.txt); k=$1; tag=$2; sw=$3
mkdir -p s2; printf "0.1 1.0 $k 80\n" > s2/n_${k}_$tag.txt
./api "$M" 48000 1.2 s2/n_${k}_$tag.txt s2/o_${k}_$tag.f32 128 "24=2,28=2,15=1$sw"
# Then: thud = energy under 0.7 f0 in the first 40 ms, against the whole signal over 0.2-0.4 s.
