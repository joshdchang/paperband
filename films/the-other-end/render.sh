#!/bin/zsh
# draw shots at full size, several at once: P=6 ./render.sh shot shot ...   (long ones are shared out); no names: all of them
cd "$(dirname "$0")"; ./run.sh film.py list > out/list.txt; want=("$@"); [ $# = 0 ] && want=($(awk '$4{print $4}' out/list.txt))
for s in $want; do n=$(awk -v s=$s '$4==s{print $3}' out/list.txt); of=$(( (n + 23) / 24 )); for i in $(seq 0 $((of-1))); do echo $s $i $of; done; done | LONG=${LONG:-1500} xargs -P ${P:-6} -L1 sh -c './run.sh film.py "$0" "$1" "$2" 2>&1 | grep -v Warn | tail -2'
for s in $want; do n=$(awk -v s=$s '$4==s{print $3}' out/list.txt); m=$(ls out/frames/$s 2>/dev/null | wc -l); [ $m -ge $n ] || echo "$s: $m of $n"; done; echo done $(date +%T)
