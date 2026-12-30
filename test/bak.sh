#!/bin/bash
# bak.sh onek W H sutun dosya...: sahneleri paralel çizip tek tabloda toplar
o=$1; w=$2; h=$3; c=$4; shift 4; cd "$(dirname "$0")"; mkdir -p cik; rm -f cik/${o}_*
for f in "$@"; do node cek.mjs $f ./cik/${o}_ $w $h 2>&1 | grep -v "GPU stall" | cut -c1-900 & done; wait; python3 tablo.py ./cik/${o}_ $w $h $c
