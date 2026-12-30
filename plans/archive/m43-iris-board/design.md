# m43 Camera module board v0.1: design

Status: approved by the user (2026-12-30); the final form below was agreed step by step the same day.

## Final form (2026-12-30, replaces every older size, ribbon, socket and box statement below)

- 58 x 58 mm, parts on one face, that face up toward the lid. The corner beside the antenna is cut away.
- The camera lies on the parts face, lens down through a round 8.3 mm hole in the exact middle; no extension, no fold. J5 is the top
  contact socket C262643 with pad = ribbon pin. Both heatsinks look at the lid.
- Measured by the user: barrel 7.9 mm, body 8.62 mm, body's far side to ribbon end 21.25 mm, so 16.94 mm from the lens centre.
- Screw holes 3.0 mm for M2 with 5 mm washers: 0.5 mm play to centre the lens. The lens hole stays round: a slot would take away the
  body's support and let light in.
- WiFi: module in the right-hand corner, because this module's antenna is fed on its right (Espressif hardware design guidelines);
  antenna outside the board, 15 mm free to its left, converters on the far side.
- NTC socket 16 mm from the heatsink's centre; its cable makes a U into the hole in the heatsink.
- Same small parts as the Motus power board where possible; both boards and one merged parts list are ordered together, both v0.1.
- Case: `hardware/02_enclosures/iris-box/`. The older camera boxes and the camera arm are dropped.

## Intent

One custom PCB replaces everything electrical in the camera module: the ESP32-S3 camera board, the Mini-360, the ULN2003
board, the link breakout, the motor socket and the loose filter parts. The ESP32-P4 / IMX290 idea is dropped (user,
2026-12-30: starting over costs too much time and money while a working system exists); the ESP32-S3 and the OV5640 stay.
The hand-wired module is the fallback until this board works (the m36 perfboard was dropped on 2026-12-30).

## User decisions (2026-12-30)

- ESP32-S3 + OV5640 stay. The board is new, on its own branch (`feature/m43-iris-board`).
- One edge: the ESP's own USB-C (OTG) and the microSD card. The opposite edge: the Motus link and the focus motor socket.
- The voltage converter is part of the board (the Mini-360 or another part).
- The camera socket is placed for a ribbon that leads away from the ESP32. A route around the board or a slot in it are both
  allowed.
- No LED that is always on. RX/TX LEDs can be cut off with a jumper. A power LED, if any, hangs on an ESP32 pin so the
  firmware sets its brightness and blinking.
- As small as possible, **exactly square or round**; then set to **55 x 55 mm**.
- **The ESP32's and the camera's heatsinks do not face each other.**
- A jig for the 3 mm hole through the centre of the camera's heatsink.
- **All parts on one face, on this and every later board**: the user solders by hand.
- Made by Robotistan, parts by LCSC code, SMD parts 0805 or larger (as m37).

## Goals

- 55 x 55 mm, exactly square, nothing but plugs sticking out. Every present pin assignment stays
  (`firmware/iris/include/boards/esp32s3_cam.hpp`), so today's firmware runs on it unchanged, apart from the LED.
- Solderable by hand: stencil and hot air or a hot plate for the fine parts, no hidden pins except the module's ground pad.
- Input range that suits the Motus power board's 12, 15 and 20 V.
- A wrong plug does not kill the board (below).

## Non-goals

- The box (`hardware/camera-cap/`): redrawn in a later step around the finished board. Its limits are inputs here.
- Changes to Motus, to the link protocol or to the Motus power board.
- Battery, charger, extra sensors, a second camera, PSRAM or flash other than the module's own.

## Anti-goals

- Light near the sensor: no LED lit without the firmware or the jumper.
- A camera that is noisier or less stable than on today's board.
- A board that only a factory can assemble.

## Approaches

1. Parts on both faces: about 43 x 42 mm. Smallest, but the user solders by hand. Dropped by the user.
2. **Bare ESP32-S3 module on the board, all parts on one face (picked by the user):** 55 x 55 mm.
3. A carrier for the present ESP32 board: least risk, but not smaller, and its connectors, LEDs and camera socket stay
   where they are.

Shape: square. A circle that holds the same parts would be larger (rough estimate, not laid out). A packing search over the KiCad
courtyards (0.6 mm gaps, ribbon fold zone inside the outline, converters away from antenna and camera socket) fitted 18 of 18
runs at 54 and at 55 mm, 12 of 18 at 53 and none at 52 or 51. Tracks are not drawn yet, so the board may still grow by a few millimetres; it stays
square. Above 58 mm the user decides again.

![Layout draft](layout-draft.svg)

![Section](section-draft.svg)

## Design

**Position in the box.** The camera is not on the board. It sits below the board's centre, on the optical axis, lens toward the eyepiece.
The component face looks at the back of the camera; the solder face, flat apart from through-hole legs, lies under the lid.
From the m36 stack: camera heatsink 5 mm, air 4 mm, ESP32 heatsink 6 mm, module 3.1 mm, so about 18 mm between the back
of the camera board and the component face.

**Ribbon.** The socket is centred on the camera axis, its mouth toward the free edge and 6.3 mm inside it. The 12.5 mm wide ribbon leaves the mouth,
turns 90 degrees down within those 6 mm (radius about 2.5 mm; the zone is 13 mm wide and holds no part), runs down 18 mm
and turns back to the camera. Shortest path about 45 mm. The user's ribbon is a 10 cm extension, 13 to 14 cm with the
joiner and the camera's own ribbon (2026-12-30): inside the 15 cm rule, but about 9 cm of it is slack. The box needs a slot for one flat S-fold and the
joiner along a side wall, as in m36, away from the antenna and the converters. The extension is tried and works; it changes neither the pin order nor the
contact side (user, 2026-12-30), so only the camera ribbon's own end decides the socket. The board gets a series resistor position on XCLK (22 to 33 ohm, at the ESP32). If the camera's own ribbon is that long, the 10 cm extension goes; if not, the box stores
its slack as m36 does. The rigid end of the ribbon should not stick out of the socket more than about 3 mm.
Measured by the user (2026-12-30): extension 100 mm long, 12.5 mm wide, rigid end about 8 mm, same end on both sides (stiffener on one face,
contacts on the other). About 4 to 5 mm of it stays outside, so it ends about 2 mm inside the board edge and the bend may stand up to about 1 mm
proud of the outline: the box gives it that room, the board does not change.

**Edges** (seen on the component face, antenna up): left USB-C and microSD, right link USB-C and motor JST, bottom camera
socket, top antenna. The antenna end sits in a notch in the top edge, cut 5 mm
wide on both sides of the module; the top 6 mm of the board carry no copper on any layer, no part and no metal screw. Espressif
asks for 15 mm of clearance all round, or the antenna outside the board; the square shape does not allow that, so WiFi strength is a bench
check with a limit (below). Three M2 holes, two at the bottom corners and one at the right below the antenna strip.

**Power.**

| Rail | From | Through | Feeds |
|---|---|---|---|
| VLINK 12-20 V | link USB-C | TVS SMBJ22A | 5 V converter, enabled from about 10 V up |
| V5 5.0 V | AP63205 (3.8-32 V in, 2 A, fixed 5 V) | | ULN2003A, motor, D1 |
| VSYS about 4.6 V | V5 through Schottky D1, USB VBUS through Schottky D2 | | 3.3 V converter |
| 3V3 | AP63203 (3.8-32 V in, 2 A, fixed 3.3 V) | | ESP32, microSD, camera regulators |
| CAM 2.8 V | ME6211C28 from 3V3 | | OV5640 AVDD (own filter) and DOVDD |
| CAM 1.5 V | ME6211C15 from 3V3 | | OV5640 DVDD |

- Fixed converters: no trimmer to set wrong. A converter instead of a linear 3.3 V regulator keeps about 0.6 W of heat away from the sensor.
- EN divider on the 5 V converter: on near 10 V, off near 9 V, so 5 V on the link socket starts nothing.
- D1, D2: 40 V, 3 A, low forward voltage (USB at 4.4 V must still leave 3.8 V). 1 k bleeder on V5 and one on USB VBUS against diode leakage.
- Input capacitors on VLINK, USB VBUS and VSYS are 50 V parts.
- D1 and D2 let USB and the link be plugged in at the same time; neither feeds the other. From USB alone everything runs except
  the motor. The rule "never both" in `CLAUDE.md` and `docs/wiring.md` changes for this board only after a bench test.

**Wrong plug.** The two USB-C sockets look the same. If the link cable (up to 20 V on VBUS, 3.3 V serial on D+/D-) goes into the ESP's USB socket,
D2 (40 V) and the 3.3 V converter (32 V) are meant to take it; a second TVS on USB VBUS limits the plug-in spike, the V5
bleeder keeps D1's leakage off the 5 V converter's feedback pin (6 V), and the USB protection part's supply pin goes to 3V3, never to VBUS.
The motor then has no supply and the link does not talk. This is a design aim until the bench check passes. The other way round, a charger or PC
in the link socket gives 5 V, below the 10 V enable. The link cable's Motus end in a computer stays forbidden
(README safety note). Silk: `USB` and `MOTUS 12-20V NOT USB`.

**Camera.** 24 pins, 0.5 mm. Pinout and rails as in Espressif's ESP32-S3-EYE schematic (V2.2, `FPC_24P_CAM`): 1 NC, 2 AGND, 3 SDA, 4 AVDD,
5 SCL, 6 RESET (10k to DOVDD), 7 VSYNC, 8 PWDN (10k to GND), 9 HREF, 10 DVDD, 11 DOVDD, 12 Y9, 13 XCLK, 14 Y8, 15 DGND, 16 Y7,
17 PCLK, 18 Y6, 19 Y2, 20 Y5, 21 Y3, 22 Y4, 23 NC, 24 NC. That board uses the same ESP32 pins for the camera as ours. A socket with contacts on both sides
takes the ribbon either way up, but **a ribbon put in the other way up swaps pin 1 and pin 24**, so pin 1 is
fixed from the user's own ribbon and extension before the order. SCCB pull-ups to DOVDD.
Power-up order: the 1.5 V regulator is enabled by 2.8 V, and 1 uF on RESET holds it past stable power. Ferrite bead and 10 uF before
the camera regulators. Pins 23 and 24 stay open: a module with its own lens motor would not focus, we focus with the stepper. Ribbon rule stays: 15 cm at most, extension included.

**Focus motor.** ULN2003A (SOIC-16) on V5, GPIO1, 14, 21, 47, JST-XH 5 side entry, the present colour order.

**Link.** VBUS, GND, D+ = GPIO41 (RX), D- = GPIO42 (TX); both contact rows joined, CC open; the 220 ohm resistors stay at the Motus end.

**USB.** GPIO19/20, two 5.1k CC resistors, ESD part. BOOT and RESET buttons, reachable with the box open.

**microSD.** GPIO38 CMD, 39 CLK, 40 D0 (1-bit), pull-ups on all data lines and CMD, push-push slot.

**Temperature sensor.** The divider of `docs/wiring.md` on GPIO2 with a JST XH 2-pin socket for the NTC (user, 2026-12-30).

**LEDs.**

| LED | Drive | Dark when |
|---|---|---|
| Power / status | GPIO48, PWM | the firmware does not drive it (also at boot and in reset) |
| RX, TX | 3V3 through one 2-pin jumper, sunk by the signal line, about 1 mA | the shunt is off (delivered state) |

LED active-high, module N16R8 only (GPIO48 is a 1.8 V pin on the N16R16V). LED firmware (small, its own task): one brightness setting, default 0; steady with a phone
connected, blinking without one, always dark during exposures. At 0 the pin is never touched, so one firmware image serves both boards: many
ESP32-S3 boards carry an addressable LED on GPIO48. PWM not on LEDC timer 0 / channel 0 (the camera clock uses them).

**Board.** Four layers, 1.6 mm, 1 oz: parts and signals, unbroken ground, power, signals. Reason: camera bus, antenna and two
switching converters within 55 mm. Converter loops, camera bus, USB pair and antenna area are placed and routed by hand, the
rest by Freerouting, as in m37. Labelled test pads: GND, VLINK, V5, VSYS, 3V3, 2V8, 1V5.

**Heat.** The 14 x 14 mm heatsink sits at the antenna end of the module's 15.8 x 17.6 mm shield, not in its middle. The camera's 9.17 x 9.17 x 5.3 mm
heatsink is on the optical axis, at the board's centre. Seen from the camera they are about 2 mm apart and nowhere overlap, so neither
blows or radiates straight at the other, and the box may later bring the two closer in height. The heatsink stays clear of the antenna.
antenna's feed side. The module's ground pad gets a windowed stencil opening. The user plans both a hot plate and hot air.

## Deliverables

`hardware/camera-cap/drill_jig.scad`: the jig for the NTC hole in the camera heatsink (done, not printed yet).

`hardware/01_electronics/iris-board/`: `build.py` (tables for parts, nets, placement; pipeline copied from m37's `build.py`), KiCad board, renders,
`hardware/00_fabrication/iris-board/` (Gerber, top stencil, BOM), README with a hand-assembly sheet: large parts drawing, soldering order, meter checks before
the first power-up. `docs/wiring.md` gets the board; the leak scan and the gate stay clean.

## Measure or check before the order

| What | How | Who |
|---|---|---|
| Pin 1 side of the camera ribbon | done 2026-12-30: at the EN/RST button's end of the present socket, contacts toward the board; J5 = C262643, top contact | user |
| The present board's camera rails | done 2026-12-30: pin 10 (DVDD) 1.5 V, pin 11 (DOVDD) 3.3 V; here DOVDD stays 2.8 V, as on the ESP32-S3-EYE | user |
| Length, width and rigid end of the camera's own ribbon | ruler | user |
| Motor plug colour order | done 2026-12-30: red on pin 5 with the plug's ribs up, as in S5B-XH-A-1; `RED 5V` and `BLUE` printed on both faces | user |
| Stock and exact part of every LCSC code (the 3.3 V converter was low, 646 on 2026-12-30) | lcsc.com on order day | Claude |
| Netlist against the datasheets, by an independent reviewer | before "order it" | Claude |

## Bench check on arrival

Rails without the ESP32 firmware, each of 12, 15 and 20 V; USB alone; both together; link cable in the USB socket at a current limit;
camera live view; 26 s dark frame noise at most 10 % above today's board; WiFi strength at most 6 dB below
today's board at the same place; SD write; motor. A failed limit means a rev B.

## Left to the builder

Exact placement and routing, passive values from the datasheets, the choice between equal parts, silk texts.
