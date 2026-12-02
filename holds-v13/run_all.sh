#!/bin/sh
# Build the whole set. Holds with a passing report are skipped, so this can be re-run at any time.
cd "$(dirname "$0")/generator"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
# 1) two shards for the XS/S/M holds, one finite-element solve at a time; a shard the system kills restarts
for s in 0 1; do ( for k in $(seq 1 40); do python3 -u build.py --out .. --shard $s/2 --skip-big >> ../build-log-$s.txt 2>&1 && break; done ) & done; wait
# 2) the L holds (jugs, big slopers): their solve needs the whole machine, so one at a time
for k in $(seq 1 10); do python3 -u build.py --out .. --only-big >> ../build-log-big.txt 2>&1 && break; done
# 3) every hold still without a passing report, once more, one at a time
for k in $(seq 1 10); do python3 -u build.py --out .. --retry >> ../build-log-retry.txt 2>&1 && break; done
