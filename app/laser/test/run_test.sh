#!/bin/sh
# Host tests for the laser controller. Needs node and g++. Run from anywhere.
#   1. drawing and calibration (geom.h, frame.h) against a model of the real projector and board
#   2. the app's own bytes (src/lights.js, via make_vectors.cjs) through protocol.h and laser.h
#   3. laser.h's rules (calibration save/refuse, nudges, tuning limits, tests)
# Then render.py draws the beam paths to /tmp/zk_*.png (needs python3 with Pillow) for a look by eye.
cd "$(dirname "$0")/.." && node test/make_vectors.cjs && g++ -std=c++17 -O1 -Wall -I../firmware/src test/host_test.cpp -o /tmp/zk_laser_test \
  && /tmp/zk_laser_test && (python3 test/render.py || true)
