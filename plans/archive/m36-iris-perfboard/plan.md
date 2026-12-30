# m36 Iris perfboard v0.1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan
> task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One hand-built perfboard for the camera module (ESP32 plugged in upside down, no wires to it), drawn hole by
hole as SVG, and the camera box redrawn around it in two shapes (tower, L-hang).

**Architecture:** One Python data file describes the board (holes, parts per face, wires, nets); a stdlib script
checks it against the pin map and draws the SVGs, like `tools/wiring_diagrams/diagrams.py`. The box stays one
OpenSCAD file with a `shape` parameter and asserts for fit, ribbon and tipping.

**Tech Stack:** Python 3 stdlib, `unittest` (`tools/tests/`), headless Chrome for PNGs, OpenSCAD 2021.01+.

**Spec:** `plans/m36-iris-perfboard/design.md`

**Estimate:** about 4 h elapsed (t01-t02 about 1.5 h, t03-t05 about 2.5 h; OpenSCAD renders are slow).

## Global Constraints

- Pins come from `firmware/iris/include/boards/esp32s3_cam.hpp` and `docs/wiring.md`: IN1 GPIO1, IN2 GPIO14,
  IN3 GPIO21, IN4 GPIO47, NTC GPIO2, Motus RX GPIO41 (link D+), Motus TX GPIO42 (link D-). No firmware change.
- Freenove ESP32-S3 WROOM header order (from Freenove's pinout, to be checked on the user's clone):
  left row, antenna end first: 3V3, EN, 4, 5, 6, 7, 15, 16, 17, 18, 8, 3, 46, 9, 10, 11, 12, 13, 14, 5V;
  right row: 43, 44, 1, 2, 42, 41, 40, 39, 38, 37, 36, 35, 0, 45, 48, 47, 21, 20, 19, GND. Rows 25.4 mm (10 holes) apart.
- Power: link VBUS 15 V → Mini-360 IN+; OUT+ 5.1 V → ULN2003A pin 9 (COM) and motor red (common); OUT+ → Schottky
  anode, cathode → ESP32 5V. One ground node (Mini-360 IN-/OUT-, ULN pin 8, ESP32 GND, link GND, NTC). C3 100 uF
  (+ to OUT+), C4 10 uF X7R across OUT. NTC: 10 kΩ 1 % 3V3→GPIO2, NTC GPIO2→GND, 100 nF GPIO2→GND at the pin.
- No 220 Ω on the data lines at this end (they sit at the Motus end).
- Public repo: no personal details (the gate's `leak_scan`). Records in English; SVG labels in English (wiki),
  the user's previews in Turkish are scratch only.
- Wiki rule: a change to the wiring updates `docs/wiki` (Hardware page) in the same change.
- Never move or rename the ring interface parameters (`ball_*`, `mag_*`, `seat_r`, `key_*`, `nose_*`, `lip_*`): the
  printed rings must still fit.

## Review Focus

1. The clone's header order differs from Freenove's → the README's first build step is a continuity/label check of
   both rows against the table, before soldering anything; the test pins the table to the hpp pins (t01).
2. Mini-360 output not set before the ESP32 is plugged in → README order: set 5.10 V with nothing fitted, seal the
   pot, then fit the ESP32 (t02).
3. Diode or C3 fitted backwards → the layout marks the band and the + lead on both faces; README check with a meter:
   ESP32 5V reads about 4.7-4.8 V, Mini-360 OUT reads 0 V with only the ESP32's USB plugged in (t02).
4. 15 V track next to the 3.3 V GPIO lines or the antenna → the checker refuses a VBUS hole within 2 holes of a GPIO
   net hole and any copper under the antenna zone (t01 test).
5. Box variants drift apart (a fix in tower missing in l_hang) → shared modules for the camera head, ring interface,
   board holder and tipping check; both shapes render in the t05 check (t03-t05).

---

### Task t01: Board description, checker and SVG drawing

**Files:**
- Create: `hardware/iris-board/board.py` (the data: board size in holes, parts with hole positions per face, wires,
  cut tracks if stripboard is ever used: no, plated pad-per-hole only), `tools/perfboard/layout.py` (checker + SVG)
- Create: `tools/tests/test_perfboard.py`
- Output: `hardware/iris-board/top.svg`, `bottom.svg` (+ `.png` with `--png`), `wiring-table.svg`

**Interfaces:**
- Produces: `layout.check(board) -> list[str]` (errors, empty = OK); `layout.nets(board) -> dict[str, set[Hole]]`;
  `python3 tools/perfboard/layout.py [--png]` writes the SVGs; `Hole = (col, row)` from the top-left, seen from the top.
  Constants `HEADER_LEFT`, `HEADER_RIGHT` (the order above), `BOARD_HOLES`, `ANTENNA_KEEPOUT` (rows of the board
  under the WROOM antenna).

- [ ] **Step 1: tests** in `tools/tests/test_perfboard.py`:
  `test_header_order_matches_pin_map` (every GPIO in the hpp `OAC_FOCUS_IN*`, `OAC_CAM_TEMP_PIN`, `OAC_MOTUS_RX/TX`
  is on the header at the net the board gives it); `test_expected_nets` (nets `VBUS15`, `V5`, `V5_ESP`, `GND`, `3V3`,
  `IN1..IN4`, `NTC`, `RX`, `TX`, `OUT1..OUT4` each connect exactly the pins listed in Global Constraints);
  `test_no_hole_used_twice`; `test_vbus_keeps_distance` (no `VBUS15` hole within 2 holes of a GPIO net);
  `test_antenna_keepout`; `test_svgs_up_to_date` (committed SVGs equal fresh output).
- [ ] **Step 2:** run `python3 -m unittest tools.tests.test_perfboard -v`: FAIL (no module).
- [ ] **Step 3:** write `board.py` and `layout.py`. Placement: the design's faces (top: Mini-360, ULN2003A DIP-16,
  link USB-C breakout, JST-XH side entry at the edges; underside between the header rows: C3 lying, C4, Schottky,
  10 kΩ, 100 nF, NTC 2-pin header). Short wires, the 15 V path at the board edge. Drawing: hole grid, both faces
  (bottom mirrored and labelled "seen from below"), parts as outlines with pin 1 / + / band marks, wires coloured by
  net with a legend, large type for a phone.
- [ ] **Step 4:** tests PASS; render PNGs with `--png` and look at them.
- [ ] **Step 5:** commit `feat(iris-board): perfboard layout, checker and drawings`.

### Task t02: Build guide and wiring docs

**Files:**
- Create: `hardware/iris-board/README.md`
- Modify: `docs/wiring.md` (Iris section: the board, the Schottky, the power rule, two USB-C on the board model,
  the native-USB note kept and marked "check on the real board"), `docs/wiki/Hardware.md`, and the Mini-360 lines in
  `docs/wiki/Onboarding.md`, `Troubleshooting.md`, `Advanced-Usage.md` (same change), `CLAUDE.md` (the "Mini-360 must be disconnected" rule: not needed with the board's
  diode, still needed for a hand-wired module)

- [ ] **Step 1:** README: parts list (with the user's parts: Freenove-clone ESP32-S3 N16R8 OV5640, 14 x 14 and
  8.5 x 8.5 heatsinks, 10 cm FPC extension, Schottky), tools, build order (header check, Mini-360 set and sealed,
  power parts, meter checks of the Review Focus, then ULN, NTC, connectors, ESP32 last), the SVGs, what v0.1 is for
  (input to the rev A PCB).
- [ ] **Step 2:** docs edits as listed; `python3 tools/leak_scan.py --repo` clean; `tools/tests` pass.
- [ ] **Step 3:** commit `docs(iris-board): build guide; wiring for the board`.

### Task t03: OpenSCAD on Linux, tower shape

**Files:** Modify: `hardware/camera-cap/camera_cap.scad`

**Interfaces:**
- Produces: `shape = "tower" | "l_hang" | "legacy"` (legacy = today's interior, kept until the user drops it);
  modules `camera_head()`, `board_stack()` (perfboard + headers + ESP32 + heatsinks, oriented by the caller),
  function `tipping_margin(shape) -> [horizontal, up]`; new parameters `esp_len = 57`, `esp_wid = 28`,
  `hdr_h = 8.5`, `hs_esp = [14, 14, 6]`, `hs_cam = [8.5, 8.5, 5]`, `perf = [cols, rows]` (from t01), `sd_end`,
  `fpc_ext = 100`, `cable_tug = 0` (reported, not asserted).

- [ ] **Step 1:** install OpenSCAD (`sudo apt install openscad`; ask the user to run it with `!` if sudo prompts);
  render today's assembly once and compare with `preview.png` (no change yet).
- [ ] **Step 2:** tower interior per the design's stack table: camera cup with heatsink hole and gasket groove, FPC
  labyrinth slot and slack slot, vents on all four walls of the gap, board posts, ESP32 USB window with a screwed
  cover, link USB-C and JST windows low on a side wall, SD slot at `sd_end`, antenna end free of screws.
- [ ] **Step 3:** asserts: parts do not intersect (the existing `clash` self-test covers the new parts), ribbon length
  ≥ path + margin, tipping margin ≥ 3 for both orientations (2 balls' chord at `seat_r/2`, 2 magnets, `mag_pull`
  parameter with the face gap).
- [ ] **Step 4:** `openscad -o /tmp/t.stl -D 'shape="tower"' -D 'part="module_base"'` and the `clash` part render
  without assert errors; commit.

### Task t04: tower only, more magnets (re-scoped 2026-12-23)

User decision: the tower is the box; the L-hang is dropped (a straight plug hangs it ~57 mm below the seat, and
about 1 N of cable pull tips it). More magnets at the seat instead. Brief: `.progress/` brief-t04b. The steps below
are the original L-hang task, kept for the record.

#### Original: L-hang shape

**Files:** Modify: `hardware/camera-cap/camera_cap.scad`

- [ ] **Step 1:** `shape = "l_hang"`: camera head on the axis (reuses `camera_head()`), top arm, leg with the board
  vertical (long side tangential), vents on the inner wall and the bottom, sockets at the leg's bottom; parameters
  `leg_drop = 40`, `leg_gap = 4` (to the ring sleeve), `focuser_top` (the user's measure; assert the leg clears it).
- [ ] **Step 2:** the lid / service access for the leg (opens on the outer face); tipping and ribbon asserts pass.
- [ ] **Step 3:** both shapes render `module_base`, `module_lid`, `assembly`, `clash`; commit.

### Task t05: Renders and camera-cap README

**Files:** Modify: `hardware/camera-cap/README.md`, its PNGs (`preview`, `exploded`, `section`, per shape:
`preview-tower.png`, `preview-lhang.png`, `section-tower.png`, `section-lhang.png`)

- [ ] **Step 1:** renders for both shapes; README: the two shapes and when to pick each, parts list (heatsinks,
  gasket foam, FPC extension), print and assembly order, tipping numbers from the model, the measurements still owed.
- [ ] **Step 2:** `python3 tools/check_images.py` passes; commit.

## Not in this milestone

Custom PCB (rev A); the Motus-side board (ZY12PDN, D1/C1, supply sense); measured values (ESP32 length, SD end,
heatsink heights, focuser clearance) replace the defaults when the user sends them.
