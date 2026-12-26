"""Joins two TCP clients: listens on two ports and passes the bytes between them.

mavlink-router and the PC build of the MCU sketch (mcu/host/sketch_run.cpp) both connect
out; on the bench a USB-TTL sits between them, on the computer this does:

    .venv/bin/python -E tools/tcp_join.py 5790 5791     # sketch on 5790, router on 5791
"""

from __future__ import annotations

import argparse
import socket
import sys
import threading


def pipe(src: socket.socket, dst: socket.socket) -> None:
    while True:
        data = src.recv(4096)
        if not data:
            return
        dst.sendall(data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("port_a", type=int)
    parser.add_argument("port_b", type=int)
    args = parser.parse_args(argv)
    servers = [socket.create_server(("127.0.0.1", port)) for port in (args.port_a, args.port_b)]
    a, b = (server.accept()[0] for server in servers)
    for end in (a, b):
        end.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    threading.Thread(target=pipe, args=(a, b), daemon=True).start()
    pipe(b, a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
