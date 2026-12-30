# OAC Iris camera module board v0.1

One 58 x 58 mm board (the corner beside the antenna is cut away) for the camera module: ESP32-S3-WROOM-1-N16R8, camera socket, microSD, USB-C, the Motus link, the
focus motor driver and both voltage converters. It replaces the Freenove-type ESP32 board, the Mini-360, and the ULN2003
board.

**Not built or tested yet.** Do the meter checks below before the first power-up.

The MOTUS socket carries **12-20 V, not USB**: never plug it into a computer or a phone.

![Assembly drawing](../../00_fabrication/iris-board/assembly.svg)

The case is [hardware/02_enclosures/iris-box](../../02_enclosures/iris-box/README.md). The three 3 mm holes take M2 screws with 5 mm washers, so the board can shift 0.5 mm
every way until the lens is centred.

## Connectors and lights

| Ref | What | Note |
|---|---|---|
| J1 | USB-C (16-pin, like J2), ESP32 USB | flashing and console. **Not together with the link** until the bench check below passes (D1 and D2 are meant to allow it) |
| J2 | USB-C, Motus link | VBUS 12-20 V, D+ = Motus TX to GPIO41, D- = GPIO42 to Motus RX, CC open |
| J3 | JST XH 5 pin, focus motor | 1 blue, 2 pink, 3 yellow, 4 orange, 5 red (+5 V), printed `RED 5V` and `BLUE`. Checked against the user's plug and the S5B-XH-A-1 socket (slots up): the plug goes in one way, ribs up |
| J4 | JST XH 2 pin, NTC | 10k NTC to ground, GPIO2; either way round. Plug: XHP-2 |
| J5 | camera, 24 pin, 0.5 mm | pin 1 is marked; the mouth looks at the lens hole |
| SW1, SW2 | RESET (nearer the bottom edge), BOOT (above it) | |
| J6 | microSD | push-pull: the card stays about 4 mm out, pull it by hand |
| JP1 | RX/TX lights | shunt off = dark (normal). It cuts no power |
| LED1 | status | only GPIO48 drives it (high = on, PWM dims it). The firmware does not use it yet |

Supplies: link -> U2 (5 V, starts above about 10.3 V) -> D1 -> VSYS; USB -> D2 -> VSYS -> U3 (3.3 V). The motor runs only
from the link. U6 and U7 make the camera's 2.8 V and 1.5 V. Every rail has a test pad on the back.

## Order

The files are in [00_fabrication/iris-board](../../00_fabrication/iris-board/); the order of steps for both boards is in
[00_fabrication](../../00_fabrication/README.md).

- Robotistan PCB form: `iris-board-v0.1-gerber.zip`, **4 layers**, 58 x 58 mm, 1.6 mm, copper as in the table below, lead-free HASL or ENIG (ENIG is
  flatter for J5), **vias tented (covered with solder mask): required**, about 50 via rings lie close to solder pads. Layer order: F_Cu, In1_Cu, In2_Cu, B_Cu.
- Copper weight:

  | Layer | What it carries | Copper |
  |---|---|---|
  | F_Cu, B_Cu (outer) | parts, signals, supplies | 1 oz (35 µm) |
  | In1_Cu (inner) | ground plane | **0.5 oz (17 µm)** or 1 oz |
  | In2_Cu (inner) | 3.3 V area, 5 V and some signals | **0.5 oz (17 µm)** or 1 oz |

  0.5 oz is enough inside; take 1 oz if it costs the same. The tightest place is the 5 V track on In2 (0.6 mm wide at its narrowest):
  with the whole 0.75 A of the module in it, about 25 °C warmer than the board at 0.5 oz and 8 °C at 1 oz (calculated with IPC-2221, not measured).
- Top stencil: `iris-board-v0.1-stencil-top.zip`. No assembly service: every SMD part is on one face.
- Parts: `iris-board-v0.1-bom.csv` (quantities for one board; LCSC codes). Check stock on the day. Not in the list: one 2.54 mm shunt for JP1, the camera, the
  heatsinks. Both boards' parts in one list: `python3 hardware/00_fabrication/order_bom.py`.
- U1, **ESP32-S3-WROOM-1-N16R8**, was out of stock at robotistanpro.com and LCSC on 2026-12-30; e-komponent.com listed it. The exact name matters (N16R8: 16 MB flash,
  8 MB PSRAM; `-1`, not `-1U`, which has no antenna).

## The camera on this board

The camera lies on the component face, its lens barrel down through the 8.3 mm hole in the exact middle, heatsink up, and plugs into J5
**without an extension**. The ribbon's contacts look up, its stiffener lies toward the board, so J5 is the **top contact** socket
C262643 (AFC07-S24ECA-00). Measured on the user's camera (2026-12-30): body 8.62 mm square, barrel 7.9 mm wide and 4 mm long, 21.25 mm from
the body's far side to the ribbon's end. Another camera may differ: measure before you order.

After soldering J5, **before any power**, with the ribbon in: pins 2 and 15 read as ground, pin 10 does not. Pin 1 is at the end marked `1`. A ribbon
in mirrored order puts 1.5 V on the camera's ground and can destroy the camera or U7.

The ribbon has about 2 mm of slack, so it bows up a little and pushes the camera away from J5: hold the camera down while you centre the lens.

## Soldering order

1. Stencil and paste on the component face, then all SMD parts, small ones first, U1 last. Red pads in the drawing are pin 1,
   on diodes and LEDs the cathode (the stripe).
2. Hot plate from below, hot air from above, following the paste's own profile. Keep the air low near J5 and J6 (plastic).
3. Look at J5, J1, J2 and U2-U7 with a loupe; clear bridges with flux and braid.
4. By iron: the USB-C shell legs (big copper: preheat), J3, J4, JP1.
5. Leave the camera and the card out for the checks.

## Checks before and at the first power-up

| Step | Expect |
|---|---|
| No power: each test pad to GND | no short (VLINK, V5, VSYS, 3V3, 2V8, 1V5). V5 reads about 1 kΩ (R21), that is normal |
| J1 on a current-limited 5 V supply (200 mA), nothing else | VSYS about 4.7 V, 3V3 3.2-3.4 V, 2V8 2.7-2.9 V, 1V5 1.45-1.55 V, V5 near 0 V |
| J1 off, J2 on 12 V (300 mA limit) | V5 4.9-5.1 V, then the same rails |
| J2 on 15 V, then 20 V | the same; U2 and U3 stay touchable |
| J2 on 5 V | V5 stays off |
| J2 off, 20 V on J1 through a USB-C lead (a wrong plug, 300 mA limit) | V5 stays under 5.5 V, 3V3 stays 3.2-3.4 V |
| J2 on 15 V and 5 V on J1 together, no computer | no current flows back into either supply. Only then may both stay plugged |
| Then flash over J1, and only then the camera (power off) and the card | live view, card found. Save to the card during live view, and compare the WiFi range with the old board |

## Files

`build.py` holds the parts, nets, placement and hand-laid tracks and makes everything else; `check_netlist.py` states the circuit a
second time and compares. The router gives a different result on every run: order from the committed files in `00_fabrication/`, and use `--fab`
(not a rebuild) to write it again. A rebuild may also cut the 3V3 area on In2: measure it.

Design and reasons: `plans/archive/m43-iris-board/design.md`.
