#!/bin/bash
cd /tmp/htb_mooney
N=8
for i in 0 2 4 6; do python3 render.py seg $i $N; done > seglog_a.txt 2>&1 &
for i in 1 3 5 7; do python3 render.py seg $i $N; done > seglog_b.txt 2>&1 &
wait
echo ALLDONE >> seglog_a.txt
