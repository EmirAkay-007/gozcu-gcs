# Gözcü: camera-based detect-and-avoid for small UAVs on the Arduino UNO Q

> Project Hub text (English), shortened from `docs/yayin.md`, which stays the single source: numbers
> and their sources are there. Lines starting with `> HUB` say what to do in the editor; they are not
> part of the text.

**Title:** Gözcü: Camera-Based Detect-and-Avoid for Small UAVs on the Arduino UNO Q

**One-line intro:** The AI on the Linux side spots an approaching drone and proposes; the real-time
microcontroller decides and steers the aircraft away.

**Tags:** at most three, from the Hub's own list: artificial intelligence, drones, safety (or the
nearest names on the list). No component names.

**Cover:** `gorsel/edeler_kapak.jpg`

**Category:** Artificial Intelligence · **Team:** Edeler (Hüseyin Emir Akay, Ömer Mahfuz Eren)

---

## Overview

Gözcü ("lookout" in Turkish) is a detect-and-avoid (DAA) system for small unmanned aircraft built on
one Arduino UNO Q. The Linux side (Qualcomm QRB2210) watches the sky through a camera, finds drones,
birds and aircraft, tracks them and estimates the time to collision (τ) from how fast they grow in the
image. The microcontroller (STM32U585) checks every proposal against the flight envelope and a
physical ARM/INHIBIT switch, and it is the only part that commands the autopilot. We tested it with
the board on the bench flying a simulated ArduPilot plane (hardware in the loop).

What we measured:

- **9.2 frames/s** of live perception on the board in the bench set-up (target ≥ 8 Hz).
- In simulation against a real autopilot, **none of the 6 encounters with a head-on light aircraft
  ended in a near mid-air collision**: the proposal comes ~9 s before impact, closest approach 202 m.
  In the other encounter types the distance opened, but mostly not enough (see Limitations).
- Out-of-envelope proposals (switch on INHIBIT, descending below the minimum altitude) were
  **refused on the board**, as in 3000 randomised cases on the computer.
- A **real drone in a recorded clip turned the simulated aircraft** in 5 runs out of 5 (on a computer,
  with the board's perception and MCU code).
- The camera-to-decision latency and the safe-mode times were **not measured** on the board; what
  stands in for them is listed in Results.

> HUB: embed the public YouTube link of `edeler_video_en.mp4` (86 s) here, and add the same link
> under Documentation.

## The problem

In a crewed aircraft the last line of defence against a collision is the pilot's eye: "see and
avoid". An uncrewed aircraft needs a system to do that. Transponders and ADS-B only show the aircraft
that carry them, and many do not: in the US small drones under Part 107 are not allowed to transmit
ADS-B Out (14 CFR 107.53), gliders and balloons may fly without it in parts of the airspace where others must carry it,
and birds transmit nothing. Seeing that traffic needs a non-cooperative sensor.

A camera is light, cheap and already on most drones. The hard part is elsewhere: while there is time
to act the target is a few pixels wide, a head-on encounter leaves only seconds, a single camera does
not measure distance (τ has to come from the target's growth), and all of it must run on a small
board in real time. We count success the way aviation does: a **near mid-air collision (NMAC)** is
closer than 500 ft (152.4 m) horizontally and 100 ft (30.5 m) vertically at the same time.

## Architecture: the AI proposes, the microcontroller decides

The perception that finds objects in the sky can be wrong, so it is not the part that commands the
aircraft. The UNO Q lets us build that split into the hardware:

- **MPU (QRB2210, Debian, Python): perception.** Sky mask → candidates → YOLO11n-cls → tracking → τ.
  It only **reports**; it never talks to the aircraft.
- **MCU (STM32U585, Arduino sketch on Zephyr): decision.** It reads the report, proposes a manoeuvre
  for an approaching threat, checks it against the envelope and the switch, and sends the autopilot
  one command. It is the only part that talks to the autopilot.

This is a small instance of *run-time assurance* (the Simplex architecture): a complex component that
cannot be fully verified sits behind a simple core that can. However wrong the perception is, it
cannot put the aircraft outside the envelope, below the minimum altitude or into a manoeuvre while
the switch is on INHIBIT.

> **Why the UNO Q?** The two halves need two different computers: perception needs Linux, Python,
> OpenCV and a neural network; the safety decision needs a microcontroller with fixed timing that
> keeps running if Linux freezes. The UNO Q has both on one board with a ready link between them
> (Bridge). Anywhere else this would be two boards and a link we would have to write ourselves.

![Gözcü architecture](diyagram/edeler_mimari_ozet_en.png)

**MPU → MCU over Bridge.** Gözcü uses only one-way Bridge notifications, so a slow MCU can never
stall perception: `gozcu_hb` (heartbeat, 20 Hz) and `gozcu_trk` (every processed frame: frame number,
track count, the most dangerous track's id, class, azimuth, elevation, pixel size and τ, all as
`int32`). The largest message is 39 bytes.

**Two watchdogs and safe mode.** The MCU stops trusting the MPU if no heartbeat comes for 150 ms
(Linux froze) or no track report for 350 ms (the camera froze while Linux still runs). Either way it
enters safe mode: the D5 LED lights and no new proposal is made. An avoidance already in progress
runs until the last τ has passed, so losing perception never turns the aircraft back into the
threat.

**MCU → ground over standard MAVLink.** The MCU is a MAVLink component on the autopilot's serial port
(Serial1, 115200 baud). It reports state, proposals and events with standard messages only
(`NAMED_VALUE_INT/FLOAT`, `STATUSTEXT`, `HEARTBEAT`), so MAVProxy and QGroundControl show them as they
are. Our ground station reports and asks, but never sends an avoidance itself; both sides follow a
written message contract (`docs/message_contract.md`).

## Perception on the board

The target is a few pixels wide, and shrinking a 1280×720 frame for a full-frame detector would
shrink it further. So cheap classic image processing finds **where to look** at full resolution and
the neural network only answers **what it is** for those small patches. Every frame, in grey scale:

1. **Sky mask** (~1–1.6 ms at 1280×720 on a PC; not timed separately on the board): ground is found at ~160 px width (dark-and-textured or very textured
   regions); sky is what is left and touches the top edge.
2. **Candidates:** morphological top-hat and black-hat for small bright and dark blobs, with a
   threshold computed from sky pixels only; at most 8 candidates, searched at half resolution.
3. **Crop:** a square window four times the object, 32–256 px, taken from the full-resolution frame
   and resized to 128×128. The training set was built with the **same function**.
4. **Classifier:** YOLO11n-cls at 96×96, four classes (drone, bird, aircraft, background), FP32 in
   LiteRT, batch 8.
5. **Tracking and τ:** a Kalman filter in angle space (azimuth, elevation), confirmation in 2 of 3
   frames, deletion after 3 misses. τ = 1 / (d ln s / dt), with the slope taken as the Theil-Sen
   median over the last 1.5 s and reported only if the size grew by at least 10 %; otherwise τ is
   "unknown" (−2) or "not approaching" (−1).

The 10 % growth rule came out of the encounter campaign: with 20 %, τ appeared only ~5 s before
impact and the head-on light aircraft was an NMAC in 6 of 6 encounters; with 10 % it appears at
~10.7 s and the NMACs went to 0 of 6.

Board speed in the bench set-up (laptop camera streamed over Wi-Fi as 10 fps MJPEG, 60 s): **9.21
frames/s**, total processing p95 105 ms, capture-to-output p95 118 ms; 553 of 567 source frames
processed, 8 candidates classified in every frame. When the board has to decode 720p H.264 itself,
decoding shares the cores and the rate drops to 6.3 frames/s.

## The model

Trained on crops cut from the visible-band videos of the Halmstad drone-detection dataset (CC0 1.0),
with the board's own candidate generator: background crops are the false alarms the generator really
produces, part of them deliberately from plain sky so the model cannot learn "texture means
background". Split by recording session (70/15/15) so the test scenes are unseen. 430 mislabelled
crops (unlabelled birds and drones in the background class) were found by out-of-fold scoring and
removed. YOLO11n-cls, ImageNet-pretrained, 60 epochs, no vertical flip, no random erasing (it can
wipe out a 5-pixel bird).

On the 4454-crop test split: **target recall 0.957** (a drone, bird or aircraft not called
background), **background false alarm 0.012**. By target size:

| Target size (px) | < 8 | 8–16 | 16–32 | 32–64 | > 64 |
|---|---|---|---|---|---|
| Drone | 0.87 | 0.98 | 1.00 | 1.00 | 1.00 |
| Bird | 1.00 | 1.00 | 0.97 | 0.92 | – |
| Aircraft | 0.98 | 0.99 | 0.88 | 0.86 | 1.00 |
| **All** | **0.94** | **0.99** | **0.98** | **0.89** | **1.00** |

A track opens on `1 − p(background)` whatever the class, and the class is only a label in the ground
station, so the number that matters for safety is how often a target is taken for background: 3.9 %
of drones, 0.5 % of birds, 7.8 % of aircraft. Bird → drone confusion is 6.9 %, drone → bird 1.3 %.

**Why FP32 and not INT8:** on 512 sample crops the INT8 model's target recall fell from 0.961 to
0.859, and drones correctly called drones fell from 87/128 to 9/128. A missed drone is the most
expensive error here, so we kept FP32 and found the speed elsewhere.

![Perception locking on a drone: track, size and τ](gorsel/edeler_kilitlenme_en.jpg)

## How we built it

Every stage ended with a measurement, and that measurement decided the next stage.

**Stage 1: the contract and the ground station first.** Before touching the board we wrote down what
the microcontroller and the ground station say to each other. The ground station was built to that
contract and tried in simulation against a program that imitates Gözcü, so when the board arrived only
one side was new.

![The ground station in simulation: camera picture, tracks, map and Gözcü's decision](screenshots/interface.jpg)

**Stage 2: data and model.** Label readers, the crop generator and training. Part of the first model's
mistakes were label mistakes: unlabelled birds and drones sat in the background class. We found and
removed 430 of those crops.

![Confusion matrix on the test images](model/edeler_karisiklik_en.png)

**Stage 3: real footage and the sky mask.** Our phone recordings of the sky taught the first big
lesson: the most contrasted spots came from buildings and trees and pushed a real gull out of the list.
The sky mask came from that.

![Left, no mask: most of the 8 candidates go to the field. Right, with the mask: the field is out, the candidates are in the sky and on the horizon](gorsel/edeler_gokyuzu_maskesi.jpg)

**Stage 4: speed on the board.** The first measurement on the board was 1088 ms per frame (p95). Eight
candidates instead of 64, a half-resolution search and three threads brought it to about 168 ms; an
MJPEG source instead of H.264 brought it to 105 ms.

![The Arduino UNO Q and its connections](gorsel/edeler_kart_yakin.jpg)

**Stage 5: the decision code on the microcontroller.** The avoidance was written in Python, flown in
simulation and then translated to C++; tests pin both versions to the same decision. A physical
ARM/INHIBIT switch has the last word: on INHIBIT nothing is flown.

![ARM/INHIBIT switch with its safety cover](gorsel/edeler_anahtar.jpg)

**Stage 6: 54 simulated encounters.** The campaign showed two mistakes. The avoidance ended too early:
the turn took the target out of view and the aircraft went back to its mission, towards the threat; now
it waits until the last τ has run out. And τ came too late: lowering the growth rule from 20 % to 10 %
moved the proposal from 5 to 9 seconds before impact.

![Head-on light aircraft: what the growth rule changed](gorsel/edeler_kampanya_en.png)

**Stage 7: real board, simulated aircraft.** A camera watches a screen, Wi-Fi carries the picture to the
board, perception and decision run on the board, and the aircraft flies in simulation. Looking at the
photos we noticed that two LED wires were swapped, so two manoeuvres showed on the wrong edge; swapping
them back fixed it.

![The bench: a laptop camera watches a tablet, the board runs perception and the decision (the third-party video on the tablet is blurred)](gorsel/edeler_kamera_duzeni.jpg)

**Stage 8: four directions and a real drone.** Finally we tried all four directions on the board and ran
the whole chain on a clip of a real drone; both are in Results.

## Hardware and wiring

| Pin | Use |
|---|---|
| D0 / D1 (Serial1) | MAVLink through a CP2102 USB-TTL to mavlink-router, 115200 baud |
| D3 | ARM/INHIBIT switch to GND, `INPUT_PULLUP`, LOW = ARM |
| D5 | safe-mode LED |
| D6 / D7 | top-left / top-right LED |
| D8 | middle LED: refused proposal |
| D9 / D10 | bottom-left / bottom-right LED |

Each LED has a 330 Ω resistor (~4 mA at 3.3 V). The CP2102's supply pin is left unconnected. The
schematic was drawn from this table with `schemdraw` (`docs/devre/`).

![Schematic](devre/edeler_devre_semasi_en.png)

![The board, the USB-TTL and the LEDs on the breadboard](gorsel/edeler_proje.jpg)

![USB-TTL: only RXD, TXD and GND are connected](gorsel/edeler_usb_ttl.jpg)

## Decision logic on the MCU

**When to propose:** the MPU is alive and perception fresh, the most dangerous track is approaching
(τ > 0) and **τ ≤ 10 s**. A track id that has been decided never gets a second proposal.

**Which manoeuvre:** clearly above or below (|EL| > |AZ| + 3° and |EL| > 5°) → descend or climb away
from it; nearly head-on (|AZ| ≤ 5°) → turn right, like converging aircraft; otherwise turn away.

**When it is refused** (first match wins; the middle LED D8 lights and the reason goes to the ground
station): switch on INHIBIT · bank > 45° or pitch > 25° · a descent that would take the aircraft
below 30 m above home · a climb below 12 m/s airspeed.

**How it is flown:** one `MAV_CMD_DO_REPOSITION` to a point 400 m ahead, 60° left or right, or 40 m
above or below; repeated only if the autopilot does not answer within 1 s (3 tries). LEDs show the
edge the manoeuvre heads for: climb D6+D7, descend D9+D10, left D6+D9, right D7+D10.

**When it ends:** 1 s after the threat has passed, meaning no approaching track **and** the last τ
has run out, the aircraft is handed back to its previous mode (AUTO in a mission); at the latest after
20 s; at once if the pilot changes the mode. Waiting for τ instead of for the track to disappear came
from the campaign: the turn takes the target out of the camera's view quickly, and releasing then
returned the aircraft ~7 s before closest approach, after which AUTO turned it back into the threat.

The decision code (`mcu/avoid.cpp`) is 844 bytes at `-Os` for the Cortex-M33, uses no heap and no
`double`, and is checked against its Python twin in 3000 random cases per rule and 300 random runs of
the whole flow. Of the three modes in the contract (WARN, CONFIRM, AUTO), the v1 sketch implements
AUTO; the ground-station side of the other two exists and was tested against a simulated Gözcü.

## How we tested

Flight-testing a safety system for a drone was neither safe nor possible in the time of this
competition, so Gözcü was tested in three layers, each with what it does **not** show:

![Three test layers](diyagram/edeler_test_layers.png)

1. **On the computer:** 334 tests (ground station, the MCU's C++ and its Python twin, Bridge,
   watchdog limits at 149/150 ms and 349/350 ms). The MCU code is also compiled on the PC and flies
   a real ArduPlane SITL through the MCU's port. *Not shown:* the board's real speed and timing.
2. **SITL encounter campaign:** the MCU's decision and avoidance flown 54 times against ArduPlane
   4.7.3 SITL: head-on, crossing and overtaking, against a light aircraft, a large drone and a small
   drone, each set up to pass within 0–20 m without avoidance. The target's track is geometric but
   carries perception's limits: only inside the field of view and against the sky, at least 4 px,
   reported after 0.35 s, τ computed with the tracker's own rule, 0.25 s delay. *Not shown:*
   perception itself (no false alarms, no class errors).
3. **Hardware in the loop on the bench:** SITL and the ground station on a laptop, mavlink-router
   linking them to the MCU's Serial1 through the USB-TTL, real perception on the MPU watching a
   phone or tablet screen through the laptop camera. *Not shown:* real flight and the board's own camera.

![Hardware in the loop](diyagram/edeler_masa_duzeni_en.png)

## Results

| Target | Result |
|---|---|
| Perception ≥ 8 Hz | ✓ **9.21 frames/s** (bench set-up, 60 s); 6.3 when the board decodes 720p H.264 itself |
| Camera-to-decision latency p95 < 250 ms | **not measured.** Inside perception, capture to output p95 118 ms (141 ms in the real chain); camera transport and Bridge not included |
| Safe mode, MPU silent < 200 ms | **time not measured.** Threshold 150 ms tested at its limit on the computer; seen on the board (`Safe mode: MPU silent`) |
| Safe mode, camera frozen < 500 ms | **time not measured.** Threshold 350 ms tested at its limit on the computer; seen on the board (`Safe mode: perception stale`) |
| All out-of-envelope proposals refused | ✓ 3000 random cases; ✓ on the board: INHIBIT and minimum altitude |
| ≥ 50 encounters | ✓ 54 |

**Encounter campaign** (54 encounters, 10 % growth rule):

| | Result |
|---|---|
| Head-on light aircraft: proposal before impact | ~9 s (5 s with the 20 % rule) |
| Head-on light aircraft: closest approach (median) | **202 m** (89 m with the 20 % rule) |
| Head-on light aircraft: NMAC | **0/6** (6/6 with the 20 % rule) |
| All encounters: NMAC | 48/54 |
| Back to AUTO | 54/54, ~2 s after closest approach |

**On the board, all four directions** (26 December, synthetic threats from the MPU, SITL aircraft):

| Threat from | Decision and LEDs | What the aircraft did |
|---|---|---|
| the left | turn right, D7 + D10 | heading 8° → 79° |
| the right | turn left, D6 + D9 | heading 338° → 272° |
| above | descend, D9 + D10 | altitude 100 → 85 m |
| below | climb, D6 + D7 | altitude 100 → 134 m |

![The four manoeuvres and their LEDs](gorsel/edeler_dort_yon.jpg)

When the threat program ended, its heartbeat stopped and D5 lit: safe mode, with the aircraft staying
on its mission. Both refusals were seen on the board too, and Bridge took about 360 messages per run
with no errors.

**From a real drone to a turn** (on a computer): a clip of a real drone (`V_DRONE_001`, CC0) was
streamed at 9 frames/s to the same `perception.py`, whose Bridge messages went to the same
`sketch.ino`, compiled for the PC, which flew ArduPlane SITL through mavlink-router. In five runs out
of five the first proposal came from the drone itself (class drone, τ 7.8 s), the decision was to
turn right, and the aircraft turned from heading 91° to 161°.

![The ground station during the full chain: the drone, AVOID and the aircraft turning](gorsel/edeler_tam_zincir.jpg)

**With the live camera on the board** the chain also ran end to end: proposals raised from a video on
a screen turned the SITL aircraft (17 and 26 December). We count this as proof that the chain works,
not that detection is right: in one of the recordings the object that raised the proposal was most
likely something on the ground and not the drone. A 60 s empty-sky video opened no track at all.

## Limitations

- **Most campaign encounters are still near misses:** 48 of 54 count as NMAC even with Gözcü. It
  prevents them fully only for the head-on light aircraft; elsewhere it opens the distance but not to
  152 m (head-on large drone: 6 m → 90 m). Reasons: one forward camera (a crossing light aircraft
  never entered the 70° field of view in 5 of 6 runs), small targets stay under 10 px so τ stays
  unknown, τ arrives late and ~0.7 s high, and a 60° turn is not always enough.
- **Speed depends on the source:** 9.2 frames/s with a 10 fps MJPEG source, 6.3 when decoding H.264.
- **Not measured on the board:** end-to-end latency and safe-mode times (the method and the
  measuring sketch are in `mcu/latency_test/`).
- **Not flight:** SITL and the bench only; the camera is a laptop camera looking at a screen.
- **False alarms near the ground:** Gözcü is meant to look at the sky. When buildings, trees or the
  ground fill the picture, some of them are taken for drones; in the full-chain run two objects on the
  horizon were, after the drone had dropped below the treeline, and they made the avoidance longer.
- **Perception:** the sky mask assumes level flight and a forward camera; targets below the horizon
  are not searched; 2–4 px birds can be missed; the data comes mostly from one dataset (Sweden,
  daylight).
- **System:** the message contract is a v1 draft; one camera, one threat at a time.

## Build it yourself

Everything is in the two repositories, step by step with expected output (`board/README.md`,
`mcu/README.md` and, in Turkish, `docs/yayin.md` § 12):

1. **Board, Linux side:** clone gozcu-model, `bash board/setup.sh`, download the model from the
   `v1-model` release.
2. **Camera:** stream a camera from the laptop as 10 fps MJPEG with ffmpeg (exact command in the
   repo); `board/perception.py --out -` prints one JSON line per frame.
3. **Board, MCU side:** open our App Lab app (`edeler_gozcu_app_lab_v1.zip`) or copy `mcu/sketch/` and
   `mcu/` into a new app; add the **MAVLink** (Oleg Kalachev, 2.0.36) and **Arduino_RouterBridge**
   libraries. `board/bridge_out.py --check` confirms Bridge.
4. **Ground station and simulation:** `./start.sh` in gozcu-gcs, ArduPlane SITL, mavlink-router with
   the MCU's UART endpoint. When the MCU resets, Zephyr's boot message also comes out of Serial1;
   mavlink-router skips those bytes and resynchronises on the next MAVLink frame.
5. **Avoidance without a camera:** `board/bridge_out.py --fake-threat 12 --from right|left|above|below`.

mavlink-router ties the three ends together; the MCU gets only the messages it needs:

```ini
[TcpEndpoint sitl]
Address = 127.0.0.1
Port = 5762

[UdpEndpoint gcs]
Mode = Normal
Address = 127.0.0.1
Port = 14551

[UartEndpoint mcu]
Device = /dev/ttyUSB0
Baud = 115200
AllowMsgIdOut = 0,30,33,74,76,77
```

The ground station then starts with `./start.sh --conn udpin:127.0.0.1:14551`. To see a video turn the
simulated aircraft without a board, follow *The whole chain on one computer* in `mcu/README.md`.

## Code

- <https://github.com/EmirAkay-007/gozcu-gcs> (MIT): ground station, MCU code (`mcu/`), SITL tools,
  this write-up.
- <https://github.com/EmirAkay-007/gozcu-model> (AGPL-3.0, because Ultralytics is): perception,
  training and evaluation, the board application.
- App Lab app: `edeler_gozcu_app_lab_v1.zip`.

## Credits and licences

- **Data:** Halmstad drone-detection dataset, F. Svanström, F. Alonso-Fernandez, C. Englund,
  "A dataset for multi-sensor drone detection", *Data in Brief* 39 (2021) 107521; F. Svanström,
  "Drone Detection and Classification using Machine Learning and Sensor Fusion", MSc thesis, Halmstad
  University, 2020. CC0 1.0. The 49 clips the paper says come from a third-party YouTube channel were
  left out of training. The demo clip `V_DRONE_001` is from this dataset.
- **Software:** Ultralytics (training), LiteRT, OpenCV, NumPy, Pillow, msgpack, arduino-router,
  Arduino_RouterBridge, the Arduino Zephyr core, the MAVLink C library, pymavlink, mavlink-router,
  ArduPilot SITL and MAVProxy, ffmpeg, FastAPI, Leaflet and OpenStreetMap. Licences and how each is
  used: `THIRD_PARTY_NOTICES.md` and, in Turkish, `docs/yayin.md` § 13.
- **Thanks** to Robotistan for organising the competition, to Arduino for the board, to the dataset
  authors, and to the ArduPilot, Gazebo and MAVLink communities.

## Team and work attribution

- **Hüseyin Emir Akay** ([EmirAkay-007](https://github.com/EmirAkay-007)), Atatürk University,
  Computer Engineering: ground station, perception and model, MCU library and main sketch,
  simulation and the encounter campaign.
- **Ömer Mahfuz Eren** ([maRhfzN](https://github.com/maRhfzN)): board set-up and wiring, loading the
  sketch with App Lab, measurements and recordings on the board.
