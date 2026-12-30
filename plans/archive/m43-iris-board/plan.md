# m43 Camera module board Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A 55 x 55 mm, four-layer, one-face board that replaces the ESP32 camera board and its loose modules, ready to order.

**Architecture:** One Python table (`hardware/01_electronics/iris-board/build.py`) holds parts, nets and placement and drives KiCad headless. The pipeline is
copied from m37's `build.py` and extended to four layers. A separate netlist check states the circuit a second time, from the datasheets.

**Tech Stack:** KiCad 9 `pcbnew` with the system `python3`, `kicad-cli`, Freerouting 2.6.0 (`FREEROUTING_JAR`).

**Spec:** [design.md](design.md)

**Execution:** native (one script, every task builds on the one before), then one fresh Opus review of netlist and layout.

## Global Constraints

- 55 x 55 mm, exactly square; only plug mouths stick out. Four layers: parts and signals, ground, power, signals. 1.6 mm, 1 oz.
- All parts on the top face. SMD passives 0805 or larger. Track/gap 0.2/0.2 mm, 0.15 mm gap only at 0.5 mm pitch pins; via 0.8/0.4 mm;
  copper to edge 0.3 mm.
- GPIO map of `firmware/iris/include/boards/esp32s3_cam.hpp`, unchanged. Only addition: status LED on GPIO48.
- Top 6 mm: no copper on any layer, no part, no metal screw.
- Converters at least 7 mm from the camera socket. No part in the 13 x 6 mm ribbon zone at the bottom edge.
- Every part has an LCSC code in stock on the day the BOM is written.
- No personal details in tracked files.

## Part changes against the design (stock on 2026-12-30)

| Design | Now | Why |
|---|---|---|
| AP63203 (fixed 3.3 V) | AP63200WU-7, C2071868, with a feedback divider | AP63203 is out of stock |
| Hirose DM3AT microSD | Molex 104031-0811, C585350 | out of stock; the Molex part is thinner (1.42 mm) |
| ESP32-S3-WROOM-1-N16R8, C2913202 | same part, bought where it is in stock | 0 at LCSC on this day |
| Camera socket | JUSHUO AFC07 series: `-FCA` bottom contact or `-ECA` top contact | the ribbon photos decide |

## Review Focus

- Link cable in the ESP's USB socket (20 V): no part past its absolute maximum.
- USB alone at 4.4 V: 3.3 V still in regulation.
- 5 V on the link socket: the 5 V converter stays off.
- Ribbon put in the other way up: no supply pin meets a supply of another voltage or ground without a limit; if it does, say so in the README.
- First power-up with no firmware: every LED dark, motor coils off.

## Tasks

### Task 1: Circuit table and netlist check

**Files:** Create `hardware/01_electronics/iris-board/build.py` (tables, `make_board`), `hardware/01_electronics/iris-board/check_netlist.py`.

**Produces:** `PARTS` (list of dicts `ref, fp, val, lcsc, mpn, comment, pads`), `PLACE`, `make_board() -> (board, fps, net)`.

- [ ] `check_netlist.py` first: `EXPECT = {net: {(ref, pad), ...}}` from the datasheets for ESP32, camera socket, both USB-C, both converters,
  both camera regulators, microSD, ULN2003A, motor socket. It asserts equality both ways, no net with one pad, and the
  GPIO numbers parsed from `esp32s3_cam.hpp`.
- [ ] Run it: fails, no `build.py`.
- [ ] Write the tables. Values from the datasheets, the source in a comment beside each.
- [ ] `python3 hardware/01_electronics/iris-board/check_netlist.py` prints `netlist OK`. Commit.

### Task 2: Placement

- [ ] Fill `PLACE`, outline with the antenna notch, holes, silk, test pads, keep-out zones.
- [ ] `check_place()` in `build.py`: no courtyard overlap, nothing in the ribbon zone or the antenna strip, converters 7 mm from the camera socket,
  heatsink squares at least 1.5 mm apart. It fails the build.
- [ ] Render top and iso, look at them, send them to the user. Commit.

### Task 3: Routing

- [ ] Hand-placed and locked: converter loops, USB pair, ground and power planes, antenna keep-out. The rest by Freerouting.
- [ ] `python3 build.py`: DRC 0 violations, 0 unconnected. Look at all four copper layers.
- [ ] Camera bus: longest minus shortest at most 25 mm, no track under a converter's inductor. Commit.

### Task 4: Review and order files

- [ ] Fresh Opus reviewer: netlist against datasheets, layout against the datasheets' layout rules, Review Focus list. Fix, repeat the DRC.
- [ ] `hardware/00_fabrication/iris-board/`: Gerber zip, top stencil, BOM. Renders. README with order form values, hand-assembly sheet, meter checks before
  power, measure-before-order list. `docs/wiring.md` gets the board.
- [ ] `bash tools/gate.sh` through a test-running delegate. Commit. The user orders, after the ribbon check.
