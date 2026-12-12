"""The encounter campaign: flies Gözcü's avoidance against virtual intruders in SITL and
writes down, for each encounter, when the intruder was seen, when Gözcü proposed, what
the MCU did and how close the two came.

It takes the MCU's place on the autopilot's link (as fake_gozcu.py --fly does) and runs
the MCU's logic in AUTO mode, from tools/avoid.py: a closing track at τ <= AVOID_TAU_S
-> choose() -> refuse() -> DO_REPOSITION -> Avoidance -> DO_SET_MODE back. The tracks come
from tools/encounter_geom.py: a virtual intruder on a straight line, seen through a virtual
camera with the perception pipeline's limits. So this measures the decision and avoidance
chain in a real autopilot, not the perception (see encounter_geom.py).

It uploads a racetrack (two LEG_M long legs at ALT_M) and, once the aircraft flies
straight along a leg with enough of it ahead, starts an encounter: kinds head-on,
crossing, overtaking, each against a light aircraft, a large drone and a small drone, in
turn. The clock is SITL's own (time_boot_ms), so --speedup in SITL just makes it faster.

    # a bare SITL (5760 for this tool's setup is fine too), e.g. at 8x:
    build/sitl/bin/arduplane --model plane --speedup 8 --defaults Tools/autotest/models/plane.parm \
        --home 39.904,41.235,1850,353 -I0 &
    .venv/bin/python -E tools/encounters.py --conn tcp:127.0.0.1:5760 --count 54

Writes results/encounters_<time>.csv and prints a summary by kind and intruder.
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import random
import statistics
import sys
import time
from dataclasses import dataclass, field

import avoid  # tools/avoid.py
from encounter_geom import (
    INTRUDERS,
    KINDS,
    MIN_GROWTH,
    Own,
    Perception,
    cpa,
    geo,
    local,
    make_intruder,
)
from pymavlink import mavutil

mavlink = mavutil.mavlink

PLANE_AUTO, PLANE_GUIDED = 10, 15
ALT_M = 100.0
LEG_M = 8000.0
LEG_GAP_M = 800.0
AVOID_TAU_S = 10.0  # as fake_gozcu.py: propose at τ <= 10 s
T_CPA_S = 45.0  # an encounter is set up to meet this long after it starts
AFTER_S = 15.0  # it is over this long after the planned meeting (and the avoidance)
SETTLE_S = 8.0  # straight and level this long before an encounter starts
ACK_WAIT_S = 1.0
SENDS = 3
NMAC_H_M, NMAC_V_M = 152.4, 30.5  # near mid-air collision: 500 ft and 100 ft
STREAMS = {
    mavlink.MAVLINK_MSG_ID_GLOBAL_POSITION_INT: 10,
    mavlink.MAVLINK_MSG_ID_ATTITUDE: 10,
    mavlink.MAVLINK_MSG_ID_VFR_HUD: 5,
}


def schedule(count: int) -> list[tuple[str, str]]:
    """(kind, intruder) for each encounter: every pair in turn, so any 9 in a row cover all."""
    pairs = [(kind, name) for name in INTRUDERS for kind in KINDS]
    return [pairs[i % len(pairs)] for i in range(count)]


def closest_between(dp0, dp1, dt: float) -> tuple[float, tuple[float, float, float]]:
    """The closest point of the relative position on a step from dp0 to dp1: (distance, dp)."""
    dv = tuple((b - a) / dt for a, b in zip(dp0, dp1, strict=True))
    t, _ = cpa(dp0, dv)
    t = min(t, dt)
    p = tuple(a + v * t for a, v in zip(dp0, dv, strict=True))
    return math.dist(p, (0.0, 0.0, 0.0)), p


def straight_on_leg(own: Own, legs: list[tuple[float, float]], need_m: float) -> bool:
    """Flying along one of the long legs (north or south), level, with need_m of it ahead."""
    if abs(own.roll) > 5.0 or own.speed < 10.0:
        return False
    course = math.degrees(math.atan2(own.ve, own.vn)) % 360
    north_end, south_end = legs
    if min(course, 360 - course) < 10.0:
        return north_end[1] - own.n >= need_m
    if abs(course - 180.0) < 10.0:
        return own.n - south_end[1] >= need_m
    return False


@dataclass
class Result:
    index: int
    kind: str
    intruder: str
    planned_miss_m: float
    seen_before_cpa_s: float | None = None
    tau_before_cpa_s: float | None = None
    proposed_before_cpa_s: float | None = None
    manoeuvre: str = ""
    refused: int = 0
    min_dist_m: float = math.inf
    min_h_m: float = math.inf
    min_v_m: float = math.inf
    ended: str = ""
    back_in_auto: bool = False
    flown: bool = False  # the avoidance was flown (not with --no-avoid)
    ended_before_cpa_s: float | None = None  # when the avoidance gave the aircraft back
    max_off_route_m: float = 0.0  # how far it went off the line it was flying

    @property
    def outcome(self) -> str:
        if self.refused:
            return f"refused ({self.refused})"
        if self.proposed_before_cpa_s is not None:
            return "avoided" if self.flown else "proposed, not flown"
        if self.seen_before_cpa_s is None:
            return "not seen"
        return "no tau in time"

    @property
    def nmac(self) -> bool:
        return self.min_h_m < NMAC_H_M and self.min_v_m < NMAC_V_M


@dataclass
class Link:
    """The autopilot, as the MCU hears it."""

    m: mavutil.mavfile
    home: tuple[float, float] | None = None
    t: float = 0.0  # SITL time, s
    own: Own | None = None
    vehicle: avoid.Vehicle | None = None
    _gpi = None
    _att = None
    _vfr = None
    _mode: int = -1
    pending: tuple | None = None  # (what, sent at, command, args, tries)
    acks: list = field(default_factory=list)

    def poll(self, timeout: float = 1.0) -> bool:
        """Read one message; True when a new GLOBAL_POSITION_INT made a new state."""
        msg = self.m.recv_match(blocking=True, timeout=timeout)
        if msg is None or msg.get_srcComponent() != 1:
            return False
        kind = msg.get_type()
        if kind == "HEARTBEAT" and msg.type != mavlink.MAV_TYPE_GCS:
            self._mode = msg.custom_mode
        elif kind == "ATTITUDE":
            self._att = msg
        elif kind == "VFR_HUD":
            self._vfr = msg
        elif kind == "COMMAND_ACK" and self.pending is not None and msg.command == self.pending[2]:
            self.acks.append((self.pending[0], msg.result))
            self.pending = None
        elif kind == "GLOBAL_POSITION_INT":
            self._gpi = msg
            self.t = msg.time_boot_ms / 1000.0
            return self._update()
        return False

    def _update(self) -> bool:
        g, a, v = self._gpi, self._att, self._vfr
        if self.home is None or a is None or v is None or self._mode < 0:
            return False
        lat, lon = g.lat / 1e7, g.lon / 1e7
        e, n = local(lat, lon, *self.home)
        roll, pitch, yaw = (math.degrees(x) for x in (a.roll, a.pitch, a.yaw))
        self.own = Own(
            e,
            n,
            g.relative_alt / 1000.0,
            g.vy / 100.0,
            g.vx / 100.0,
            -g.vz / 100.0,
            roll,
            pitch,
            yaw % 360,
        )
        heading = g.hdg / 100.0 if g.hdg != 65535 else yaw % 360
        self.vehicle = avoid.Vehicle(
            lat, lon, self.own.u, heading, v.airspeed, roll, pitch, self._mode
        )
        return True

    def send(self, what: str, command: int, args: list[float], tries: int = 0) -> None:
        if command == mavlink.MAV_CMD_DO_REPOSITION:
            lat, lon, alt = args
            self.m.mav.command_int_send(
                self.m.target_system,
                1,
                mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
                command,
                0,
                0,
                -1.0,
                mavlink.MAV_DO_REPOSITION_FLAGS_CHANGE_MODE,
                avoid.LOITER_RADIUS_M,
                float("nan"),
                int(lat * 1e7),
                int(lon * 1e7),
                alt,
            )
        else:
            self.m.mav.command_long_send(
                self.m.target_system, 1, command, tries, *args, *[0.0] * (7 - len(args))
            )
        self.pending = (what, self.t, command, args, tries)

    def resend(self) -> None:
        if self.pending is None or self.t - self.pending[1] < ACK_WAIT_S:
            return
        what, _, command, args, tries = self.pending
        if tries + 1 >= SENDS:
            self.acks.append((what, None))
            self.pending = None
        else:
            self.send(what, command, args, tries + 1)


# --- setting up SITL -------------------------------------------------------------------------


def command(link: Link, cmd: int, *params: float, timeout: float = 30.0) -> int | None:
    link.m.mav.command_long_send(
        link.m.target_system, 1, cmd, 0, *params, *[0.0] * (7 - len(params))
    )
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        msg = link.m.recv_match(type="COMMAND_ACK", blocking=True, timeout=1)
        if msg is not None and msg.command == cmd:
            return msg.result
    return None


def racetrack(home: tuple[float, float]) -> tuple[list, list[tuple[float, float]]]:
    """Mission items after home, and the (east, north) ends of the two long legs."""
    north = (0.0, LEG_M)
    south = (LEG_GAP_M, -0.0)
    corners = [(0.0, 0.0), north, (LEG_GAP_M, LEG_M), south]
    items = [(mavlink.MAV_CMD_NAV_TAKEOFF, [15, 0, 0, 0], 0.0, 0.0, 60.0)]
    for e, n in corners:
        lat, lon = geo(e, n, *home)
        items.append((mavlink.MAV_CMD_NAV_WAYPOINT, [0, 0, 0, 0], lat, lon, ALT_M))
    items.append((mavlink.MAV_CMD_DO_JUMP, [2, -1, 0, 0], 0.0, 0.0, 0.0))
    return items, [north, south]


def upload(link: Link, items: list) -> None:
    m = link.m
    lat, lon = link.home
    items = [(mavlink.MAV_CMD_NAV_WAYPOINT, [0, 0, 0, 0], lat, lon, 0.0), *items]
    m.mav.mission_count_send(m.target_system, 1, len(items))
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
            return
        cmd, params, ilat, ilon, alt = items[msg.seq]
        frame = (
            mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT if msg.seq else mavlink.MAV_FRAME_GLOBAL_INT
        )
        m.mav.mission_item_int_send(
            m.target_system,
            1,
            msg.seq,
            frame,
            cmd,
            0,
            1,
            *params,
            int(ilat * 1e7),
            int(ilon * 1e7),
            alt,
        )


def set_up(link: Link) -> list[tuple[float, float]]:
    """Home, streams, the racetrack, AUTO and armed; returns the long legs' ends."""
    m = link.m
    m.wait_heartbeat(timeout=60)
    for msg_id, hz in STREAMS.items():
        command(link, mavlink.MAV_CMD_SET_MESSAGE_INTERVAL, msg_id, 1e6 / hz, timeout=5)
    print("waiting for home ...", flush=True)
    while link.home is None:
        m.mav.command_long_send(
            m.target_system,
            1,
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
        msg = m.recv_match(type="HOME_POSITION", blocking=True, timeout=2)
        if msg is not None and msg.latitude != 0:
            link.home = (msg.latitude / 1e7, msg.longitude / 1e7)
    items, legs = racetrack(link.home)
    upload(link, items)
    print(f"home {link.home[0]:.6f}, {link.home[1]:.6f}; racetrack uploaded", flush=True)
    command(
        link, mavlink.MAV_CMD_DO_SET_MODE, mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, PLANE_AUTO
    )
    while command(link, mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 1, timeout=5) != 0:
        time.sleep(2)
    print("armed, AUTO", flush=True)
    return legs


# --- one encounter ----------------------------------------------------------------------------


def wait_for_straight(link: Link, legs, need_m: float) -> None:
    since = None
    while True:
        if not link.poll():
            continue
        ok = (
            link.vehicle.mode == PLANE_AUTO
            and abs(link.own.u - ALT_M) < 10.0
            and straight_on_leg(link.own, legs, need_m)
        )
        since = (since or link.t) if ok else None
        if since is not None and link.t - since >= SETTLE_S:
            return


def fly_encounter(
    link: Link,
    index: int,
    kind: str,
    name: str,
    rng: random.Random,
    avoiding: bool,
    log,
    min_growth: float = MIN_GROWTH,
) -> Result:
    own0 = link.own
    t0 = link.t
    intruder = make_intruder(kind, name, own0, t0, rng, t_cpa=T_CPA_S)
    dp0, dv0 = (
        (intruder.e0 - own0.e, intruder.n0 - own0.n, intruder.u0 - own0.u),
        (intruder.ve - own0.ve, intruder.vn - own0.vn, intruder.vu - own0.vu),
    )
    _, planned = cpa(dp0, dv0)
    r = Result(index, kind, name, planned)
    t_meet = t0 + T_CPA_S
    perception = Perception(seed=index, min_growth=min_growth)
    avoidance = None
    proposed = False
    prev = None
    log(f"#{index} {kind} {name}: planned miss {planned:.0f} m in {T_CPA_S:.0f} s")
    while True:
        link.resend()
        if not link.poll():
            continue
        t, own = link.t, link.own
        e, n, u = intruder.at(t)
        dp = (e - own.e, n - own.n, u - own.u)
        if prev is not None and t > prev[0]:
            d, p = closest_between(prev[1], dp, t - prev[0])
            if d < r.min_dist_m:
                r.min_dist_m, r.min_h_m, r.min_v_m = d, math.hypot(p[0], p[1]), abs(p[2])
        prev = (t, dp)
        off = abs((own.e - own0.e) * own0.vn - (own.n - own0.n) * own0.ve) / max(own0.speed, 1e-6)
        r.max_off_route_m = max(r.max_off_route_m, off)
        tracks = perception.tracks(own, intruder, t)
        if tracks and r.seen_before_cpa_s is None:
            r.seen_before_cpa_s = t_meet - t
        closing = [tr for tr in tracks if tr["TAU"] > 0]
        if closing and r.tau_before_cpa_s is None:
            r.tau_before_cpa_s = t_meet - t
        if not proposed and closing and closing[0]["TAU"] <= AVOID_TAU_S:
            proposed = True
            r.proposed_before_cpa_s = t_meet - t
            manoeuvre = avoid.choose(closing[0]["AZ"], closing[0]["EL"])
            r.manoeuvre = avoid.NAMES[manoeuvre]
            r.refused = avoid.refuse(manoeuvre, link.vehicle, True)
            if avoiding and not r.refused:
                r.flown = True
                avoidance = avoid.Avoidance(manoeuvre, link.vehicle, PLANE_GUIDED, t)
                link.send(
                    f"DO_REPOSITION {r.manoeuvre}",
                    mavlink.MAV_CMD_DO_REPOSITION,
                    list(avoidance.target),
                )
            log(
                f"#{index} proposal at τ {closing[0]['TAU']:.1f} s: {r.manoeuvre}"
                + (f", refused ({r.refused})" if r.refused else "")
            )
        if avoidance is not None:
            tau = closing[0]["TAU"] if closing else -1.0
            ended = avoidance.update(bool(closing), tau, link.vehicle.mode, t)
            if ended:
                r.ended = ended
                r.ended_before_cpa_s = t_meet - t
                if ended in ("clear", "timeout"):
                    link.send(
                        "DO_SET_MODE AUTO",
                        mavlink.MAV_CMD_DO_SET_MODE,
                        [mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, avoidance.previous_mode],
                    )
                avoidance = None
        if t >= t_meet + AFTER_S and avoidance is None and link.pending is None:
            r.back_in_auto = link.vehicle.mode == PLANE_AUTO
            if not r.back_in_auto and avoiding:  # make sure the next one starts from AUTO
                command(
                    link,
                    mavlink.MAV_CMD_DO_SET_MODE,
                    mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
                    PLANE_AUTO,
                    timeout=5,
                )
            log(
                f"#{index} {r.outcome}: closest {r.min_dist_m:.0f} m "
                f"(h {r.min_h_m:.0f}, v {r.min_v_m:.0f}){' NMAC' if r.nmac else ''}"
            )
            return r


# --- the summary ------------------------------------------------------------------------------

FIELDS = [
    "index",
    "kind",
    "intruder",
    "planned_miss_m",
    "seen_before_cpa_s",
    "tau_before_cpa_s",
    "proposed_before_cpa_s",
    "manoeuvre",
    "refused",
    "outcome",
    "min_dist_m",
    "min_h_m",
    "min_v_m",
    "nmac",
    "ended",
    "back_in_auto",
    "flown",
    "ended_before_cpa_s",
    "max_off_route_m",
]


def row(r: Result) -> dict:
    out = {}
    for f in FIELDS:
        v = getattr(r, f)
        out[f] = round(v, 1) if isinstance(v, float) else v
    return out


def summary(results: list[Result]) -> list[str]:
    def med(v):
        v = [x for x in v if x is not None]
        return f"{statistics.median(v):.0f}" if v else "-"

    lines = [
        "medians; planned m: how close they would pass flying straight on (no avoidance)",
        f"{'kind':10s} {'intruder':15s} {'n':>3s} {'proposed':>8s} {'not seen':>9s} "
        f"{'no tau':>7s} {'refused':>8s} {'NMAC':>5s} {'planned m':>10s} {'closest m':>10s} "
        f"{'proposal s before':>18s} {'off route m':>12s} {'back s before':>14s}",
    ]
    groups = [(k, n) for n in INTRUDERS for k in KINDS]
    for kind, name in [*groups, ("all", "all")]:
        rs = [
            r
            for r in results
            if (kind == "all" or r.kind == kind) and (name == "all" or r.intruder == name)
        ]
        if not rs:
            continue
        c = [r.outcome for r in rs]
        proposed = sum(r.proposed_before_cpa_s is not None for r in rs)
        lines.append(
            f"{kind:10s} {name:15s} {len(rs):3d} {proposed:8d} "
            f"{c.count('not seen'):9d} "
            f"{c.count('no tau in time'):7d} {sum(o.startswith('refused') for o in c):8d} "
            f"{sum(r.nmac for r in rs):5d} {med([r.planned_miss_m for r in rs]):>10s} "
            f"{med([r.min_dist_m for r in rs]):>10s} "
            f"{med([r.proposed_before_cpa_s for r in rs]):>18s} "
            f"{med([r.max_off_route_m for r in rs if r.flown]):>12s} "
            f"{med([r.ended_before_cpa_s for r in rs if r.flown]):>14s}"
        )
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--conn", default="tcp:127.0.0.1:5763", help="the MCU's port on the autopilot")
    ap.add_argument("--count", type=int, default=54)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument(
        "--no-avoid", action="store_true", help="only watch: how close they come anyway"
    )
    ap.add_argument(
        "--turn-deg", type=float, default=avoid.TURN_DEG, help="trial: how far a turn turns"
    )
    ap.add_argument(
        "--clear-hold",
        type=float,
        default=avoid.CLEAR_HOLD_S,
        help="trial: seconds of no threat before the aircraft is given back",
    )
    ap.add_argument(
        "--min-growth",
        type=float,
        default=MIN_GROWTH,
        help="trial: the pipeline's τ growth rule (gozcu-model Tracker.min_growth)",
    )
    ap.add_argument("--out", default="results")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    avoid.TURN_DEG, avoid.CLEAR_HOLD_S = a.turn_deg, a.clear_hold
    path = os.path.join(
        a.out,
        time.strftime("encounters_%Y%m%d_%H%M%S") + ("_noavoid" if a.no_avoid else "") + ".csv",
    )
    m = mavutil.mavlink_connection(a.conn, source_system=1, source_component=191)
    link = Link(m)
    legs = set_up(link)
    rng = random.Random(a.seed)
    results = []

    def log(text: str) -> None:
        print(f"[{link.t:8.1f}] {text}", flush=True)

    need = (T_CPA_S + AFTER_S + 10.0) * 22.0
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for i, (kind, name) in enumerate(schedule(a.count), 1):
            wait_for_straight(link, legs, need)
            r = fly_encounter(link, i, kind, name, rng, not a.no_avoid, log, a.min_growth)
            results.append(r)
            w.writerow(row(r))
            f.flush()
    lines = [
        f"turn {a.turn_deg:g} deg, given back {a.clear_hold:g} s after the threat has passed, "
        f"τ growth rule {a.min_growth:g}",
        *summary(results),
    ]
    print("\n" + "\n".join(lines))
    with open(path.replace(".csv", "_summary.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\n{path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
