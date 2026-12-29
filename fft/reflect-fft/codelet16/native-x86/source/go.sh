#!/bin/bash
export LC_ALL=C
(
set -e
lscpu >results/cpu.txt
grep -Eq 'AMD EPYC 9B45|6985P-C' results/cpu.txt
python3 -u build.py "$1"
sha256sum *.so paired revision >results/hashes.txt
taskset -c 0 python3 -u run.py "$1"
)
echo $? >exit.txt
