#!/bin/sh
# full build, two shards (resumable: holds that already passed are skipped)
cd "$(dirname "$0")/generator"
python3 -u build.py --out .. --shard 0/2 > ../build-log-0.txt 2>&1 &
python3 -u build.py --out .. --shard 1/2 > ../build-log-1.txt 2>&1 &
wait
