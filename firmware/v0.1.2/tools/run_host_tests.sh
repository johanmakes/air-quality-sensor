#!/usr/bin/env bash
# Compiles and runs the air-logic tests on this computer (needs g++).
set -e
cd "$(dirname "$0")/.."
g++ -std=c++17 -Wall -Itest/stub test/host_test_air_logic.cpp src/air_logic.cpp -o /tmp/aqs_host_test
/tmp/aqs_host_test
