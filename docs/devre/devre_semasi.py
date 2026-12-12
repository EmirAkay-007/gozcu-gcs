"""Gözcü breadboard circuit: UNO Q MCU pins, six LEDs, the ARM/INHIBIT switch and the CP2102.

Draws the pin table of docs/yayin.md section 5 (the same pins as mcu/example.ino and
mcu/latency_test/latency_test.ino). Writes edeler_devre_semasi.svg, .png and .pdf next to this file.

    pip install schemdraw matplotlib
    python3 docs/devre/devre_semasi.py
"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

schemdraw.use("matplotlib")
OUT = Path(__file__).resolve().parent
NAME = "edeler_devre_semasi"

# (pin name, anchor, LED label or None); top to bottom on the right side of the board.
UNO_PINS = [
    ("D0 / RX (Serial1)", "rx"),
    ("D1 / TX (Serial1)", "tx"),
    ("D3", "d3"),
    ("D5", "d5"),
    ("D6", "d6"),
    ("D7", "d7"),
    ("D8", "d8"),
    ("D9", "d9"),
    ("D10", "d10"),
    ("GND", "gnd"),
]
LEDS = [
    ("d5", "güvenli mod"),
    ("d6", "sol üst"),
    ("d7", "sağ üst"),
    ("d8", "orta: ret"),
    ("d9", "sol alt"),
    ("d10", "sağ alt"),
]


def draw(path: Path) -> None:
    sp = 1.6  # pin spacing; the CP2102 uses the same so its wires run straight
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=11, font="DejaVu Sans", unit=2.5)
        # schemdraw stacks right-side pins from the bottom up, so the list is given reversed.
        uno = d.add(
            elm.Ic(
                pins=[elm.IcPin(name=n, anchorname=a, side="right") for n, a in reversed(UNO_PINS)],
                pinspacing=sp,
                edgepadH=0.8,
                size=(6.0, sp * 9 + 1.6),
            )
        )
        # The board's own label goes on the left half of the box, clear of the pin names.
        d.add(
            elm.Label()
            .at((uno.d6[0] - 5.9, (uno.d6[1] + uno.d7[1]) / 2))
            .label(
                "Arduino UNO Q\nMCU: STM32U585\n3,3 V lojik\n\nUSB-C ile beslenir",
                halign="left",
                fontsize=11,
            )
        )

        # CP2102 USB-TTL: RX to TXD, TX to RXD, common ground; its 5V/3V3 pin is not connected.
        cp = d.add(
            elm.Ic(
                pins=[
                    elm.IcPin(name="RXD", anchorname="rxd", side="left"),
                    elm.IcPin(name="TXD", anchorname="txd", side="left"),
                    elm.IcPin(name="GND", anchorname="cgnd", side="right", slot="1/2"),
                ],
                pinspacing=sp,
                edgepadH=0.8,
                size=(5.0, sp + 1.6),
            )
            .at((uno.rx[0] + 6.0, uno.rx[1]))
            .anchor("txd")
        )
        d.add(
            elm.Label()
            .at((cp.txd[0] + 3.0, (cp.txd[1] + cp.rxd[1]) / 2))
            .label("CP2102 USB-TTL\nUSB → laptop\n(mavlink-router)", fontsize=11)
        )
        d.add(elm.Line().at(uno.rx).to(cp.txd))
        d.add(elm.Line().at(uno.tx).to(cp.rxd))
        d.add(elm.Line().at(cp.cgnd).right().length(0.6))
        d.add(elm.Ground())

        def to_ground(text: str) -> None:
            d.add(elm.Line().right().length(0.6))
            g = d.add(elm.Ground())
            d.add(
                elm.Label()
                .at((g.start[0] + 0.9, g.start[1]))
                .label(text, halign="left", fontsize=11)
            )

        # ARM/INHIBIT switch: D3 to GND, the pull-up is inside the MCU (INPUT_PULLUP).
        d.add(elm.Line().at(uno.d3).right().length(1.5))
        d.add(elm.Switch().right().length(5.0))
        to_ground("ARM / INHIBIT (IC150)")

        # Six LEDs: pin -> 330 ohm -> LED anode, cathode to GND.
        for anchor, text in LEDS:
            d.add(elm.Line().at(getattr(uno, anchor)).right().length(1.5))
            d.add(elm.Resistor().right().label("330 Ω", fontsize=10))
            d.add(elm.LED().right())
            to_ground(text)

        d.add(elm.Line().at(uno.gnd).right().length(1.5))
        d.add(elm.Ground())

        d.add(
            elm.Label()
            .at((uno.gnd[0] - 5.6, uno.gnd[1] - 2.4))
            .label(
                "Toprak sembollerinin hepsi ortak GND'dir (UNO Q GND, CP2102 GND).\n"
                "Anahtar kapalı = D3 LOW = ARM; açık = iç pull-up ile HIGH = INHIBIT.\n"
                "LED'ler 5 mm kırmızı; akım ≈ (3,3 V − ~1,9 V) / 330 Ω ≈ 4 mA.\n"
                "Manevra → LED: tırman D6+D7, alçal D9+D10, sol D6+D9, sağ D7+D10; ret D8.\n"
                "Serial1: 115200 baud, MAVLink 2.",
                fontsize=10.5,
                halign="left",
            )
        )
        d.save(str(path), transparent=False, dpi=200)


if __name__ == "__main__":
    for ext in ("svg", "png", "pdf"):
        draw(OUT / f"{NAME}.{ext}")
        print(OUT / f"{NAME}.{ext}")
