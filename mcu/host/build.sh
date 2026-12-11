#!/usr/bin/env bash
# Builds host/sitl_run.cpp with example.ino and avoid.cpp into /tmp/gozcu_mcu, against
# MAVLink C headers made from pymavlink's own common.xml (in /tmp/gozcu_mavlink_c).
set -euo pipefail
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
[ -x "$PY" ] || PY=python3
XML=$("$PY" -c 'import pymavlink, os; print(os.path.join(os.path.dirname(pymavlink.__file__), "dialects/v20/common.xml"))')
"$PY" -m pymavlink.tools.mavgen --lang=C --wire-protocol=2.0 --output=/tmp/gozcu_mavlink_c "$XML" > /dev/null
g++ -std=c++17 -O2 -Wall -Wextra -x c++ -include mcu/host/arduino_host.h \
    -isystem /tmp/gozcu_mavlink_c -Imcu -Imcu/host mcu/example.ino \
    -x none mcu/avoid.cpp mcu/host/sitl_run.cpp -o /tmp/gozcu_mcu
echo "/tmp/gozcu_mcu built"
