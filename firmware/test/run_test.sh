#!/bin/sh
# Checks the controller's parser (src/protocol.h) against the app's encoder (src/lights.js). Needs node and g++.
cd "$(dirname "$0")" && node make_vectors.cjs && g++ -std=c++17 -Wall -I../src test_protocol.cpp -o /tmp/zk_test_protocol \
  && /tmp/zk_test_protocol < vectors.txt > /tmp/zk_proto_out.txt && python3 check.py
