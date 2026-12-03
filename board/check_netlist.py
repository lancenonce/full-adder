#!/usr/bin/env python3
"""Simulate the PCB's actual wiring and check it against the full-adder truth table.

The HDL testbenches prove the *design* is right. This proves the *board* is:
it reads layouts/default/default.kicad_pcb (written by `ato build`), finds which
net every chip pin is on, evaluates the 74HC gates from that wiring for all
8 input combinations, and compares S/COUT with a + b + cin.

It also checks that no logic input on any chip is left floating.

Usage:  python3 check_netlist.py [path/to/board.kicad_pcb]
"""

import itertools
import re
import sys
from pathlib import Path

PCB = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "layouts/default/default.kicad_pcb")

# Pinout shared by the 74HC08 / 74HC32 / 74HC86: four 2-input gates, (in1, in2) -> out.
QUAD_GATES = [("1", "2", "3"), ("4", "5", "6"), ("9", "10", "8"), ("12", "13", "11")]
GATE_FN = {
    "u_xor": lambda x, y: x ^ y,  # 74HC86
    "u_and": lambda x, y: x & y,  # 74HC08
    "u_or": lambda x, y: x | y,   # 74HC32
}


def read_pads(path: Path) -> dict[str, dict[str, str]]:
    """Map atopile address (e.g. 'u_xor') -> {pad number: net name}."""
    text = path.read_text()
    parts = {}
    for fp in re.split(r"\n\t\(footprint ", text)[1:]:
        addr = re.search(r'\(property "atopile_address" "([^"]+)"', fp)
        if not addr:
            continue
        parts[addr.group(1)] = {
            m.group(1): m.group(2)
            for m in re.finditer(r'\(pad "([^"]*)".*?\(net (?:\d+ )?"([^"]*)"\)', fp, re.S)
        }
    return parts


def simulate(parts, a, b, cin):
    """Evaluate every gate repeatedly until the nets settle."""
    nets = {"GND": 0, "VCC": 1, "A": a, "B": b, "CIN": cin}
    for _ in range(10):
        changed = False
        for chip, fn in GATE_FN.items():
            pads = parts[chip]
            for i1, i2, out in QUAD_GATES:
                n1, n2, no = pads[i1], pads[i2], pads[out]
                if n1 in nets and n2 in nets:
                    v = fn(nets[n1], nets[n2])
                    if nets.get(no) != v:
                        nets[no] = v
                        changed = True
        if not changed:
            break
    return nets


def main() -> int:
    parts = read_pads(PCB)
    errors = []

    # 1. Every gate input must sit on a net that is driven (a gate output, a rail,
    #    or a switch input) - a floating CMOS input misbehaves and draws current.
    outputs = {parts[c][o] for c in GATE_FN for _, _, o in QUAD_GATES}
    driven = outputs | {"GND", "VCC", "A", "B", "CIN"}
    for chip in GATE_FN:
        for i1, i2, _ in QUAD_GATES:
            for pin in (i1, i2):
                if parts[chip][pin] not in driven:
                    errors.append(f"{chip} pin {pin} is floating (net {parts[chip][pin]!r})")
        if parts[chip]["14"] != "VCC" or parts[chip]["7"] != "GND":
            errors.append(f"{chip} power pins wrong: 14={parts[chip]['14']} 7={parts[chip]['7']}")

    # 2. Truth table, from the board's real wiring.
    print(" a b cin | s cout | expected")
    for a, b, cin in itertools.product((0, 1), repeat=3):
        nets = simulate(parts, a, b, cin)
        s, cout = nets.get("S"), nets.get("COUT")
        want = a + b + cin
        ok = s is not None and cout is not None and 2 * cout + s == want
        print(f" {a} {b}  {cin}  | {s} {cout}    | {want}  {'ok' if ok else 'FAIL'}")
        if not ok:
            errors.append(f"a={a} b={b} cin={cin}: got s={s} cout={cout}, expected {want}")

    if errors:
        print("\n".join(["", "FAIL:"] + errors))
        return 1
    print("\nPASS: board wiring implements a full adder (all 8 cases, no floating inputs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
