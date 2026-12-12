"""mcu/avoid.cpp, the MCU's avoidance, against tools/avoid.py (flown in SITL), and
mcu/example.ino against the MAVLink C headers. Skipped where there is no C++ compiler."""

import random
import shutil
import subprocess
import sys
from pathlib import Path

import avoid
import pytest

ROOT = Path(__file__).resolve().parent.parent
MCU = ROOT / "mcu"
CXX = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-Wdouble-promotion"]

pytestmark = pytest.mark.skipif(CXX is None, reason="no C++ compiler")

REPOSITION, SET_MODE = 1, 2  # Send
GOING, CLEAR, TIMEOUT, PILOT = 0, 1, 2, 3  # End
AUTO, GUIDED, FBWA = 10, 15, 5


@pytest.fixture(scope="module")
def check(tmp_path_factory):
    exe = tmp_path_factory.mktemp("cpp") / "avoid_check"
    subprocess.run(
        [
            CXX,
            *FLAGS,
            "-O2",
            f"-I{MCU}",
            str(MCU / "avoid.cpp"),
            str(ROOT / "tests/cpp/avoid_check.cpp"),
            "-o",
            str(exe),
        ],
        check=True,
    )

    def run(lines: list[str]) -> list[str]:
        out = subprocess.run(
            [str(exe)], input="\n".join(lines) + "\n", capture_output=True, text=True, check=True
        )
        return out.stdout.split("\n")[:-1]

    return run


def test_chooses_as_the_python(check):
    # off the decision lines by design: the two sides round differently on them
    cases = [(a * 0.5 + 0.13, e * 0.5 + 0.29) for a in range(-60, 61) for e in range(-60, 61)]
    got = check([f"choose {az} {el}" for az, el in cases])
    assert [int(g) for g in got] == [avoid.choose(az, el) for az, el in cases]


def test_refuses_as_the_python(check):
    rng = random.Random(7)
    cases, want = [], []
    for _ in range(3000):
        m = rng.choice([avoid.CLIMB, avoid.DESCEND, avoid.LEFT, avoid.RIGHT])
        sw = rng.random() > 0.1
        # 0.0005 off the 1e-3 grid, so that no value sits on a limit
        alt, aspd, roll, pitch = (
            round(rng.uniform(lo, hi), 3) + 0.0005
            for lo, hi in ((0, 150), (5, 30), (-60, 60), (-35, 35))
        )
        v = avoid.Vehicle(-35.0, 149.0, alt, 90.0, aspd, roll, pitch, AUTO)
        vehicle = f"-350000000 1490000000 {alt} 90 {aspd} {roll} {pitch} 10"
        cases.append(f"refuse {m} {int(sw)} {vehicle}")
        want.append(avoid.refuse(m, v, sw))
    assert [int(g) for g in check(cases)] == want
    assert len(set(want)) == 5  # every reason came up


def test_sends_the_aircraft_where_the_python_does(check):
    rng = random.Random(11)
    cases, want = [], []
    for _ in range(3000):
        m = rng.choice([avoid.CLIMB, avoid.DESCEND, avoid.LEFT, avoid.RIGHT])
        lat_e7, lon_e7 = rng.randint(-600000000, 600000000), rng.randint(-1790000000, 1790000000)
        alt, hdg = round(rng.uniform(0, 300), 2), round(rng.uniform(0, 360), 2)
        cases.append(f"dest {m} {lat_e7} {lon_e7} {alt} {hdg}")
        lat, lon, to_alt = avoid.destination(
            m, avoid.Vehicle(lat_e7 / 1e7, lon_e7 / 1e7, alt, hdg, 20, 0, 0, AUTO)
        )
        want.append((round(lat * 1e7), round(lon * 1e7), to_alt))
    for line, (lat, lon, alt) in zip(check(cases), want, strict=True):
        g_lat, g_lon, g_alt = line.split()
        # 2 units of 1e-7 degrees: about 2 cm
        assert abs(int(g_lat) - lat) <= 2 and abs(int(g_lon) - lon) <= 2
        assert abs(float(g_alt) - alt) < 1e-3


def flow(check, steps: list[str]) -> list[tuple[int, ...]]:
    return [tuple(int(x) for x in line.split()) for line in check(steps)]


BEGIN = "begin 4 -353632610 1491652300 100 90 10 0"


def test_avoids_then_gives_the_aircraft_back_once_clear(check):
    got = flow(
        check,
        [
            BEGIN,
            "loop 1 -2 10 0",
            "ack 192 0",
            "loop 1 -2 15 50",
            "loop 1 -2 15 4000",
            "loop 0 -1 15 4950",
            "loop 0 -1 15 5000",
            "ack 176 0",
            "loop 0 -1 10 6100",
        ],
    )
    # (send, active, end, tries, gave_up)
    assert got == [
        (REPOSITION, 1, GOING, 0, 0),
        (0, 1, GOING, 0, 0),
        (0, 1, GOING, 0, 0),
        (0, 1, GOING, 0, 0),
        (SET_MODE, 0, CLEAR, 0, 0),
        (0, 0, CLEAR, 0, 0),
    ]


def test_keeps_avoiding_until_the_last_tau_has_run_out(check):
    got = flow(
        check,
        [
            BEGIN,
            "loop 1 9.0 10 0",
            "ack 192 0",
            "loop 1 8.0 15 1000",  # due to pass at 9 s
            "loop 0 -1 15 3000",  # out of view: still coming
            "loop 0 -1 15 9999",
            "loop 0 -1 15 10000",  # passed, and 1 s more
        ],
    )
    assert [g[:3] for g in got] == [
        (REPOSITION, 1, GOING),
        (0, 1, GOING),
        (0, 1, GOING),
        (0, 1, GOING),
        (SET_MODE, 0, CLEAR),
    ]


def test_ends_where_the_python_does(check):
    """Random runs of closing / not closing with random τ: the C++ ends at the same step."""
    rng = random.Random(5)
    for _ in range(300):
        steps, t, python = [BEGIN], 0, None
        a = avoid.Avoidance(avoid.RIGHT, avoid.Vehicle(0, 0, 100, 90, 20, 0, 0, AUTO), 15, 0.0)
        want = None
        for k in range(400):
            closing = rng.random() < 0.3
            tau = round(rng.uniform(0.5, 15.0), 1) if closing and rng.random() < 0.7 else -2.0
            if not closing:
                tau = -1.0
            mode = 10 if k == 0 else 15
            steps.append(f"loop {int(closing)} {tau} {mode} {t}")
            if k == 0:
                steps.append("ack 192 0")
            if want is None:
                python = a.update(closing, tau, mode, t / 1000.0)
                if python is not None:
                    want = k
            t += rng.choice((50, 50, 50, 250))
        got = flow(check, steps)
        ended = next(k for k, g in enumerate(got) if g[1] == 0)
        assert ended == want


def test_gives_it_back_after_max_s_at_the_latest(check):
    got = flow(
        check, [BEGIN, "loop 1 -2 10 0", "ack 192 0", "loop 1 -2 15 19950", "loop 1 -2 15 20000"]
    )
    assert got[-2:] == [(0, 1, GOING, 0, 0), (SET_MODE, 0, TIMEOUT, 0, 0)]


def test_leaves_the_aircraft_to_the_pilot(check):
    got = flow(
        check,
        [
            BEGIN,
            "loop 1 -2 10 0",
            "ack 192 0",
            "loop 1 -2 15 1000",
            "loop 1 -2 5 2000",
            "loop 1 -2 5 3500",
        ],
    )
    assert got[-2:] == [(0, 0, PILOT, 0, 0), (0, 0, PILOT, 0, 0)]


def test_sends_again_without_an_answer_then_gives_up(check):
    got = flow(
        check,
        [
            BEGIN,
            "loop 1 -2 10 0",
            "loop 1 -2 10 999",
            "loop 1 -2 10 1000",
            "loop 1 -2 10 2000",
            "loop 1 -2 10 3000",
            "loop 1 -2 10 4000",
        ],
    )
    assert [g[0] for g in got] == [REPOSITION, 0, REPOSITION, REPOSITION, 0, 0]
    assert [g[3] for g in got[2:4]] == [1, 2] and got[-1][4] == 1


def test_an_answer_stops_the_resending(check):
    got = flow(
        check, [BEGIN, "loop 1 -2 10 0", "loop 1 -2 10 1000", "ack 192 0", "loop 1 -2 15 2500"]
    )
    assert [g[0] for g in got] == [REPOSITION, REPOSITION, 0]


def test_a_second_begin_while_avoiding_is_ignored(check):
    got = flow(
        check,
        [
            BEGIN,
            "loop 1 -2 10 0",
            "ack 192 0",
            "loop 1 -2 15 500",
            "begin 3 -353632610 1491652300 100 90 15 600",
            "loop 1 -2 15 700",
        ],
    )
    assert got[-1][0] == 0


def test_the_example_sketch_compiles_against_mavlink(tmp_path):
    xml = Path(__import__("pymavlink").__file__).parent / "dialects/v20/common.xml"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pymavlink.tools.mavgen",
            "--lang=C",
            "--wire-protocol=2.0",
            f"--output={tmp_path}",
            str(xml),
        ],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            CXX,
            *FLAGS,
            "-fsyntax-only",
            "-x",
            "c++",
            "-include",
            str(ROOT / "tests/cpp/arduino_stub.h"),
            "-isystem",
            str(tmp_path),
            f"-I{MCU}",
            str(MCU / "example.ino"),
        ],
        check=True,
    )
