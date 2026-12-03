#!/usr/bin/env python3
"""Draw a full-adder simulation (.vcd) as an SVG timing diagram.

No dependencies. Works with both simulators' output:
    Icarus Verilog  -> build/full_adder.vcd
    GHDL (VHDL)     -> build/full_adder_vhdl.vcd

Usage:  python3 wave_to_svg.py build/full_adder.vcd build/waveform_verilog.svg "Verilog (Icarus)"
"""

import sys
from html import escape

# Signals to draw, top to bottom, grouped: (group label, [signal names]).
# Inputs come from the testbench; internal wires live inside the `dut` scope.
GROUPS = [
    ("inputs", ["a", "b", "cin"]),
    ("internal", ["x1", "a1", "a2"]),
    ("outputs", ["s", "cout"]),
]
COLORS = {"inputs": "#2563eb", "internal": "#7c3aed", "outputs": "#059669"}

UNIT_TO_FS = {"fs": 1, "ps": 10**3, "ns": 10**6, "us": 10**9, "ms": 10**12, "s": 10**15}


def parse_vcd(path):
    """Return ({signal name: [(time_fs, '0'/'1'/'x')]}, time_of_last_change_fs)."""
    ids, waves = {}, {}
    timescale_fs, t, end = 1, 0, 0
    tokens = open(path).read().split()
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok == "$timescale":
            spec = ""
            i += 1
            while tokens[i] != "$end":
                spec += tokens[i]
                i += 1
            num = int("".join(c for c in spec if c.isdigit()))
            timescale_fs = num * UNIT_TO_FS[spec.lstrip("0123456789")]
        elif tok == "$var":
            # $var <type> <width> <id> <name> ... $end   (same name in tb and dut is fine:
            # both copies carry identical values)
            ids[tokens[i + 3]] = tokens[i + 4]
            while tokens[i] != "$end":
                i += 1
        elif tok[0] in "bBrR" and len(tok) > 1:
            i += 2  # multi-bit value "b0101 <id>": skip it and its id (not drawn)
            continue
        elif tok.startswith("#") and tok[1:].isdigit():
            t = int(tok[1:]) * timescale_fs
        elif tok[0] in "01xXzZ" and len(tok) > 1 and tok[1:] in ids:
            waves.setdefault(ids[tok[1:]], []).append((t, tok[0].lower()))
            end = max(end, t)  # last *change*: simulators differ on trailing timestamps
        i += 1
    return waves, end


def value_at(changes, t):
    v = "x"
    for ct, cv in changes:
        if ct > t:
            break
        v = cv
    return v


def draw(waves, last_change_fs, title):
    step_fs = 10 * UNIT_TO_FS["ns"]  # the testbench changes inputs every 10 ns
    steps = last_change_fs // step_fs + 1  # the last case starts at the last change
    end_fs = steps * step_fs
    left, top, col_w, row_h, hi = 110, 70, 64, 34, 20
    rows = sum(len(names) for _, names in GROUPS) + len(GROUPS) - 1
    width = left + steps * col_w + 30
    height = top + rows * row_h + 70  # footer lines go at height-12 and height+4
    height_total = height + 14
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height_total}" '
        f'font-family="Menlo, monospace" font-size="13">',
        f'<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="28" font-size="16" font-weight="bold">{escape(title)}: full adder, all 8 input cases</text>',
    ]
    # step columns, header: the input combination and the expected sum
    for k in range(steps):
        x = left + k * col_w
        if k % 2 == 0:
            out.append(f'<rect x="{x}" y="{top - 14}" width="{col_w}" height="{rows * row_h + 14}" fill="#f3f4f6"/>')
        t = k * step_fs + step_fs // 2
        a, b, c = (value_at(waves.get(n, []), t) for n in ("a", "b", "cin"))
        total = sum(int(v) for v in (a, b, c) if v in "01")
        out.append(f'<text x="{x + col_w / 2}" y="{top - 20}" text-anchor="middle" fill="#6b7280">={total}</text>')
    y = top
    for g, (group, names) in enumerate(GROUPS):
        if g:
            y += row_h  # gap between groups
        for name in names:
            changes = waves.get(name, [])
            base, high = y + hi + 4, y + 4
            out.append(f'<text x="{left - 12}" y="{base - 4}" text-anchor="end" fill="{COLORS[group]}">{name}</text>')
            pts, prev = [], None
            for k in range(steps + 1):
                t0 = k * step_fs
                v = value_at(changes, min(t0, end_fs - 1) if k == steps else t0)
                lvl = high if v == "1" else base
                x = left + k * col_w
                if prev is not None and prev != lvl:
                    pts.append((x, prev))
                pts.append((x, lvl))
                prev = lvl
                if k < steps:
                    out.append(f'<text x="{x + col_w / 2}" y="{base - 5}" text-anchor="middle" '
                               f'font-size="11" fill="#9ca3af">{v}</text>')
            path = " ".join(f"{px},{py}" for px, py in pts)
            out.append(f'<polyline points="{path}" fill="none" stroke="{COLORS[group]}" stroke-width="2"/>')
            y += row_h
    # time axis
    axis_y = y + 8
    out.append(f'<line x1="{left}" y1="{axis_y}" x2="{left + steps * col_w}" y2="{axis_y}" stroke="#9ca3af"/>')
    for k in range(steps + 1):
        x = left + k * col_w
        out.append(f'<line x1="{x}" y1="{axis_y}" x2="{x}" y2="{axis_y + 5}" stroke="#9ca3af"/>')
        out.append(f'<text x="{x}" y="{axis_y + 20}" text-anchor="middle" fill="#6b7280" font-size="11">{k * 10} ns</text>')
    out.append(f'<text x="{left}" y="{height - 12}" fill="#6b7280" font-size="11">'
               f'Each column is one input case; "=n" is a+b+cin.</text>')
    out.append(f'<text x="{left}" y="{height + 4}" fill="#6b7280" font-size="11">'
               f'Check: s is the 1s bit and cout the 2s bit of that sum.</text>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    vcd, svg, title = sys.argv[1:]
    waves, end = parse_vcd(vcd)
    missing = [n for _, names in GROUPS for n in names if n not in waves]
    if missing:
        sys.exit(f"{vcd}: signals not found: {', '.join(missing)}")
    open(svg, "w").write(draw(waves, end, title))
    print(f"wrote {svg}")


if __name__ == "__main__":
    main()
