"""Geometry for the encounter campaign: a virtual intruder flying a straight line, and a
virtual Gözcü camera that reports it as the perception pipeline would.

The campaign (tools/encounters.py) measures the decision and avoidance chain, not the
perception itself: the intruder's tracks come from geometry, with the pipeline's limits
put in on purpose, so that a result means something for the real system:

  - it is seen only inside the camera's field of view, against the sky (the sky mask
    drops anything below the horizon), and once it is at least DETECT_PX across;
  - a track is reported only after CONFIRM_S of seeing it (2 of 3 frames at ~6 Hz);
  - τ comes from the same rule as gozcu-model's Tracker.tau, run on the intruder's apparent
    size over the last TAU_WINDOW_S: unknown (-2) while there are fewer than TAU_MIN_PTS sizes,
    the track covers less than 0.8 of the window or its median size is under TAU_MIN_PX; then
    1/k from the Theil-Sen slope k of ln(size), but only if the last third of the window is
    MIN_GROWTH larger than the first (-1, "not closing", otherwise). With MIN_GROWTH 1.10 a
    head-on intruder gets a τ from about 10.7 s before the meeting, ~0.7 s high (the slope
    is the window's, not the newest frame's). The first version of this model gave a τ as
    soon as the track was 1.5 s old and 10 px, which was too kind: the pipeline's 1.2 growth
    rule then only gave one from ~5 s (found 12 Dec);
  - everything is reported LATENCY_S late, with a little noise on the angles.

Frames: local east/north/up metres around a reference point (flat earth, good for the
few kilometres of an encounter); the aircraft's attitude as MAVLink's ATTITUDE gives it
(roll right-wing-down, pitch nose-up, yaw clockwise from north); the camera looks along
the body's x axis, AZ positive to the right, EL positive up (contract 3.4).

Pure arithmetic, no I/O.
"""

from __future__ import annotations

import math
import random
import statistics
from collections import deque
from dataclasses import dataclass, field

EARTH_R = 6371000.0

# the camera (gozcu-model's defaults; the HFOV is still to be measured)
WIDTH, HEIGHT, HFOV_DEG = 1280, 720, 70.0

# the perception pipeline's limits
DETECT_PX = 4.0  # smaller is lost at half resolution (measured on phone clips, 12 Dec)
CONFIRM_S = 0.35
TAU_WINDOW_S = 1.5  # gozcu-model Tracker: tau_window_s, tau_min_pts, tau_min_px, min_growth
TAU_MIN_PTS = 6
TAU_MIN_PX = 10.0
MIN_GROWTH = 1.10
TAU_MAX_S = 99.0
LATENCY_S = 0.25
NOISE_DEG = 0.05
HORIZON_MARGIN_DEG = 1.0  # how far below the horizon the sky mask still lets it through

DRONE, AIRCRAFT, BIRD = 2, 1, 3  # Tk_CLS


# --- frames --------------------------------------------------------------------------------


def local(lat: float, lon: float, ref_lat: float, ref_lon: float) -> tuple[float, float]:
    """(east, north) metres of a point from the reference point."""
    north = math.radians(lat - ref_lat) * EARTH_R
    east = math.radians(lon - ref_lon) * EARTH_R * math.cos(math.radians(ref_lat))
    return east, north


def geo(east: float, north: float, ref_lat: float, ref_lon: float) -> tuple[float, float]:
    """(lat, lon) of a point east/north metres from the reference point."""
    lat = ref_lat + math.degrees(north / EARTH_R)
    lon = ref_lon + math.degrees(east / (EARTH_R * math.cos(math.radians(ref_lat))))
    return lat, lon


def to_body(
    d_enu: tuple[float, float, float], roll: float, pitch: float, yaw: float
) -> tuple[float, float, float]:
    """An east/north/up vector in the aircraft's body frame: (forward, right, down)."""
    n, e, d = d_enu[1], d_enu[0], -d_enu[2]
    r, p, y = math.radians(roll), math.radians(pitch), math.radians(yaw)
    cr, sr, cp, sp, cy, sy = (
        math.cos(r),
        math.sin(r),
        math.cos(p),
        math.sin(p),
        math.cos(y),
        math.sin(y),
    )
    # NED -> body: the transpose of Rz(yaw) Ry(pitch) Rx(roll)
    x = cp * cy * n + cp * sy * e - sp * d
    yb = (sr * sp * cy - cr * sy) * n + (sr * sp * sy + cr * cy) * e + sr * cp * d
    z = (cr * sp * cy + sr * sy) * n + (cr * sp * sy - sr * cy) * e + cr * cp * d
    return x, yb, z


def cpa(dp: tuple[float, ...], dv: tuple[float, ...]) -> tuple[float, float]:
    """(time from now, distance) of the closest point of approach of two straight lines:
    dp the intruder's position relative to the aircraft, dv its relative velocity."""
    vv = sum(v * v for v in dv)
    t = 0.0 if vv < 1e-9 else max(0.0, -sum(p * v for p, v in zip(dp, dv, strict=True)) / vv)
    return t, math.dist([p + v * t for p, v in zip(dp, dv, strict=True)], [0.0] * len(dp))


# --- who is where --------------------------------------------------------------------------


@dataclass
class Own:
    """The aircraft, from GLOBAL_POSITION_INT and ATTITUDE, in local metres."""

    e: float
    n: float
    u: float  # m above home
    ve: float  # m/s
    vn: float
    vu: float
    roll: float  # degrees
    pitch: float
    yaw: float

    @property
    def speed(self) -> float:
        return math.hypot(self.ve, self.vn)


@dataclass
class Intruder:
    kind: str  # "head-on", "crossing" or "overtaking"
    cls: int  # Tk_CLS
    span_m: float  # wingspan: how big it looks
    e0: float  # where it is at t0
    n0: float
    u0: float
    ve: float
    vn: float
    vu: float
    t0: float

    def at(self, t: float) -> tuple[float, float, float]:
        dt = t - self.t0
        return self.e0 + self.ve * dt, self.n0 + self.vn * dt, self.u0 + self.vu * dt


def relative(own: Own, intruder: Intruder, t: float) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """The intruder's position and velocity relative to the aircraft."""
    e, n, u = intruder.at(t)
    dp = (e - own.e, n - own.n, u - own.u)
    dv = (intruder.ve - own.ve, intruder.vn - own.vn, intruder.vu - own.vu)
    return dp, dv


# --- the camera and the pipeline -------------------------------------------------------------


@dataclass
class Camera:
    width: int = WIDTH
    height: int = HEIGHT
    hfov_deg: float = HFOV_DEG

    @property
    def f(self) -> float:
        return (self.width / 2) / math.tan(math.radians(self.hfov_deg) / 2)

    def project(self, body: tuple[float, float, float]) -> tuple[float, float] | None:
        """(AZ, EL) degrees of a body-frame vector, or None if the camera cannot see it."""
        x, y, z = body
        if x <= 0:
            return None
        u, v = self.width / 2 + self.f * y / x, self.height / 2 + self.f * z / x
        if not (0 <= u < self.width and 0 <= v < self.height):
            return None
        return math.degrees(math.atan(y / x)), math.degrees(math.atan(-z / x))

    def pixels(self, span_m: float, distance: float) -> float:
        return self.f * span_m / max(distance, 1e-6)


@dataclass
class Perception:
    """The intruder as the pipeline would report it: tracks(own, intruder, t) each frame,
    with t increasing. One intruder, one track id."""

    camera: Camera = field(default_factory=Camera)
    detect_px: float = DETECT_PX
    latency_s: float = LATENCY_S
    noise_deg: float = NOISE_DEG
    min_growth: float = MIN_GROWTH
    seed: int = 0
    track_id: int = 1
    _seen_since: float | None = None
    _sizes: list = field(default_factory=list)  # (frame time, size px) while seen
    _history: deque = field(default_factory=deque)
    _rng: random.Random = field(init=False)

    def __post_init__(self) -> None:
        self._rng = random.Random(self.seed)

    def measure(self, own: Own, intruder: Intruder, t: float) -> dict[str, float] | None:
        """What the pipeline sees in the frame taken at t (no latency), or None."""
        dp, dv = relative(own, intruder, t)
        dist = math.sqrt(sum(p * p for p in dp))
        horizontal = math.hypot(dp[0], dp[1])
        if math.degrees(math.atan2(dp[2], horizontal)) < -HORIZON_MARGIN_DEG:
            return None  # against the ground: the sky mask drops it
        seen = self.camera.project(to_body(dp, own.roll, own.pitch, own.yaw))
        px = self.camera.pixels(intruder.span_m, dist)
        if seen is None or px < self.detect_px:
            return None
        closing = -sum(p * v for p, v in zip(dp, dv, strict=True)) / max(dist, 1e-6)
        across = math.sqrt(max(sum(v * v for v in dv) - closing**2, 0.0))
        rate = math.degrees(across / max(dist, 1e-6))
        return {
            "AZ": seen[0],
            "EL": seen[1],
            "PX": px,
            "closing": closing,
            "dist": dist,
            "RATE": rate,
        }

    def tau(self, t_frame: float, since: float) -> float:
        """gozcu-model's Tracker.tau on the sizes up to t_frame (since: when first seen)."""
        w = [(ts, px) for ts, px in self._sizes if t_frame - TAU_WINDOW_S - 1e-6 <= ts <= t_frame]
        if len(w) < TAU_MIN_PTS or t_frame - since < TAU_WINDOW_S * 0.8:
            return -2.0
        if (
            statistics.median(round(px) for _, px in w) < TAU_MIN_PX
        ):  # the pipeline's sizes are whole
            return -2.0
        slopes = [
            (math.log(b[1]) - math.log(a[1])) / (b[0] - a[0])
            for i, a in enumerate(w)
            for b in w[i + 1 :]
            if b[0] - a[0] > 1e-6
        ]
        k = statistics.median(slopes)
        third = max(len(w) // 3, 1)
        first = statistics.median(px for _, px in w[:third])
        last = statistics.median(px for _, px in w[-third:])
        grew = last >= self.min_growth * first
        return min(1.0 / k, TAU_MAX_S) if (k > 0 and grew) else -1.0

    def tracks(self, own: Own, intruder: Intruder, t: float) -> list[dict[str, float]]:
        """The tracks reported at t: the frame taken LATENCY_S ago, as the contract's Tk_."""
        m = self.measure(own, intruder, t)
        if m is None:
            self._seen_since = None
            self._sizes = []
        else:
            self._seen_since = t if self._seen_since is None else self._seen_since
            self._sizes.append((t, m["PX"]))
            self._sizes = [e for e in self._sizes if t - e[0] <= 2 * TAU_WINDOW_S]
        self._history.append((t, m, self._seen_since))
        report = None
        while self._history and self._history[0][0] <= t - self.latency_s:
            report = self._history.popleft()
        if report is not None:  # keep the newest due frame for the next call too
            self._history.appendleft(report)
        if report is None or report[1] is None:
            return []
        t_frame, m, since = report
        if t_frame - since < CONFIRM_S:
            return []
        tau = self.tau(t_frame, since)
        return [
            {
                "ID": float(self.track_id),
                "CLS": float(intruder.cls),
                "CONF": 0.9,
                "AZ": m["AZ"] + self._rng.gauss(0.0, self.noise_deg),
                "EL": m["EL"] + self._rng.gauss(0.0, self.noise_deg),
                "RATE": m["RATE"],
                "PX": m["PX"],
                "TAU": tau,
            }
        ]


# --- the encounters --------------------------------------------------------------------------

KINDS = ("head-on", "crossing", "overtaking")
INTRUDERS = {  # name: (Tk_CLS, wingspan m, speed range m/s)
    "light aircraft": (AIRCRAFT, 10.0, (25.0, 40.0)),
    "large drone": (DRONE, 3.0, (15.0, 25.0)),
    "small drone": (DRONE, 0.5, (8.0, 15.0)),
}


def make_intruder(
    kind: str,
    name: str,
    own: Own,
    t: float,
    rng: random.Random,
    t_cpa: float = 30.0,
    miss_m: float | None = None,
) -> Intruder:
    """An intruder that, if the aircraft flies on as it is, passes miss_m from it (at random
    0-20 m when not given) t_cpa seconds after t. head-on: from ahead, flying at it;
    crossing: from 45-135° to the left or right; overtaking: ahead, slower, the same way."""
    cls, span, (lo, hi) = INTRUDERS[name]
    heading = math.atan2(own.ve, own.vn)  # radians, clockwise from north
    if kind == "head-on":
        course = heading + math.pi + math.radians(rng.uniform(-10.0, 10.0))
        speed = rng.uniform(lo, hi)
    elif kind == "crossing":
        side = rng.choice((-1.0, 1.0))
        course = heading + side * math.radians(rng.uniform(45.0, 135.0))
        speed = rng.uniform(lo, hi)
    elif kind == "overtaking":
        course = heading + math.radians(rng.uniform(-10.0, 10.0))
        speed = min(rng.uniform(lo, hi), own.speed * rng.uniform(0.35, 0.6))
    else:
        raise ValueError(f"unknown kind {kind!r}")
    if miss_m is None:
        miss_m = rng.uniform(0.0, 20.0)
    # where the aircraft will be, and a point miss_m beside it (to the side and a little up/down)
    pe, pn = own.e + own.ve * t_cpa, own.n + own.vn * t_cpa
    up = rng.uniform(-0.5, 0.5) * miss_m
    side = math.sqrt(max(miss_m * miss_m - up * up, 0.0)) * rng.choice((-1.0, 1.0))
    ve, vn = speed * math.sin(course), speed * math.cos(course)
    # side offset at right angles to the relative velocity, so that it is the miss distance
    rve, rvn = ve - own.ve, vn - own.vn
    rv = math.hypot(rve, rvn)
    pe, pn = pe + side * rvn / rv, pn - side * rve / rv
    # it climbs or sinks with the aircraft, so the vertical offset stays up all the way
    return Intruder(
        kind, cls, span, pe - ve * t_cpa, pn - vn * t_cpa, own.u + up, ve, vn, own.vu, t
    )


def detection_range(name: str, detect_px: float = DETECT_PX, camera: Camera | None = None) -> float:
    """How far away an intruder of this kind first becomes big enough to see."""
    camera = camera or Camera()
    return camera.f * INTRUDERS[name][1] / detect_px
