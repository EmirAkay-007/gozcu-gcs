"""mcu/latency_test/latency_meter.h: the latency test's arithmetic, on made-up LED switches
and brightness reports; and that latency_test.ino compiles with it."""

import random
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CXX = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-Wdouble-promotion"]

pytestmark = pytest.mark.skipif(CXX is None, reason="no C++ compiler")


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    exe = tmp_path_factory.mktemp("cpp") / "latency_check"
    subprocess.run(
        [
            CXX,
            *FLAGS,
            f"-I{ROOT / 'mcu/latency_test'}",
            str(ROOT / "tests/cpp/latency_check.cpp"),
            "-o",
            str(exe),
        ],
        check=True,
    )

    def go(lines: list[str]) -> list[str]:
        out = subprocess.run(
            [str(exe)], input="\n".join(lines) + "\n", capture_output=True, text=True, check=True
        )
        return out.stdout.split("\n")[:-1]

    return go


def stat(line: str) -> tuple[int, ...]:
    return tuple(int(x) for x in line.split())


def session(
    latencies_ms: list[int], frame_ms: int = 100, off: int = 40, on: int = 200, seed: int = 0
) -> list[str]:
    """Two learning switches, then one switch per latency: reports every frame_ms, and the
    report frame_ms-aligned after each switch + latency shows the new level."""
    rng = random.Random(seed)
    lines, t, led = [], 0, False
    plan = [None, None, *latencies_ms]
    for lat in plan:
        led = not led
        lines.append(f"sw {int(led)} {t}")
        seen_at = t + (lat if lat is not None else 0)
        period = rng.randint(800, 1500)
        k = t
        while k < t + period:
            level = (on if led else off) if k >= seen_at else (off if led else on)
            lines.append(f"lv {level + rng.randint(-3, 3)} {k}")
            k += frame_ms
        t += period
    lines.append("stat")
    return lines


def test_learns_both_levels_before_measuring(run):
    got = stat(run(session([]))[-1])
    assert got[:3] == (1, 0, 0)  # ready, nothing measured yet, nothing missed
    assert abs(got[3] - 40) <= 3 and abs(got[4] - 200) <= 3


def test_measures_each_switch_to_the_frame(run):
    # reports every 100 ms aligned with the switch: a change at +130 ms is seen at +200 ms
    lats = [130, 230, 330, 30, 130]
    got = stat(run(session(lats))[-1])
    assert got[1:3] == (5, 0)
    assert got[5:] == (200, 400, 400)  # p50, p95, worst: frame-rounded 200, 300, 400, 100, 200


def test_a_switch_never_seen_is_missed_not_measured(run):
    got = stat(run(session([150, 900, 150]))[-1])  # 900 ms: past the 700 ms timeout
    assert got[1:3] == (2, 1)


def test_too_little_contrast_never_measures(run):
    got = stat(run(session([150, 150, 150], off=100, on=110))[-1])
    assert got[:3] == (0, 0, 0)


def test_stops_at_a_hundred_samples(run):
    got = stat(run(session([150] * 120))[-1])
    assert got[1] == 100


def test_the_watchdog_timer_fires_once_per_loss(run):
    got = run(["wd 0 0 10", "wd 1 100 120", "wd 1 150 299", "wd 0 150 300", "wd 0 150 400"])
    assert [int(x) for x in got] == [0, 0, 0, 150, 0]


def test_the_measurement_sketch_compiles_against_the_bridge(tmp_path):
    src = tmp_path / "latency_test.cpp"
    src.write_text(
        (ROOT / "mcu/latency_test/latency_test.ino").read_text()
        + "\nint main() { setup(); loop(); return 0; }\n"
    )
    subprocess.run(
        [
            CXX,
            *FLAGS,
            "-include",
            str(ROOT / "tests/cpp/bridge_stub/arduino_core_stub.h"),
            f"-I{ROOT / 'tests/cpp/bridge_stub'}",
            f"-I{ROOT / 'mcu'}",
            f"-I{ROOT / 'mcu/latency_test'}",
            str(src),
            "-o",
            str(tmp_path / "t"),
        ],
        check=True,
    )
