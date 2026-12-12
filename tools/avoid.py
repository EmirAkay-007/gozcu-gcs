"""Gözcü's avoidance as the MCU is to run it: which manoeuvre, whether the flight envelope
allows it, where to send the aircraft, and when to give it back.

Pure arithmetic and one small state machine, no I/O, so that it can be checked here
and ported to the MCU line by line. tools/fake_gozcu.py --fly drives SITL with it.

The command is the one SihaInterface's "fly here" and kamikaze already fly in SITL:
MAV_CMD_DO_REPOSITION as COMMAND_INT, with MAV_DO_REPOSITION_FLAGS_CHANGE_MODE so that
the autopilot goes to GUIDED even if a separate mode change were lost. It is sent once
(again only if no COMMAND_ACK comes): every DO_REPOSITION makes ArduPlane lay its path
afresh from where the aircraft is.

Choosing the manoeuvre, from the most threatening track's angles (contract 3.4: AZ is
positive to the right of the optical axis, EL positive above it):
  - mostly above or below (|EL| clearly larger than |AZ|): descend from a target above,
    climb from one below;
  - nearly head-on (|AZ| within HEAD_ON_DEG): turn right, as aircraft meeting head-on do;
  - otherwise turn away: right from a target on the left, left from one on the right.

Where to: a point LEAD_M ahead, TURN_DEG off the heading for a turn, or straight ahead
DALT_M higher or lower. At about 18 m/s, 400 m is some 22 s of flight; GUIDED starts
turning towards the point at once.

Giving the aircraft back, through one exit only: CLEAR_HOLD_S after the threat has
passed, or MAX_S after the start, whichever is first, the autopilot is put back in the
mode it was in (AUTO resumes its mission). The threat has passed once no track is
closing AND the last τ seen has run out: the turn soon takes the intruder out of the
camera's view, long before it has gone by, and giving the aircraft back then turned it
into the intruder's path again (the encounter campaign, 12 Dec: back ~7 s before the
closest point, never clear of a near miss; waiting for τ: back 1-2 s after it, a head-on
light aircraft passing at ~260 m instead of ~125 m). If the pilot changes the mode
meanwhile, the avoidance ends at once and the mode is left as the pilot set it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# G_MNVR and G_WHY, as docs/message_contract.md defines them
NONE, CLIMB, DESCEND, LEFT, RIGHT = 0, 1, 2, 3, 4
WHY_NONE, WHY_ENVELOPE, WHY_MIN_ALT, WHY_SPEED, WHY_INHIBIT = 0, 1, 2, 3, 4
NAMES = {CLIMB: "climb", DESCEND: "descend", LEFT: "turn left", RIGHT: "turn right"}

HEAD_ON_DEG = 5.0
VERTICAL_MARGIN_DEG = 3.0  # |EL| must beat |AZ| by this much to choose a vertical move
TURN_DEG = 60.0
LEAD_M = 400.0
DALT_M = 40.0
LOITER_RADIUS_M = 80.0  # where GUIDED circles if it reaches the point
MIN_ALT_M = 30.0  # above home: never send the aircraft lower
MIN_CLIMB_AIRSPEED = 12.0  # m/s: below this a climb could stall it
MAX_ROLL_DEG = 45.0
MAX_PITCH_DEG = 25.0
CLEAR_HOLD_S = 1.0  # after the threat has passed
MAX_S = 20.0
EARTH_R = 6371000.0


@dataclass
class Vehicle:
    """What the MCU knows of the aircraft, from the autopilot's messages."""

    lat: float  # degrees (GLOBAL_POSITION_INT)
    lon: float
    rel_alt: float  # m above home (GLOBAL_POSITION_INT.relative_alt)
    heading: float  # degrees, 0 north, clockwise (GLOBAL_POSITION_INT.hdg)
    airspeed: float  # m/s (VFR_HUD)
    roll: float  # degrees (ATTITUDE)
    pitch: float
    mode: int  # the autopilot's custom_mode (HEARTBEAT)


def choose(az: float, el: float) -> int:
    if abs(el) > abs(az) + VERTICAL_MARGIN_DEG and abs(el) > HEAD_ON_DEG:
        return DESCEND if el > 0 else CLIMB
    if abs(az) <= HEAD_ON_DEG:
        return RIGHT
    return RIGHT if az < 0 else LEFT


def refuse(manoeuvre: int, v: Vehicle, armed_switch: bool) -> int:
    """G_WHY for a manoeuvre the MCU must not fly, WHY_NONE if it may."""
    if not armed_switch:
        return WHY_INHIBIT
    if abs(v.roll) > MAX_ROLL_DEG or abs(v.pitch) > MAX_PITCH_DEG:
        return WHY_ENVELOPE
    if manoeuvre == DESCEND and v.rel_alt - DALT_M < MIN_ALT_M:
        return WHY_MIN_ALT
    if manoeuvre == CLIMB and v.airspeed < MIN_CLIMB_AIRSPEED:
        return WHY_SPEED
    return WHY_NONE


def destination(manoeuvre: int, v: Vehicle) -> tuple[float, float, float]:
    """(lat, lon, alt above home) to send the aircraft to."""
    bearing, alt = v.heading, v.rel_alt
    if manoeuvre == RIGHT:
        bearing += TURN_DEG
    elif manoeuvre == LEFT:
        bearing -= TURN_DEG
    elif manoeuvre == CLIMB:
        alt += DALT_M
    elif manoeuvre == DESCEND:
        alt -= DALT_M
    b = math.radians(bearing)
    dlat = LEAD_M * math.cos(b) / EARTH_R
    dlon = LEAD_M * math.sin(b) / (EARTH_R * math.cos(math.radians(v.lat)))
    return v.lat + math.degrees(dlat), v.lon + math.degrees(dlon), max(alt, MIN_ALT_M)


class Avoidance:
    """One avoidance: started once, then update() every step until it says it is over.

    update() returns None while it goes on, or how it ended: "clear" (threat passed),
    "timeout" (MAX_S), "pilot" (the mode was changed by someone else). After "clear"
    and "timeout" the caller puts the autopilot back in previous_mode; after "pilot"
    it leaves the mode alone.
    """

    def __init__(self, manoeuvre: int, v: Vehicle, guided_mode: int, now: float):
        self.manoeuvre = manoeuvre
        self.previous_mode = v.mode
        self.guided_mode = guided_mode
        self.started = now
        self.last_threat = now
        self.passes_at = now  # when the closing track is due to have gone by (last τ)
        self.target = destination(manoeuvre, v)
        self._in_guided = False

    def update(self, threat: bool, tau: float, mode: int, now: float) -> str | None:
        """threat: a track is closing now (Tk_TAU > 0); tau: its Tk_TAU, s (<= 0: none)."""
        if threat:
            self.last_threat = now
            if tau > 0:
                self.passes_at = now + tau
        if mode == self.guided_mode:
            self._in_guided = True
        elif self._in_guided:
            return "pilot"  # it was in GUIDED and someone took it out
        if now - max(self.last_threat, self.passes_at) >= CLEAR_HOLD_S:
            return "clear"
        if now - self.started >= MAX_S:
            return "timeout"
        return None
