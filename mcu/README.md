# Gözcü's avoidance for the MCU

`tools/avoid.py` and the `--fly` part of `tools/fake_gozcu.py`, flown in SITL there, in C++
for the STM32U585 on the UNO Q.

| File | What it is |
|---|---|
| `avoid.h`, `avoid.cpp` | The avoidance: which manoeuvre, whether the envelope allows it, the point to fly to, the commands and their retries, the single exit. No MAVLink library, no heap, float only |
| `example.ino` | How a sketch uses it with the MAVLink C library: reading the autopilot's messages, `DO_REPOSITION` and `DO_SET_MODE`, the message intervals, the five LEDs. A guide to copy from: the joins to the sketch are marked `YOUR SKETCH` |
| `host/` | `example.ino` and `avoid.cpp` as they are, built for a Linux computer and flying SITL from the MCU's port (5763) |

What goes in the commands is in `docs/message_contract.md`, *Gözcü → autopilot*.

## Checks

- `tests/test_avoid_cpp.py` holds `avoid.cpp` against `avoid.py`: the manoeuvre on a grid of
  angles, the refusals and the avoidance point for 3000 random cases each (the point within
  2 × 10⁻⁷ degrees, about 2 cm), and the flow (clear, waiting for the last τ to run out,
  timeout, the pilot taking over, resending without an answer, giving up), and that it ends
  at the same step as the Python in 300 random runs. It also compiles `example.ino` against MAVLink C
  headers generated from pymavlink's `common.xml`.
- For the Cortex-M33 (`arm-none-eabi-g++ -mcpu=cortex-m33 -mfpu=fpv5-sp-d16
  -mfloat-abi=hard -Wdouble-promotion`) `avoid.cpp` compiles to under 1 KB of code (844 bytes with `-Os`) and needs
  only `sinf`, `cosf` and `lroundf`: nothing in double precision.
- Against SITL:

```bash
mcu/host/build.sh                         # /tmp/gozcu_mcu
.venv/bin/python -E tools/sitl_auto.py    # with SITL running: airborne, AUTO
/tmp/gozcu_mcu left                       # right | left | ahead | above | below
```

  It plays the encounter (a drone closing from 5 s to 20 s with τ running down to 0 at 20 s,
  the proposal at 10 s, approved at once) and prints the proposal, the LEDs and the
  autopilot's answers; the avoidance ends 1 s after the drone has passed:

```
17:48:51 proposal: manoeuvre 4, G_WHY 0
17:48:51 avoiding: to 39.906221, 41.241471, 100 m; back to mode 10 after
17:48:51 LED right ON
17:48:51 autopilot answered: MAV_RESULT 0
17:49:02 LED right off
17:49:02 avoidance over, clear: back to the previous mode
```

Not yet checked: building it in Arduino App Lab for the UNO Q's MCU, with the MAVLink
library the sketch already uses.
