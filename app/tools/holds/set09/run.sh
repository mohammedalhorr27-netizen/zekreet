#!/bin/bash
# Sets the whole library: one run per angle, 0° in three parts (its easy grades are the slowest), four at a time; each run is followed by
# FILL=1 for the slots it missed. Writes run/a<angle>[part].json. About 15 minutes on four cores.
cd "$(dirname "$0")"; mkdir -p run
one() { ANGLES=$1 ONLY=$3 OUT=run/a$1$2.json node problems09.cjs > run/a$1$2.log 2>&1 && FILL=1 ANGLES=$1 ONLY=$3 OUT=run/a$1$2.json node problems09.cjs > run/b$1$2.log 2>&1; }
export -f one
printf '%s\n' '0 a 0,1' '40' '30' '20' '10' '0 b 2,3' '0 c 4,5' | xargs -P 4 -I{} bash -c 'one {}'
