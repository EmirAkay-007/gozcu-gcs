"""mcu/sketch/sketch.ino, the sketch that goes on the board: it builds on the computer with
mcu/host/sketch_run.cpp against the MAVLink C headers and the stand-ins for the board's
libraries (mcu/host/sketch_stub), with every warning an error. Flying it against SITL is in
mcu/README.md. Skipped where there is no C++ compiler."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MCU = ROOT / "mcu"
CXX = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
# -Wno-format-truncation: the event texts are cut at STATUSTEXT's 50 characters on purpose
FLAGS = [
    "-std=c++17",
    "-Wall",
    "-Wextra",
    "-Werror",
    "-Wdouble-promotion",
    "-Wno-format-truncation",
]

pytestmark = pytest.mark.skipif(CXX is None, reason="no C++ compiler")


def test_the_board_sketch_builds_against_mavlink(tmp_path):
    xml = Path(__import__("pymavlink").__file__).parent / "dialects/v20/common.xml"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pymavlink.tools.mavgen",
            "--lang=C",
            "--wire-protocol=2.0",
            f"--output={tmp_path / 'c'}",
            str(xml),
        ],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            CXX,
            *FLAGS,
            "-x",
            "c++",
            "-include",
            str(MCU / "host/arduino_host.h"),
            "-include",
            str(MCU / "host/sketch_stub/Arduino_RouterBridge.h"),
            "-isystem",
            str(tmp_path / "c"),
            f"-I{MCU / 'host/sketch_stub'}",
            f"-I{MCU}",
            f"-I{MCU / 'host'}",
            str(MCU / "sketch/sketch.ino"),
            "-x",
            "none",
            str(MCU / "avoid.cpp"),
            str(MCU / "host/sketch_run.cpp"),
            "-o",
            str(tmp_path / "sketch"),
        ],
        check=True,
    )
    assert (tmp_path / "sketch").exists()
