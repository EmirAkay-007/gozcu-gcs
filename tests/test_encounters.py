"""tools/encounters.py: the parts that need no SITL (it flies in tools' own SITL run)."""

import math

import pytest
from encounter_geom import INTRUDERS, KINDS, Own
from encounters import Result, closest_between, schedule, straight_on_leg, summary


def test_every_nine_in_a_row_cover_every_kind_and_intruder():
    s = schedule(54)
    assert len(s) == 54
    for i in range(0, 54, 9):
        assert set(s[i : i + 9]) == {(k, n) for k in KINDS for n in INTRUDERS}


def test_the_closest_point_is_found_between_two_samples():
    # passing 12 m to the side half way between two samples 6 m apart in x
    d, p = closest_between((3.0, 12.0, 0.0), (-3.0, 12.0, 0.0), 0.1)
    assert d == pytest.approx(12.0)
    assert p == pytest.approx((0.0, 12.0, 0.0))
    d, _ = closest_between((30.0, 0.0, 0.0), (20.0, 0.0, 0.0), 0.1)  # still closing at the end
    assert d == pytest.approx(20.0)


def own(course: float, n: float, roll: float = 0.0) -> Own:
    c = math.radians(course)
    return Own(0.0, n, 100.0, 20 * math.sin(c), 20 * math.cos(c), 0.0, roll, 0.0, course)


def test_an_encounter_starts_only_straight_along_a_leg_with_room_ahead():
    legs = [(0.0, 8000.0), (800.0, 0.0)]
    assert straight_on_leg(own(0.0, 1000.0), legs, 1500.0)  # north, 7 km to go
    assert not straight_on_leg(own(0.0, 7000.0), legs, 1500.0)  # north, 1 km to go
    assert straight_on_leg(own(180.0, 6000.0), legs, 1500.0)  # south, 6 km to go
    assert not straight_on_leg(own(90.0, 1000.0), legs, 1500.0)  # across: a turn
    assert not straight_on_leg(own(0.0, 1000.0, roll=12.0), legs, 1500.0)  # banking


def test_outcomes_and_near_mid_air_collisions():
    r = Result(1, "head-on", "large drone", 5.0)
    assert r.outcome == "not seen"
    r.seen_before_cpa_s = 16.0
    assert r.outcome == "no tau in time"
    r.proposed_before_cpa_s = 5.0
    assert r.outcome == "proposed, not flown"  # --no-avoid: only watched
    r.flown = True
    assert r.outcome == "avoided"
    r.refused = 2
    assert r.outcome == "refused (2)"
    r.min_h_m, r.min_v_m = 100.0, 10.0
    assert r.nmac
    r.min_h_m = 200.0
    assert not r.nmac


def test_the_summary_has_a_line_per_pair_and_a_total():
    rs = [
        Result(i, k, n, 5.0, min_dist_m=50.0, min_h_m=50.0, min_v_m=0.0)
        for i, (k, n) in enumerate(schedule(18), 1)
    ]
    lines = summary(rs)
    assert len(lines) == 2 + 9 + 1  # two header lines, nine pairs, the total
    assert lines[-1].split()[:3] == ["all", "all", "18"]
