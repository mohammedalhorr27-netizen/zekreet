#!/bin/sh
# Host tests for the controller. Needs node, g++ and python3.
#   1. the light protocol: the controller's parser (src/protocol.h) against the app's encoder (src/lights.js)
#   2. firmware updates: the controller's state machine (src/ota.h) on its own (test_ota.cpp), then against the app's
#      own sender (src/ota.js) in ota_e2e.cjs
cd "$(dirname "$0")" && node make_vectors.cjs && g++ -std=c++17 -Wall -I../src test_protocol.cpp -o /tmp/zk_test_protocol \
  && /tmp/zk_test_protocol < vectors.txt > /tmp/zk_proto_out.txt && python3 check.py \
  && g++ -std=c++17 -Wall -I../src test_ota.cpp -o /tmp/zk_test_ota && /tmp/zk_test_ota && node ota_e2e.cjs /tmp/zk_test_ota
