"""What the ground station makes of the MCU sketch, on the computer: stands in for
mavlink-router between mcu/host/sketch_run.cpp and SITL (SITL does not pass the MCU's own
messages on to its other ports), feeds what the sketch sends to gcs.gozcu.GozcuState as the
ground station does, and prints its events and, every 5 s, its view of Gözcü. Three seconds
in it sends the sketch a ground station command (set mode CONFIRM), which the sketch is to
refuse as unsupported.

With SITL running and airborne (tools/sitl_auto.py):

    .venv/bin/python -E tools/sketch_listen.py --seconds 42 &     # waits on port 5764
    GOZCU_PORT=5764 /tmp/gozcu_sketch right
"""

from __future__ import annotations

import argparse
import queue
import socket
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pymavlink import mavutil  # noqa: E402
from pymavlink.dialects.v20 import common as mavlink  # noqa: E402

from gcs.gozcu import GozcuState  # noqa: E402

GOZCU_COMPID = 191
GOZCU_COMMAND = 31010  # MAV_CMD_USER_1
SHOWN = (
    "state",
    "mode",
    "switch",
    "perception",
    "faults",
    "target",
    "proposal",
    "manoeuvre",
    "decision",
    "reason",
)


def stamp() -> str:
    return time.strftime("%H:%M:%S")


def pipe(src: socket.socket, dst: socket.socket, copy: queue.Queue | None) -> None:
    while True:
        try:
            data = src.recv(4096)
        except OSError:
            return
        if not data:
            return
        try:
            dst.sendall(data)
        except OSError:  # the other end has gone: the run is over
            return
        if copy is not None:
            copy.put(data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--listen", type=int, default=5764, help="the sketch connects here")
    parser.add_argument("--upstream", type=int, default=5763, help="SITL's port for the MCU")
    parser.add_argument("--seconds", type=float, default=42.0)
    args = parser.parse_args(argv)

    def event(severity: str, text: str) -> None:
        print(f"{stamp()} gcs {severity}: {text}", flush=True)

    server = socket.create_server(("127.0.0.1", args.listen))
    sketch, _ = server.accept()
    sitl = socket.create_connection(("127.0.0.1", args.upstream))
    from_sketch: queue.Queue = queue.Queue()
    threading.Thread(target=pipe, args=(sketch, sitl, from_sketch), daemon=True).start()
    threading.Thread(target=pipe, args=(sitl, sketch, None), daemon=True).start()

    gozcu = GozcuState(event)
    parser_ = mavlink.MAVLink(None)
    gcs = mavlink.MAVLink(None, srcSystem=255, srcComponent=190)
    start = time.monotonic()
    end, next_show, command_sent = start + args.seconds, start + 5.0, False
    while time.monotonic() < end:
        try:
            data = from_sketch.get(timeout=0.1)
        except queue.Empty:
            data = b""
        now = time.monotonic()
        for msg in parser_.parse_buffer(data) or []:
            if msg.get_srcComponent() != GOZCU_COMPID:
                continue
            if msg.get_type() == "COMMAND_ACK":
                result = mavutil.mavlink.enums["MAV_RESULT"][msg.result].name
                print(f"{stamp()} gcs: Gözcü answered command {msg.command}: {result}", flush=True)
            gozcu.handle(msg, now)
        gozcu.check(now)
        if not command_sent and now - start >= 3.0:
            command_sent = True
            cmd = gcs.command_long_encode(1, GOZCU_COMPID, GOZCU_COMMAND, 0, 0, 1, 0, 0, 0, 0, 0)
            sketch.sendall(cmd.pack(gcs))
            print(f"{stamp()} gcs: sent set mode CONFIRM", flush=True)
        if now >= next_show:
            next_show = now + 5.0
            snap = gozcu.snapshot(now)
            fields = snap["fields"]
            shown = " ".join(f"{key}={fields[key]['text']}" for key in SHOWN if key in fields)
            print(f"{stamp()} gcs view: {snap['system_status']} {shown}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
