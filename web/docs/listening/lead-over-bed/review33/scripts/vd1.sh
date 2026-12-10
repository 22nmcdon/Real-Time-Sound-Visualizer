#!/bin/bash
S=/tmp/claude-0/s/881650502438/scratchpad/review33; cd $S; M=$(cat model.txt); k=$1; v=$2; SWS=${3:-24=2,28=2}; TAG=${4:-vd}
mkdir -p $TAG; printf "0.1 2.0 $k $v\n" > $TAG/${k}_${v}.txt
VOICEDUMP=$TAG/${k}_${v}.f32 ./apidump "$M" 48000 2.6 $TAG/${k}_${v}.txt $TAG/out_${k}_${v}.f32 128 "$SWS"
