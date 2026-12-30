#!/bin/bash
cd "$(dirname "$0")"; for q in "$@"; do HAT=$q timeout 100 node oyna.mjs ./hatsim.mjs h${q%%:*}_ 480 270 dusuk 2>&1 | grep -v "yükleme\|günlük $" & done; wait
