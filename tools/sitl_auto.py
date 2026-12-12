"""Get an ArduPlane SITL airborne in AUTO, to try fake_gozcu.py --fly against.

Uploads a square of four waypoints 2000 m around home at 100 m (with a takeoff first and
a jump back to the first corner, so it circles for ever), arms and switches to AUTO, then
prints the mode, altitude, heading and airspeed once a second until stopped. The sides are
long because in its corners SITL's plane banks past 45°, where the MCU refuses every
manoeuvre as outside the flight envelope: with 600 m sides it was banked past 45° for 13 % of
the time, with 2000 m for 4 % (ArduPlane 4.7.3 SITL, 12 Dec).

    .venv/bin/python -E tools/sitl_auto.py
    .venv/bin/python -E tools/sitl_auto.py --alt 60    # lower, e.g. to see a descent refused

Run again while flying, it replaces the mission and the aircraft goes on at the new altitude:
the measurement day uses --alt 60 to have the MCU refuse a descent (60 m - 40 m is below its
30 m minimum), then the default again.

For SITL only: it arms with the arming checks as they are and needs nothing else.
"""

from __future__ import annotations

import argparse
import math
import sys
import time

from pymavlink import mavutil

mavlink = mavutil.mavlink
MODES = {0: "MANUAL", 5: "FBWA", 10: "AUTO", 11: "RTL", 12: "LOITER", 15: "GUIDED"}
ALT = 100.0
SIDE = 2000.0


def offset(lat: float, lon: float, north: float, east: float) -> tuple[float, float]:
    return (
        lat + math.degrees(north / 6371000.0),
        lon + math.degrees(east / (6371000.0 * math.cos(math.radians(lat)))),
    )


def mission(
    lat: float, lon: float, alt: float = ALT
) -> list[tuple[int, list[float], float, float, float]]:
    """(command, param1-4, lat, lon, alt) for each item after home."""
    items = [(mavlink.MAV_CMD_NAV_TAKEOFF, [15, 0, 0, 0], 0.0, 0.0, 60.0)]
    for north, east in ((SIDE, 0), (SIDE, SIDE), (0, SIDE), (0, 0)):
        wlat, wlon = offset(lat, lon, north, east)
        items.append((mavlink.MAV_CMD_NAV_WAYPOINT, [0, 0, 0, 0], wlat, wlon, alt))
    items.append(
        (mavlink.MAV_CMD_DO_JUMP, [2, -1, 0, 0], 0.0, 0.0, 0.0)
    )  # back to the first corner
    return items


def upload(m: mavutil.mavfile, lat: float, lon: float, alt: float = ALT) -> None:
    items = [(mavlink.MAV_CMD_NAV_WAYPOINT, [0, 0, 0, 0], lat, lon, 0.0)] + mission(
        lat, lon, alt
    )  # 0 is home
    m.mav.mission_count_send(m.target_system, m.target_component, len(items))
    while True:
        msg = m.recv_match(
            type=["MISSION_REQUEST", "MISSION_REQUEST_INT", "MISSION_ACK"],
            blocking=True,
            timeout=10,
        )
        if msg is None:
            sys.exit("no answer to the mission upload")
        if msg.get_type() == "MISSION_ACK":
            if msg.type != mavlink.MAV_MISSION_ACCEPTED:
                sys.exit(f"mission refused: {msg.type}")
            print(f"mission: {len(items) - 1} items")
            return
        command, params, ilat, ilon, alt = items[msg.seq]
        frame = (
            mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT if msg.seq else mavlink.MAV_FRAME_GLOBAL_INT
        )
        m.mav.mission_item_int_send(
            m.target_system,
            m.target_component,
            msg.seq,
            frame,
            command,
            0,
            1,
            *params,
            int(ilat * 1e7),
            int(ilon * 1e7),
            alt,
        )


def command(m: mavutil.mavfile, cmd: int, *params: float) -> int:
    for _ in range(5):
        m.mav.command_long_send(
            m.target_system, m.target_component, cmd, 0, *params, *[0.0] * (7 - len(params))
        )
        ack = m.recv_match(type="COMMAND_ACK", blocking=True, timeout=2)
        if ack is not None and ack.command == cmd:
            return ack.result
    return -1


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--conn",
        default="udpin:127.0.0.1:14551",
        help="MAVProxy's second output in sim/start_sim.sh; tcp:127.0.0.1:5760 for a bare SITL",
    )
    parser.add_argument(
        "--alt",
        type=float,
        default=ALT,
        help=f"altitude of the square above home, m (default {ALT:.0f}; 40 to 300)",
    )
    args = parser.parse_args()
    if not 40.0 <= args.alt <= 300.0:
        parser.error("--alt must be between 40 and 300 m")
    m = mavutil.mavlink_connection(args.conn, source_system=250, source_component=190)
    m.wait_heartbeat(timeout=30)
    print(f"autopilot {m.target_system}/{m.target_component}")
    for msg_id, hz in (
        (mavlink.MAVLINK_MSG_ID_GLOBAL_POSITION_INT, 2),
        (mavlink.MAVLINK_MSG_ID_VFR_HUD, 2),
    ):
        command(m, mavlink.MAV_CMD_SET_MESSAGE_INTERVAL, msg_id, 1e6 / hz)
    print("waiting for home (GPS fix and EKF) ...")
    while True:  # home is set once the autopilot has a position it trusts
        m.mav.command_long_send(
            m.target_system,
            m.target_component,
            mavlink.MAV_CMD_REQUEST_MESSAGE,
            0,
            mavlink.MAVLINK_MSG_ID_HOME_POSITION,
            0,
            0,
            0,
            0,
            0,
            0,
        )
        home = m.recv_match(type="HOME_POSITION", blocking=True, timeout=2)
        if home is not None and home.latitude != 0:
            break
        time.sleep(1)
    lat, lon = home.latitude / 1e7, home.longitude / 1e7
    print(f"home {lat:.6f}, {lon:.6f}")
    upload(m, lat, lon, args.alt)
    command(m, mavlink.MAV_CMD_DO_SET_MODE, mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, 10)  # AUTO
    while True:  # arming is refused until the EKF has settled
        if command(m, mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 1) == mavlink.MAV_RESULT_ACCEPTED:
            break
        time.sleep(2)
    print("armed, AUTO")
    vfr = None
    mode = "?"
    last = 0.0
    while True:
        msg = m.recv_match(
            type=["HEARTBEAT", "GLOBAL_POSITION_INT", "VFR_HUD", "STATUSTEXT"],
            blocking=True,
            timeout=5,
        )
        if msg is None:
            continue
        kind = msg.get_type()
        if kind == "VFR_HUD":
            vfr = msg
        elif kind == "HEARTBEAT" and msg.get_srcComponent() == 1:
            mode = MODES.get(msg.custom_mode, msg.custom_mode)
        elif kind == "STATUSTEXT":
            print(
                time.strftime("%H:%M:%S"),
                f"[{msg.get_srcSystem()}/{msg.get_srcComponent()}]",
                msg.text,
                flush=True,
            )
        elif kind == "GLOBAL_POSITION_INT" and vfr is not None and time.monotonic() - last >= 1.0:
            last = time.monotonic()
            print(
                time.strftime("%H:%M:%S"),
                f"{mode:<6} alt {msg.relative_alt / 1000:5.0f} m  "
                f"hdg {msg.hdg / 100:3.0f}  airspeed {vfr.airspeed:4.1f}",
                flush=True,
            )


if __name__ == "__main__":
    main()
