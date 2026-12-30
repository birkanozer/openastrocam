# m36 Iris perfboard v0.1 and the camera box around it

Dropped 2026-12-30, never built: the m43 PCB (`hardware/01_electronics/iris-board/`) replaces it. Its files are removed.

## Intent

The camera module is a nest of loose boards and flying wires: the ESP32-S3 CAM, a Mini-360 buck, a ULN2003 board,
a USB-C breakout, the NTC divider and a JST socket, each with its own seat in `hardware/camera-cap/`. That is fragile
and hard for another builder to reproduce. v0.1 puts the electronics on one hand-built perfboard, with the ESP32
plugged into it, and redraws the box around that board. A custom PCB follows later (rev A), from what v0.1 teaches.

## Goals

- One double-sided, plated-hole perfboard (2.54 mm) carries everything electrical in the module; the ESP32 plugs into
  female headers on it: no wire goes to the ESP32.
- Builder-facing drawings as SVG: a hole-by-hole layout of both faces (parts, wires, cuts), a wiring table, and the box
  cross-sections. The user reads them on a phone: large type, no ASCII art.
- The box (`camera_cap.scad`) redrawn around the board, keeping the ring interface (balls, magnets, key, nose, light
  path) unchanged so the existing rings still fit.

## Non-goals

- The custom PCB (rev A). The Motus-side board (ZY12PDN PD trigger, D1/C1 hold-up, supply-sense divider): a later
  milestone.
- Firmware changes: pins stay as in `firmware/iris/include/boards/esp32s3_cam.hpp`.

## Anti-goals

- A box that tips off the eyepiece: heavier and taller than today's 51 g / 36 mm, so the tipping margin is computed
  and asserted.
- Light reaching the sensor through vents, ribbon slot or NTC wires.
- A user plugging the 15 V link cable into an ESP32 USB port.

## User requirements (from the conversation, 2026-12-23)

- Perfboard v0.1 first, PCB after. Both faces of the perfboard may carry parts.
- The ESP32 hangs upside down (component side toward the camera). Its FPC socket then faces the camera.
- Aluminium Raspberry Pi heatsinks: 14 x 14 mm on the ESP32's WROOM shield, 8.5 x 8.5 mm on the camera's back.
- Vents in the air gap between the ESP32 and the camera; the camera sits at the base of the box, in its own recess,
  shielded from light inside the box.
- The box sits on the eyepiece ring (magnets, balls, key) and is lifted off for eyepiece swaps; the focus motor stays
  on the focuser. Its cable plugs into the box from outside (JST-XH) without opening the box.
- The microSD card removable without opening the box, if possible.
- USB ports reachable but closed behind a cover so nothing is plugged in the wrong place (lowest priority).
- A series Schottky between the Mini-360 and the ESP32's 5 V pin (the user has spare diodes).

## Parts (from the user's links and public data; to be measured)

| Part | Data used | Source / status |
|---|---|---|
| ESP32-S3 N16R8 OV5640 board (Freenove ESP32-S3 WROOM clone) | about 57 x 28 mm including the antenna overhang; 2 x 20 pins at 2.54 mm, rows 25.4 mm apart; two USB-C at one end; FPC socket mid-board on the component side; microSD on the underside (end not known) | Freenove pinout and photo; shop photo. Measure: length, SD end, bridge chip |
| WROOM-1 module shield | 18 x 25.5 x 3.1 mm | Espressif datasheet |
| Heatsinks | 14 x 14 x h1, 8.5 x 8.5 x h2; h1 = 6, h2 = 5 assumed | user; heights to measure |
| OV5640 module | 8.5 mm square PCB, own FPC 40 mm | `camera_cap.scad` defaults |
| Female headers | 1 x 20, 8.5 mm body | standard |
| Perfboard | double-sided, plated, 2.54 mm, cut to size | assumed; user to confirm |
| Link socket | USB-C breakout (the present one) | `docs/wiring.md` |

## Approaches considered

1. **ESP32 on its own floor, a small perfboard on posts above it** (today's `driver = "dip"` grown): smallest box change,
   but eight wires still run to the ESP32. Dropped: the wires are the problem.
2. **ESP32 upright on headers, camera below (concept v1)**: the FPC socket faces away from the camera, the ribbon wraps
   the board. Dropped for 3.
3. **ESP32 upside down on headers under the perfboard, shared vented gap, camera at the base (the user's proposal)**:
   the socket faces the camera, both heatsinks face one vented gap, the perfboard sits under the lid.

Box shapes compared (2026-12-23, SVG panel): tower, L lying flat, L hanging beside the eyepiece, U wrapping it. U was
dropped (two boards bring about ten wires back), L-flat dropped by the user. **Both the tower and the L-hang are built
as variants of one model** (`shape = "tower" | "l_hang"`), on the same perfboard: the tower is universal (fits any
focuser), the L-hang is better balanced (centre of mass near the seat plane). The user picks after the drawings and a
test print.

- **tower**: the stack below, perfboard horizontal under the lid.
- **l_hang**: a small camera head on the axis (camera, its heatsink, vents), a top arm carrying the ribbon, and a leg
  that hangs beside the eyepiece: perfboard vertical with its long side tangential, perfboard on the outer face, the
  ESP32 inside with its heatsink toward a vented inner wall; link USB-C and JST at the bottom of the leg. Leg drop
  (default 40 mm), radial offset and angle (set with the ring's key) are parameters; the model asserts the drop does
  not reach the focuser height the user enters.

## Design

Tower stack, from the seat plane (u = 0) up; heights are estimates until the parts are measured, the model computes them:

| Layer | u (mm, approx.) |
|---|---|
| Nose and ring interface, unchanged | -7 to 0 |
| OV5640 in its pocket at the base, PCB at the island top as today | 0 to 1.5 |
| Camera heatsink (8.5 mm), through a fitted hole in the camera recess roof, foam-gasketed | 1.5 to 7 |
| Air gap with vents on all four walls (the telescope turns, there is no fixed "up") | 7 to 12 |
| ESP32 heatsink (14 mm) on the shield, ESP32 component side down | 12 to 21 |
| ESP32 PCB, then the female header bodies (8.5 mm) up to the perfboard | 21 to 31 |
| Perfboard, then its top-face parts (Mini-360, ULN2003A, JST, link breakout) | 31 to 41 |
| Lid | about 44 |

- **Light**: the camera recess is a closed cup in the floor. Three openings, each light-tight: the heatsink hole
  (closed-cell foam gasket around the heatsink base), the FPC slot (a labyrinth slot), the NTC leads (in the FPC slot,
  twisted pair). The ESP32's LEDs face the gap, outside the cup.
- **Ribbon**: the camera's own FPC does not reach the socket (user, 2026-12-23), so an extension is used: the user's
  10 cm one (camera FPC + extension about 14 cm, inside the 15 cm rule). The joiner board lies flat on the camera
  recess roof; the slack is laid in one flat S-fold in a slot along a side wall, out of the airflow between the two
  heatsinks and clear of the 15 V path. A 5 cm extension, if one is bought later, drops into the same path
  (the slack slot is a model parameter).
- **Perfboard faces**: top (toward the lid): Mini-360, ULN2003A DIP-16 soldered in, link USB-C breakout and JST-XH
  side-entry socket at the board edges by the walls. Underside, between the two header rows (8.5 mm of room over the
  ESP32's back): C3 100 uF lying down, C4 10 uF, D (series Schottky), NTC divider resistor and 100 nF, the 220 Ω is
  not needed here (it sits at the Motus end).
- **Power**: link VBUS 15 V → Mini-360 IN; Mini-360 OUT 5.1 V → ULN2003A COM and motor common, and through the
  Schottky → ESP32 5V pin. With only the ESP32's USB in a PC, the diode blocks back-feed into the Mini-360 and the
  ULN: no disconnection step. (Updates the rule in `CLAUDE.md` and `docs/wiring.md` for this board.)
  Added in t06: jumper JP1 between the diode's cathode (net `V5_D1`) and the ESP32 5V pin (`V5_ESP`); shunt off
  cuts the ESP32 off the Mini-360, so the USB console runs with the link connected.
- **Ports**: the link USB-C and the JST motor socket go out through one side wall; the two ESP32 USB-C ports face the
  end wall behind a screwed cover plate, so the link cable cannot reach them. The microSD slot gets a slot in the wall at
  whichever end the card leaves (a model parameter until measured).
- **Antenna**: the WROOM antenna end has no copper of the perfboard under it (the board is cut short there), no heatsink,
  no screw; plastic wall only.
- **Tipping** (both shapes): the model computes mass and centre of mass and asserts the magnets' holding moment is at least 3 x the weight moment, for the eyepiece horizontal and pointing up.
  The box tips about the line between two balls, 8 mm from the axis, and only the two magnets on the far side hold:
  about 0.10 N m at contact, about 0.06 N m with the 1.4 mm face gap (estimate). Weight moments (70 g): tower about
  0.014 / 0 N m (horizontal / up), L-hang about 0 / 0.011 N m. A cable tug is kept off the box by routing, not by
  magnets: sockets low on the box, cables clipped to the focuser with a slack loop.

## Deliverables

- `hardware/iris-board/`: `README.md` (build steps, parts list, checks), the layout source, generated SVGs (top face,
  bottom face, wiring table, box sections).
- `hardware/camera-cap/camera_cap.scad` and its README: the new interior (headers, perfboard posts, gap, vents, camera
  cup, port windows, ESP32 port cover, SD slot), the tipping assert; preview, exploded and section images.
- `docs/wiring.md`: the Iris section points at the board; the Schottky, the power rule, the board model (two USB-C;
  the bench native-USB note is checked on the real board, not corrected from a shop photo).

## Left to the builder

- The exact hole-by-hole placement, minimising jumpers, keeping the 15 V track short and away from the camera FPC.
- The SVG drawing tool: a small script that writes SVG from one parts-and-holes description, so the drawings and the
  model use the same numbers.

## Open (measure, not decide)

ESP32 board length and microSD end; heatsink heights; perfboard size and plating; OpenSCAD is not installed on this
Linux machine (install it, or render on Windows).

## Update 2026-12-23: tower only

The user picked the tower after comparing the model numbers: the L-hang balanced its weight better (tipping margin
about 13 against 7) but tipped at about 1 N of cable pull and, with straight plugs, reached about 57 mm below the
seat. The tower gets more holding force from more magnets at the seat; the printed rings are reprinted.
