"""tools/avoid.py: the avoidance the MCU is to fly."""

import math

import avoid
from avoid import CLIMB, DESCEND, LEFT, RIGHT, Avoidance, Vehicle

GUIDED, AUTO = 15, 10


def vehicle(**changes: float) -> Vehicle:
    v = Vehicle(
        lat=-35.36,
        lon=149.16,
        rel_alt=100.0,
        heading=90.0,
        airspeed=20.0,
        roll=5.0,
        pitch=2.0,
        mode=AUTO,
    )
    for name, value in changes.items():
        setattr(v, name, value)
    return v


def test_turns_away_from_the_side_the_target_is_on():
    assert avoid.choose(-20.0, 0.0) == RIGHT
    assert avoid.choose(20.0, 0.0) == LEFT


def test_turns_right_from_a_target_straight_ahead():
    assert avoid.choose(0.0, 0.0) == RIGHT
    assert avoid.choose(-3.0, 1.0) == RIGHT
    assert avoid.choose(3.0, 1.0) == RIGHT


def test_moves_vertically_only_when_the_target_is_clearly_above_or_below():
    assert avoid.choose(2.0, 15.0) == DESCEND
    assert avoid.choose(-1.0, -12.0) == CLIMB
    assert avoid.choose(10.0, 12.0) == LEFT  # EL not clearly larger


def test_refuses_what_the_envelope_does_not_allow():
    assert avoid.refuse(RIGHT, vehicle(), armed_switch=False) == avoid.WHY_INHIBIT
    assert avoid.refuse(RIGHT, vehicle(roll=50.0), True) == avoid.WHY_ENVELOPE
    assert avoid.refuse(RIGHT, vehicle(pitch=-30.0), True) == avoid.WHY_ENVELOPE
    assert avoid.refuse(DESCEND, vehicle(rel_alt=60.0), True) == avoid.WHY_MIN_ALT
    assert avoid.refuse(DESCEND, vehicle(rel_alt=80.0), True) == avoid.WHY_NONE
    assert avoid.refuse(CLIMB, vehicle(airspeed=10.0), True) == avoid.WHY_SPEED
    assert avoid.refuse(RIGHT, vehicle(airspeed=10.0), True) == avoid.WHY_NONE


def bearing_and_distance(v: Vehicle, lat: float, lon: float) -> tuple[float, float]:
    north = math.radians(lat - v.lat) * avoid.EARTH_R
    east = math.radians(lon - v.lon) * avoid.EARTH_R * math.cos(math.radians(v.lat))
    return math.degrees(math.atan2(east, north)) % 360, math.hypot(north, east)


def test_destination_is_lead_ahead_turned_or_raised():
    v = vehicle()
    for manoeuvre, bearing, alt in (
        (RIGHT, 150, 100),
        (LEFT, 30, 100),
        (CLIMB, 90, 140),
        (DESCEND, 90, 60),
    ):
        lat, lon, to_alt = avoid.destination(manoeuvre, v)
        b, d = bearing_and_distance(v, lat, lon)
        assert abs(b - bearing) < 0.1 and abs(d - avoid.LEAD_M) < 0.5 and to_alt == alt


def test_ends_clear_after_the_threat_has_been_gone_for_a_while():
    a = Avoidance(RIGHT, vehicle(), GUIDED, now=0.0)
    assert a.previous_mode == AUTO
    assert a.update(True, -2.0, AUTO, 0.5) is None  # not in GUIDED yet: not the pilot
    assert a.update(True, -2.0, GUIDED, 4.0) is None  # closing, τ unknown
    assert a.update(False, -1.0, GUIDED, 4.9) is None
    assert a.update(False, -1.0, GUIDED, 5.0) == "clear"  # 1 s after the last threat


def test_ends_at_the_latest_after_max_s():
    a = Avoidance(RIGHT, vehicle(), GUIDED, now=0.0)
    assert a.update(True, 30.0, GUIDED, 19.9) is None
    assert a.update(True, 30.0, GUIDED, 20.0) == "timeout"


def test_ends_when_the_pilot_takes_it_out_of_guided():
    a = Avoidance(RIGHT, vehicle(), GUIDED, now=0.0)
    assert a.update(True, 8.0, GUIDED, 1.0) is None
    assert a.update(True, 8.0, 5, 2.0) == "pilot"


def test_keeps_avoiding_until_the_threat_has_passed_even_out_of_view():
    """The turn takes the intruder out of the camera's view long before it has gone by:
    the avoidance waits for the last τ to run out, then CLEAR_HOLD_S."""
    a = Avoidance(RIGHT, vehicle(), GUIDED, now=0.0)
    assert a.update(True, 9.0, GUIDED, 1.0) is None  # due to pass at 10 s
    assert a.update(False, -1.0, GUIDED, 3.0) is None  # out of view: still coming
    assert a.update(False, -1.0, GUIDED, 10.9) is None
    assert a.update(False, -1.0, GUIDED, 11.0) == "clear"


def test_the_newest_tau_says_when_it_passes():
    a = Avoidance(RIGHT, vehicle(), GUIDED, now=0.0)
    assert a.update(True, 9.0, GUIDED, 1.0) is None
    assert a.update(True, 5.0, GUIDED, 2.0) is None  # nearer than first thought: at 7 s
    assert a.update(False, -1.0, GUIDED, 7.9) is None
    assert a.update(False, -1.0, GUIDED, 8.0) == "clear"
