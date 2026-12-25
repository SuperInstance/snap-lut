#!/usr/bin/env python3
"""Runs every angle through the Verilog and compares it with the plain answer.

    python3 test/check.py        needs iverilog
"""
import math, os, subprocess, sys, tempfile

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(here)
sys.path.insert(0, here)
import generate_snap_table as gen

TURN = 2 * math.pi
triples = gen.build_angle_database()


def apart(a, b):
    d = abs(a - b) % TURN
    return min(d, TURN - d)


# The files on disk are the ones the generator writes.
table = gen.generate_table(1024)
words = [int(l, 16) for l in open("snap_lut.hex") if not l.startswith("//")]
margins = [int(l, 16) for l in open("snap_margin.hex") if not l.startswith("//")]
assert words == [s << 16 | c for s, c, _ in table], "snap_lut.hex is not what the generator makes"
assert margins == [m for _, _, m in table], "snap_margin.hex is not what the generator makes"
header = open("snap_lut.h").read()
assert all(f"0x{w:08X}" in header for w in words), "snap_lut.h is not what the generator makes"

with tempfile.TemporaryDirectory() as tmp:
    sim = os.path.join(tmp, "sim")
    subprocess.run(["iverilog", "-g2001", "-Wall", "-o", sim, "test/every_angle_tb.v",
                    "constraint_snap_top.v", "snap_lut.v"], check=True)
    out = subprocess.run(["vvp", sim], check=True, capture_output=True, text=True).stdout
rows = [list(map(int, l.split())) for l in out.splitlines() if l[:1].isdigit()]
assert len(rows) == 25737, f"{len(rows)} answers for 25737 angles"

step = TURN / 1024
worst = 0.0
for raw, (snapped, c, safe, margin) in enumerate(rows):
    angle = raw / 4096
    best = min(apart(t, angle) for t, _ in triples)
    got = apart(snapped / 4096, angle)
    # An entry covers half a step to each side, so the answer can be the second
    # nearest, but never by more than one whole step.
    assert got <= best + step + 0.001, f"{math.degrees(angle):.2f} deg gave {snapped / 4096:.4f} rad"
    assert any(apart(t, snapped / 4096) < 0.0002 and tc == c for t, tc in triples)
    assert safe == (margin < 205)
    assert abs(margin / 4096 - got) <= step / 2 + 0.001
    worst = max(worst, got - best)
print(f"every one of {len(rows)} angles is right; at worst {math.degrees(worst):.2f} deg behind the nearest")
