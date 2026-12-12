#!/usr/bin/env bash
# Builds host/sketch_run.cpp with sketch/sketch.ino, avoid.cpp and gozcu_link.h into
# /tmp/gozcu_sketch, against MAVLink C headers made from pymavlink's own common.xml (in
# /tmp/gozcu_mavlink_c) and the stand-ins in host/sketch_stub for the board's libraries.
set -euo pipefail
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
[ -x "$PY" ] || PY=python3
XML=$("$PY" -c 'import pymavlink, os; print(os.path.join(os.path.dirname(pymavlink.__file__), "dialects/v20/common.xml"))')
"$PY" -m pymavlink.tools.mavgen --lang=C --wire-protocol=2.0 --output=/tmp/gozcu_mavlink_c "$XML" > /dev/null
# -Wno-format-truncation: the event texts are cut at STATUSTEXT's 50 characters on purpose
g++ -std=c++17 -O2 -Wall -Wextra -Wno-format-truncation -x c++ -include mcu/host/arduino_host.h \
    -include mcu/host/sketch_stub/Arduino_RouterBridge.h \
    -isystem /tmp/gozcu_mavlink_c -Imcu/host/sketch_stub -Imcu -Imcu/host mcu/sketch/sketch.ino \
    -x none mcu/avoid.cpp mcu/host/sketch_run.cpp -o /tmp/gozcu_sketch
echo "/tmp/gozcu_sketch built"
