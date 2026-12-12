"""mcu/gozcu_link.h, the sketch's end of the Bridge link (gozcu-model's board/bridge_out.py):
the names it registers, the scaled numbers it takes, and its two watchdogs."""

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
    exe = tmp_path_factory.mktemp("cpp") / "link_check"
    subprocess.run(
        [
            CXX,
            *FLAGS,
            f"-I{ROOT / 'tests/cpp/bridge_stub'}",
            f"-I{ROOT / 'mcu'}",
            str(ROOT / "tests/cpp/link_check.cpp"),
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


def state(line: str) -> tuple:
    alive, fresh, closing, tau, az, el, px = line.split()
    return int(alive), int(fresh), int(closing), float(tau), float(az), float(el), float(px)


def test_registers_the_names_bridge_out_sends(run):
    assert run(["begin"]) == ["1 gozcu_hb gozcu_trk 1"]  # the Bridge started once only
    assert run(["begin refuse"]) == ["0 gozcu_hb gozcu_trk 1"]


def test_scaled_values_and_a_closing_track(run):
    # the numbers board/bridge_out.py's track_params makes for AZ -16.67, EL -3.05, PX 26.0,
    # TAU 8.42 (whole numbers: x100, x100, x10, x100)
    got = run(["hb 1000", "trk 1000 7 1 4 2 -1667 -305 260 842", "state 1000"])
    assert state(got[0]) == (1, 1, 1, pytest.approx(8.42), -16.67, -3.05, 26.0)


def test_not_closing_or_unknown_tau_is_no_threat(run):
    for tau in (-100, -200):
        got = run(["hb 0", f"trk 0 7 1 4 2 0 0 260 {tau}", "state 10"])
        assert state(got[0])[:4] == (1, 1, 0, -1.0)
    got = run(["hb 0", "trk 0 7 0 0 0 0 0 0 -100", "state 10"])  # no track at all
    assert state(got[0])[:4] == (1, 1, 0, -1.0)


def test_mpu_silent_after_150_ms_of_no_heartbeat(run):
    got = run(["hb 1000", "trk 1100 7 1 4 2 0 0 260 842", "state 1149", "state 1150"])
    assert state(got[0])[:3] == (1, 1, 1)
    assert state(got[1])[:4] == (0, 1, 0, -1.0)  # silent MPU: no threat reported any more


def test_perception_stale_after_350_ms_of_no_track_report(run):
    lines = ["trk 1000 7 1 4 2 0 0 260 842"]
    lines += [f"hb {t}" for t in range(1000, 1500, 50)]
    lines += ["state 1349", "state 1350"]
    got = run(lines)
    assert state(got[0])[:3] == (1, 1, 1)
    assert state(got[1])[:4] == (1, 0, 0, -1.0)


def test_nothing_heard_yet_is_neither_alive_nor_fresh(run):
    assert state(run(["state 0"])[0])[:3] == (0, 0, 0)


def test_right_across_millis_wrapping(run):
    t0 = 2**32 - 100
    got = run([f"hb {t0}", f"trk {t0} 7 1 4 2 0 0 260 842", "state 40", "state 60"])
    assert state(got[0])[:3] == (1, 1, 1)  # 140 ms after, across the wrap
    assert state(got[1])[:2] == (0, 1)  # 160 ms: the MPU is silent
