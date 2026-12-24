#!/bin/sh
# One job after another on the Mac, read from out/jobs.txt a line at a time, so more can be added while it runs. A line:  act from to every samples [DIR=..] [settings=..]
cd "$(dirname "$0")"; q=out/jobs.txt
while :; do
  l=$(head -1 $q 2>/dev/null); [ "$l" = end ] && break; [ -z "$l" ] && { sleep 5; continue; }
  sed -i 1d $q; set -- $l; job="$1 $2 $3 $4 $5"; shift 5; d=""; e=""; for k in "$@"; do case $k in DIR=*) d=${k#DIR=};; *) e="$e $k";; esac; done
  echo "$(date +%T) $job $d $e"; AGAIN=1 DIR=$d ENVS="$e" LONG=7200 TAIL=2 ./mac_draw.sh $job
done
