"""tools/encounter_geom.py: the virtual intruder and the virtual Gözcü camera."""

import math
import random

import avoid
import pytest
from encounter_geom import (
    KINDS,
    Camera,
    Intruder,
    Own,
    Perception,
    cpa,
    detection_range,
    geo,
    local,
    make_intruder,
    relative,
    to_body,
)


def own(**changes: float) -> Own:
    o = Own(e=0.0, n=0.0, u=100.0, ve=20.0, vn=0.0, vu=0.0, roll=0.0, pitch=0.0, yaw=90.0)
    for name, value in changes.items():
        setattr(o, name, value)
    return o


def test_local_and_geo_are_inverse():
    e, n = local(*geo(1234.5, -678.9, 39.904, 41.235), 39.904, 41.235)
    assert (e, n) == (pytest.approx(1234.5, abs=1e-6), pytest.approx(-678.9, abs=1e-6))


def test_body_frame_follows_the_heading_and_the_attitude():
    # flying east: a point east is ahead, a point south is to the right, a point above is up
    assert to_body((100.0, 0.0, 0.0), 0.0, 0.0, 90.0) == pytest.approx((100.0, 0.0, 0.0), abs=1e-9)
    assert to_body((0.0, -100.0, 0.0), 0.0, 0.0, 90.0) == pytest.approx((0.0, 100.0, 0.0), abs=1e-9)
    assert to_body((0.0, 0.0, 100.0), 0.0, 0.0, 90.0) == pytest.approx((0.0, 0.0, -100.0), abs=1e-9)
    # nose 10° up: a point level ahead is 10° below the nose
    x, _, z = to_body((100.0, 0.0, 0.0), 0.0, 10.0, 90.0)
    assert math.degrees(math.atan2(-z, x)) == pytest.approx(-10.0)
    # banked 30° right (right wing down): a point level to the right is 30° above the wing
    _, y, z = to_body((0.0, -100.0, 0.0), 30.0, 0.0, 90.0)
    assert math.degrees(math.atan2(-z, y)) == pytest.approx(30.0)


def test_camera_angles_and_field_of_view():
    cam = Camera()
    assert cam.project((100.0, 0.0, 0.0)) == pytest.approx((0.0, 0.0))
    az, el = cam.project((100.0, 20.0, -10.0))  # right and above
    assert az == pytest.approx(math.degrees(math.atan(0.2)))
    assert el == pytest.approx(math.degrees(math.atan(0.1)))
    assert cam.project((100.0, 100.0, 0.0)) is None  # 45° right, outside 35°
    assert cam.project((-100.0, 0.0, 0.0)) is None  # behind
    assert cam.pixels(10.0, 1000.0) == pytest.approx(cam.f / 100.0)


def test_closest_point_of_approach():
    t, d = cpa((1000.0, 30.0, 0.0), (-40.0, 0.0, 0.0))  # head-on, 30 m aside
    assert (t, d) == (pytest.approx(25.0), pytest.approx(30.0))
    t, d = cpa((1000.0, 0.0, 0.0), (40.0, 0.0, 0.0))  # going away: closest now
    assert (t, d) == (0.0, pytest.approx(1000.0))


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("name", ["light aircraft", "large drone", "small drone"])
def test_an_intruder_passes_as_far_and_as_late_as_asked(kind, name):
    rng = random.Random(7)
    for _ in range(20):
        o = own(yaw=rng.uniform(0, 360))
        o.ve, o.vn = 20.0 * math.sin(math.radians(o.yaw)), 20.0 * math.cos(math.radians(o.yaw))
        miss = rng.uniform(0.0, 20.0)
        intr = make_intruder(kind, name, o, 100.0, rng, t_cpa=30.0, miss_m=miss)
        dp, dv = relative(o, intr, 100.0)
        t, d = cpa(dp, dv)
        assert t == pytest.approx(30.0, abs=1e-6)
        assert d == pytest.approx(miss, abs=1e-6)


def test_each_kind_starts_where_it_should():
    rng = random.Random(1)
    o = own()  # flying east at 20 m/s
    head_on = make_intruder("head-on", "large drone", o, 0.0, rng, miss_m=0.0)
    assert head_on.e0 > 600 and head_on.ve < 0  # far ahead, flying west at us
    over = make_intruder("overtaking", "small drone", o, 0.0, rng, miss_m=0.0)
    assert 0 < over.ve < o.ve and 0 < over.e0 < 600  # ahead, slower, the same way
    for _ in range(20):
        cross = make_intruder("crossing", "large drone", o, 0.0, rng, miss_m=0.0)
        course = math.degrees(math.atan2(cross.ve, cross.vn)) % 360
        assert 45 - 1e-9 <= min(abs(course - 90), 360 - abs(course - 90)) <= 135 + 1e-9


def straight_line(intruder: Intruder, o: Own, perception: Perception, t_end: float, dt=0.1):
    """Fly the aircraft straight on and collect what the perception reports, every dt."""
    out = []
    t = intruder.t0
    while t <= t_end:
        now = Own(o.e + o.ve * t, o.n + o.vn * t, o.u, o.ve, o.vn, 0.0, 0.0, 0.0, o.yaw)
        out.append((t, perception.tracks(now, intruder, t)))
        t = round(t + dt, 6)
    return out


def test_a_head_on_aircraft_is_seen_first_at_its_detection_range_then_gets_a_tau():
    o = own()
    intr = Intruder("head-on", 1, 10.0, 3000.0, 5.0, 100.0, -30.0, 0.0, 0.0, 0.0)
    reports = straight_line(intr, o, Perception(seed=0), 55.0)
    first = next(t for t, tr in reports if tr)
    seen_at = 3000.0 - 50.0 * first  # closing at 50 m/s
    # first frame at detection range, reported after confirmation and latency
    assert seen_at == pytest.approx(detection_range("light aircraft") - 50.0 * 0.6, abs=10.0)
    taus = [(t, tr[0]["TAU"]) for t, tr in reports if tr]
    assert taus[0][1] == -2.0  # too small and too young for a τ
    # τ comes once the growth over the window passes 10 %: about 10.7 s before the meeting
    # (gozcu-model's Tracker with min_growth 1.10), long after it reached 10 px
    meet = 3000.0 / 50.0
    first_tau = next(t for t, tau in taus if tau > 0)
    assert meet - (first_tau - 0.25) == pytest.approx(10.7, abs=0.3)
    for t, tau in taus:
        if tau > 0:
            true = meet - (t - 0.25)  # the frame is 0.25 s old
            assert tau == pytest.approx(true + 0.75, abs=0.3)  # the window's slope: ~0.75 s high


def test_a_small_drone_head_on_is_seen_late():
    # 0.5 m at 4 px: about 114 m, under 3 s at 40 m/s
    assert detection_range("small drone") == pytest.approx(Camera().f * 0.5 / 4.0)
    assert detection_range("small drone") < 120.0


def test_nothing_is_reported_against_the_ground_or_outside_the_view():
    o = own()
    below = Intruder("head-on", 2, 3.0, 300.0, 0.0, 40.0, 0.0, 0.0, 0.0, 0.0)  # 11° down
    side = Intruder("crossing", 2, 3.0, 100.0, -200.0, 100.0, 0.0, 0.0, 0.0, 0.0)  # 63° right
    p = Perception()
    assert p.measure(o, below, 0.0) is None
    assert p.measure(o, side, 0.0) is None


def test_an_intruder_flying_away_is_not_closing():
    o = own()
    away = Intruder("overtaking", 2, 3.0, 200.0, 0.0, 100.0, 30.0, 0.0, 0.0, 0.0)
    reports = straight_line(away, o, Perception(), 5.0)
    young = {tr[0]["TAU"] for t, tr in reports if tr and t < 0.25 + 1.2}
    old = {tr[0]["TAU"] for t, tr in reports if tr and t > 0.25 + 1.3}
    assert young == {-2.0} and old == {-1.0}  # too young to tell, then shrinking: not closing


def test_tau_follows_the_pipelines_growth_rule():
    """With the pipeline's former 1.2 rule a τ only came ~5 s before the meeting."""
    o = own()
    intr = Intruder("head-on", 1, 10.0, 3000.0, 5.0, 100.0, -30.0, 0.0, 0.0, 0.0)
    for growth, before in ((1.10, 10.7), (1.20, 5.2)):
        reports = straight_line(intr, o, Perception(seed=0, min_growth=growth), 59.0)
        first = next(t for t, tr in reports if tr and tr[0]["TAU"] > 0)
        assert 60.0 - (first - 0.25) == pytest.approx(before, abs=0.4)


def test_the_reported_angles_choose_the_right_manoeuvre():
    """From the right -> turn left, from the left -> turn right, head-on -> turn right."""
    o = own()
    cases = {(400.0, -60.0): avoid.LEFT, (400.0, 60.0): avoid.RIGHT, (400.0, 0.0): avoid.RIGHT}
    for (east, north), manoeuvre in cases.items():
        intr = Intruder("x", 2, 3.0, east, north, 100.0, -20.0, 0.0, 0.0, 0.0)
        m = Perception(noise_deg=0.0).measure(o, intr, 0.0)
        assert avoid.choose(m["AZ"], m["EL"]) == manoeuvre
