# snap-lut — Pythagorean Triple Snap Lookup Table for FPGA


## Meta

**Domain:** other
**Depends on:** —
**Depended by:** —
**Implements:** Pythagorean triple snap lookup table for FPGA BRAM — a few BRAM blocks, zero FP, determin...
**Related:** —


A few BRAM blocks. Zero floating point. Deterministic WCET.

Maps any angle to a nearest Pythagorean triple angle using a pre-computed
lookup table stored in FPGA block RAM. No CPU, no OS, no floating point unit.

## What It Does

- **1024-entry BRAM**: 10-bit angle input → snapped angle + triple_c + margin
- **Q4.12 fixed point**: no FP needed on the FPGA
- **65 Pythagorean triples** pre-computed by Python generator
- **Plain Verilog-2001**: compatible with yosys, nextpnr, any FPGA flow
- **C header included**: same LUT works on ESP32, STM32, or any MCU

## Utilization (iCE40UP5K)

| Resource | Used | Total | % |
|---|---|---|---|
| Logic cells | 54 | 5,280 | 1% |
| BRAM | 8 | 30 | 26% |
| DSP | 1 | 8 | 12% |

Three clocks from an angle to its answer, and a new angle can go in every clock. `result_valid` goes up together with its answer.

The module has more signals than the small package has pins, so place it inside your own design. On its own, `nextpnr` counts the parts and then stops for lack of pins. We have not run it on a board.

## Use Cases

- Snapping that takes the same number of clocks every time (not certified for anything)
- Robot arm workspace bounds (snap joint angles to safe manifold)
- Sonar beam steering (snap beam angles to Eisenstein lattice)
- Any application where floating point is unavailable or uncertifiable

## Quick Start

```bash
python3 generate_snap_table.py  # writes the two hex files and the C header
python3 test/check.py           # every angle through the Verilog (needs iverilog)
yosys synth_snap.ys             # synthesize for iCE40
```

In C, entry `i` is for the angle `i` × 2π / 1024:

```c
uint32_t entry = snap_lut[(angle_q4_12 * 20861u + 262144u) >> 19 & 1023];
uint16_t snapped = entry >> 16, c = entry & 0xFFFF;
```

## How near is it?

The table has 1,024 entries, one for each 0.35°. So the answer is the nearest triple, or one that is at most 0.34° further away. No angle is more than 3.1° from its answer. `is_safe` says that the entry's own angle is less than 0.05 rad (2.87°) away, which is so for all but 8 of the 1,024.

## Corrected in December 2026

Until then the FPGA module read the wrong entry: it used the angle's upper bits as the address, so 330° came out as 131°. It also raised `result_valid` one clock early, gave 0 as the margin, and never said `is_safe`. The table's triples were right, except that the four axes were missing (0° came out as 6°) and angles just below a full turn did not see the ones just above 0. The margins were 4,096 times too large, cut to 16 bits. If you copied the table or the header, take the new ones.

## Files

| File | Description |
|------|-------------|
| `generate_snap_table.py` | Python generator — computes triples, emits hex + C header |
| `snap_lut.v` | Verilog BRAM module with 1024-entry lookup |
| `constraint_snap_top.v` | Top-level wrapper for synthesis |
| `synth_snap.ys` | Yosys synthesis script |
| `test/` | Every angle, simulated and checked |
| `snap_lut.hex` | BRAM init: snapped angle + triple_c values |
| `snap_margin.hex` | BRAM init: snap margin (distance to nearest triple) |
| `snap_lut.h` | C header — same LUT data for MCU use |

## Composable With

- **[eisenstein-cuda](https://github.com/SuperInstance/eisenstein-cuda)**: same math, GPU version
- **[fleet-proto](https://github.com/SuperInstance/fleet-proto)**: same constraint types, Rust version
- **[cocapn-schemas](https://github.com/SuperInstance/cocapn-schemas)**: same tile format for PLATO publishing

## License

Apache 2.0
