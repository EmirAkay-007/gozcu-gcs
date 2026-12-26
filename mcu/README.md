# Gözcü's avoidance for the MCU

`tools/avoid.py` and the `--fly` part of `tools/fake_gozcu.py`, flown in SITL there, in C++
for the STM32U585 on the UNO Q.

| File | What it is |
|---|---|
| `sketch/sketch.ino` | **The sketch that goes on the board**: the MPU's reports, the decision (AUTO mode), the avoidance, the LEDs and the switch, and what the ground station is told (below) |
| `avoid.h`, `avoid.cpp` | The avoidance: which manoeuvre, whether the envelope allows it, the point to fly to, the commands and their retries, the single exit. No MAVLink library, no heap, float only |
| `example.ino` | How a sketch uses it with the MAVLink C library: reading the autopilot's messages, `DO_REPOSITION` and `DO_SET_MODE`, the message intervals, the five LEDs on D6–D10 (a manoeuvre lights the edge it goes towards, D8 a refusal). A guide to copy from: the joins to the sketch are marked `YOUR SKETCH` |
| `gozcu_link.h` | The MPU's reports over the UNO Q's Bridge (`Arduino_RouterBridge`), the other end of gozcu-model's `board/bridge_out.py`: the most threatening track every frame and a 20 Hz heartbeat, as `closing()`, `closing_tau()` for `avoider.loop()`, and the two watchdogs `mpu_alive()` (150 ms) and `fresh()` (350 ms) |
| `latency_test/` | A sketch of its own for the measurements: camera-to-decision latency with an LED the camera watches, and how soon the watchdogs see a frozen MPU or camera (below) |
| `host/` | `example.ino` and `avoid.cpp`, and `sketch/sketch.ino` with stand-ins for the board's libraries (`host/sketch_stub/`), as they are, built for a Linux computer and flying SITL from the MCU's port (5763) |

What goes in the commands is in `docs/message_contract.md`, *Gözcü → autopilot*.

## The board's sketch: `sketch/`

In Arduino App Lab, the app's sketch folder holds `sketch.ino` from here and, next to it, copies of
`avoid.h`, `avoid.cpp` and `gozcu_link.h` from `mcu/` (one source here; copy again after a
change). Two libraries from App Lab's library manager: **MAVLink** by Oleg Kalachev (the MAVLink 2
C library, common dialect; built against 2.0.36 on the computer) and **Arduino_RouterBridge**.
Wiring: `docs/devre/` (D0/D1 Serial1 to the USB-TTL, D3 switch, D5–D10 LEDs).

What it does every 50 ms:

- reads the autopilot's HEARTBEAT, ATTITUDE, GLOBAL_POSITION_INT, VFR_HUD and COMMAND_ACK on
  Serial1 (asking for the streams it is missing);
- safe mode (D5) while `gozcu_link` says the MPU or perception is silent;
- a closing track with τ ≤ 10 s gets one proposal, decided at once (contract v1 runs in AUTO mode
  only): flown if the envelope and the switch allow it, else refused, D8 for 2 s and tried again
  every 2 s;
- `avoider.loop()` and the LEDs of the manoeuvre's edge.

What the ground station gets (`docs/message_contract.md`): the heartbeat (ACTIVE, STANDBY on
INHIBIT, CRITICAL in safe mode), at 2 Hz and at once on a change `G_VER`, `G_STATE` (CLEAR,
ADVISORY at τ ≤ 15 s, AVOID, CLEAR OF CONFLICT for 3 s after), `G_MODE` (always AUTO), `G_ARM`,
`G_PERC`, `G_FAULT`, `G_WDT`, `G_MPU_MS`, `G_PAGE_MS`, `G_TGT_ID`, and for 5 s after each decision
`G_PROP`, `G_MNVR`, `G_DEC`, `G_WHY`, `G_TTL_MS`; and the event texts as `tools/fake_gozcu.py`
words them. Not yet: the tracks (`Tk_*`), `G_FPS`, `G_LAT_MS`, `G_TEMP`. The ground station's
commands (mode, approve, reject) are answered `MAV_RESULT_UNSUPPORTED`.

Tried on the computer: the same code built with `host/build_sketch.sh` flew SITL from port 5763,
with `tools/sketch_listen.py` standing in for mavlink-router and feeding the ground station's
`gcs/gozcu.py` (SITL does not pass the MCU's own messages on to its other ports):

```bash
mcu/host/build_sketch.sh                                   # /tmp/gozcu_sketch
.venv/bin/python -E tools/sitl_auto.py --conn tcp:127.0.0.1:5760    # airborne, AUTO
.venv/bin/python -E tools/sketch_listen.py --seconds 42 &  # waits on 5764, on to SITL's 5763
GOZCU_PORT=5764 /tmp/gozcu_sketch above mpu-off            # right | left | ahead | above | below;
                                                           # inhibit | mpu-off (at 30 s)
```

```
23:33:24 gcs INFO: Gözcü heard
23:33:27 gcs: sent set mode CONFIRM
23:33:27 gcs: Gözcü answered command 31010: MAV_RESULT_UNSUPPORTED
23:33:29 gcs WARNING: ADVISORY: track 7 drone, tau 15.0 s
23:33:34 monitor: KACINMA iz 7 tau 9.94 -> ALCAL
23:33:34 LED D9 bottom left ON
23:33:34 LED D10 bottom right ON
23:33:34 gcs WARNING: Proposal 1: descend, executing
23:33:34 gcs CRITICAL: AVOID: descending (proposal 1)
23:33:39 gcs view: ACTIVE state=AVOID mode=AUTO switch=ARM perception=RUNNING faults=none target=7 proposal=1 manoeuvre=DESCEND decision=APPROVED reason=
23:33:45 gcs NOTICE: Avoidance over, back to AUTO
23:33:45 gcs NOTICE: threat CLEAR OF CONFLICT
23:33:48 gcs NOTICE: threat CLEAR
23:33:54 LED D5 safe mode ON
23:33:54 gcs CRITICAL: Safe mode: MPU silent
23:33:59 gcs view: CRITICAL state=CLEAR mode=AUTO switch=ARM perception=PAUSED faults=MPU silent ...
```

With `inhibit`: `Proposal 1 refused: switch on INHIBIT` once, D8 lit while it is retried, the
heartbeat STANDBY. On the board (13, 17 and 26 December) the same sketch ran from App Lab with the
Bridge and with Serial1 through mavlink-router.

### The whole chain on one computer: `bridge`

`/tmp/gozcu_sketch bridge 120` plays no threat of its own: it listens on arduino-router's socket
(`/var/run/arduino-router.sock`, so it runs as root) and gives the sketch what
`perception.py --out bridge` sends. A video stream then turns the simulated aircraft:

```
drone clip -> perception.py -> gozcu_hb, gozcu_trk -> sketch.ino -> mavlink-router -> SITL
```

With SITL running and airborne, and mavlink-router's `[TcpEndpoint sitl]` on 5762, `[TcpEndpoint mcu]`
on 5791 and `[UdpEndpoint gcs]` on 14551:

```bash
.venv/bin/python -E tools/tcp_join.py 5790 5791 &    # in place of the USB-TTL
./start.sh --conn udpin:127.0.0.1:14551 &
sudo GOZCU_PORT=5790 /tmp/gozcu_sketch bridge 120 &
sudo python board/perception.py --source udp://127.0.0.1:5601 \
     --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out bridge      # in gozcu-model
ffmpeg -re -i clip9.ts -c copy -f mpegts "udp://127.0.0.1:5601?pkt_size=1316"
```

Run five times on 26 December with Halmstad's `V_DRONE_001` at 9 frames/s: every time the first
proposal came from the drone itself (track 1, drone, τ 7.8 s), the sketch turned right and the
aircraft went from heading 91° to 161°. After the drone had dropped below the treeline, a building
and trees on the horizon were taken for drones; one of them had a τ under 11 s for half a second,
which kept the avoidance going until 13 s.

## The MPU's reports: `gozcu_link.h`

On the board, `perception.py --out bridge` sends two notifications through `arduino-router`
(MessagePack-RPC); `gozcu_link.h` registers them with `Bridge.provide_safe()`, so they run
between two passes of `loop()`:

| Name | When | Parameters (all `int32_t`) |
|---|---|---|
| `gozcu_hb` | 20 Hz, from its own thread | counter |
| `gozcu_trk` | every processed frame | frame, n (tracks; 0: none), id, cls, az×100, el×100, px×10, τ×100 |

Whole numbers so that nothing depends on how a MessagePack float lands in a `float`. In the
sketch:

```cpp
#include "gozcu_link.h"
void setup() { gozcu_link::begin(); /* then Monitor.begin(), the rest */ }  // starts the Bridge once
void loop() {
  const uint32_t now = millis();
  closing_track = gozcu_link::closing(now);           // a track closing, MPU and perception alive
  closing_tau = gozcu_link::closing_tau(now);         // its τ, -1 when none
  // safe mode while !gozcu_link::mpu_alive(now) || !gozcu_link::fresh(now)
  // ... avoider.loop(closing_track, closing_tau, vehicle, now) as in example.ino
}
```

On the board, with the sketch running: `python board/bridge_out.py --check` (gozcu-model)
says whether the sketch has registered `gozcu_trk` and sends 3 s of heartbeats;
`--fake-threat 12` sends a drone closing in (τ 10 → 0 s) without the camera, to try the
avoidance in HITL before perception is in the loop.

## Measuring on the board: `latency_test/`

A sketch of its own for the two timed measurements; upload it for them, then put the main
sketch back. In App Lab, put `latency_test.ino`, `latency_meter.h` and `../gozcu_link.h` side by
side in the app's sketch folder.

- **Camera to decision**: the LED on D8 switches every 0.8–1.5 s (at random, so it does not keep
  step with the frames). `perception.py --latency-roi X,Y,W,H --out bridge` reports the
  brightness of the LED's patch with every frame (`gozcu_lat`); the first report past halfway
  towards the new state closes a measurement on the MCU's own clock: camera, Wi-Fi stream,
  decoding, the whole pipeline and the Bridge. After 100 switches: p50, p95, worst, missed.
  `perception.py --snapshot kare.jpg` saves a frame with a 100 px grid to find X,Y,W,H.
- **Safe mode**: when the heartbeat or the reports stop, it prints how long after the last one it
  noticed and lights D5. Freeze the MPU with `kill -STOP <perception's pid>`, the camera by
  stopping the laptop's stream. An upper bound of the reaction: the MCU knows when it last heard
  the MPU, not when the MPU froze.

Tried on the computer end to end (a live 10 fps MJPEG with a switching LED patch, the real
`perception.py`, a stand-in router, and this sketch's arithmetic over what came out): 51
switches measured, none missed, p50 71 ms, p95 117 ms there, where a frame takes ~13 ms; up to
one frame (100 ms at 10 fps) of it is the wait for the next frame. On the board the frame's
processing is ~170 ms (p95), so expect more.

## Checks

- `tests/test_avoid_cpp.py` holds `avoid.cpp` against `avoid.py`: the manoeuvre on a grid of
  angles, the refusals and the avoidance point for 3000 random cases each (the point within
  2 × 10⁻⁷ degrees, about 2 cm), and the flow (clear, waiting for the last τ to run out,
  timeout, the pilot taking over, resending without an answer, giving up), and that it ends
  at the same step as the Python in 300 random runs.
- `tests/test_gozcu_link.py` builds `gozcu_link.h` against a stand-in for the Bridge and checks
  the names it registers, the scaled numbers it takes back, and both watchdogs at their limits
  (149/150 ms, 349/350 ms, across `millis()` wrapping). The handler's signature was also run
  through the real `Arduino_RPClite` 0.4 wrapper on the computer, with parameters packed by
  `board/bridge_out.py`: eight `int32_t`, negative values included, a short message refused.
- `tests/test_latency_meter.py` checks the latency arithmetic on made-up switches (learning the
  two levels, frame-rounded latencies, missed switches, too little contrast, the 100-sample stop,
  the watchdog timer) and compiles `latency_test.ino` against a stand-in for the Bridge. It also compiles `example.ino` against MAVLink C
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
20:32:57 proposal: manoeuvre 4, G_WHY 0
20:32:57 LED D7 top right ON
20:32:57 LED D10 bottom right ON
20:32:57 avoiding: to 39.918841, 41.242070, 100 m; back to mode 10 after
20:32:57 autopilot answered: MAV_RESULT 0
20:33:08 LED D7 top right off
20:33:08 LED D10 bottom right off
20:33:08 avoidance over, clear: back to the previous mode
```

Not yet checked: building it in Arduino App Lab for the UNO Q's MCU, with the MAVLink
library the sketch already uses, and the Bridge on the board itself (its UART is not
Serial1, so it should not meet MAVLink on D0/D1).
