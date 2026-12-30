# OAC Motus power board (v0.1)

A custom PCB for everything on the Motus side except the Robin E3 itself: USB-C PD input, the hold-up capacitors,
the supply-sense divider and the Iris link socket. It takes the place of the OAE board 1.0 in the mount
(same 80 x 75 mm outline, notch and three M3 holes) and replaces the PD trigger module, the loose D1/C1 hold-up stage
and the hand-wired divider and link breakout of [docs/wiring.md](../../../docs/wiring.md).

**Not built or tested yet.** v0.1 is the first order; check it on the bench before trusting it with the Robin.

The link socket carries **12-20 V (the jumper voltage), not USB**: never plug it into a computer or a phone (README safety note).

![Top](render-top.png)
![Iso](render-iso.png)

## What it does

```
USB-C PD IN (J1) -> CH224A asks for 12, 15 or 20 V (jumper J5)
  -> P-FET Q1 (on above about 8-10 V, slow start) -> D1 Schottky -> C1-C4 4 x 1000 uF hold-up + TVS -> +V
     +V -> J3 Robin power in (screw terminal)
     +V -> F2 2 A PTC -> J2 Iris link VBUS
     +V -> R7 100k / R8 10k -> J4 SENSE -> Robin J8 (supply sense)
     Robin PA2 / PA3 -> J4 -> 220 R (R5, R6) -> J2 D+ / D-
```

- **Voltage jumper J5.** One shunt on the row marked 12V, 15V or 20V (the 20V row is only a parking spot). R1 120 kΩ
  is always fitted, so with no shunt the board asks for **20 V**; a shunt adds R11 30.1k (24 kΩ, 12 V) or R10 105k
  (56 kΩ, 15 V) in parallel (CH224A table 5-1). Never fit two shunts (about 19.6 kΩ, not in the table). Change it
  with the charger unplugged.
  These three warnings (one shunt only, no shunt = 20 V, unplug to change) are printed next to J5. The hand-wired
  camera module's Mini-360 is meant for 15 V (see the Link note below); a camera module board is planned.
- **Fallback is unknown (bench check).** The CH224A datasheet does not say what happens when the charger has no
  level as high as asked: some CH224 boards drop to the next lower level (20 -> 15 V), others stay at 5 V.
- **On at any PD level from 12 V up, off at 5 V.** Q1 is not switched by the CH224A's PG (the datasheet does not
  say whether PG asserts after a fallback) but by VBUS itself: D4 (6.8 V zener) + R12 turn Q2 on above about 8-10 V,
  and Q2 pulls Q1's gate through R2 to -0.5 x VBUS (-6 V at 12 V, -10 V at 20 V): fully on, never half on. At 9 V
  (a fallback only) it is usually on, at worst partly on; the Robin needs 12 V or more anyway. The red LED (D3) shows the +V rail.
- **Slow start.** C9 + C10 (940 nF, gate to drain) make Q1 turn on over about 130 ms at 20 V, so the 4000 µF bank
  charges at about 0.6 A instead of tripping the charger (about 13 W peak and 0.8 J in Q1, about half of the
  AO4407A's single-pulse rating).
- **Hold-up.** 4000 µF rides through a dropout of about 40 ms at 12 V, 80 ms at 15 V and 150 ms at 20 V with 4.5 W
  (Iris and camera). Motus tracking roughly halves that. D1 stops the bank from emptying back into the charger.
- **Link.** J2 joins both USB-C contact rows, so the cable works either way round. CC is left open. F2 (2 A hold)
  guards the cable's VBUS. The link carries the jumper voltage: the camera module's Mini-360 takes about 23 V at
  most, so 20 V is in range but with little margin.

## Connectors

In the mount the board's right edge faces the AZ motor. The Robin hangs on that side, so its two connectors (J3, J4)
are there, in the middle of the edge; both USB-C sockets are on the opposite, open edge. **The two sockets look the same:** PD IN is the one near
the voltage jumper, IRIS LINK the one beside the capacitors.

| Ref | What | Pins |
|---|---|---|
| J1 | USB-C PD input (left edge, 1.5 mm out of the board so its mouth ends in the box wall), the same 16-pin socket as J2 | VBUS, GND, CC1/CC2 (D+/D- unused) |
| J4 | JST XH 4 pin to the Robin | 1 TX -> PA2 (NeoPixel header), 2 RX -> PA3 (J24), 3 GND, 4 SENSE -> J8 pin 1 |
| J3 | Screw terminal to the Robin's Power in | 1 +V (12/15/20 V), 2 GND |
| J5 | Voltage jumper, 2 x 3 pins | rows 12V, 15V, 20V (parking); no shunt = 20 V |
| J2 | Iris link USB-C (left edge) | VBUS +V, GND, D+ = Robin TX, D- = Robin RX |

## Test pads (bench bring-up)

Six labelled plated holes (2 mm pad, 1 mm hole) in the middle of the board take a probe tip, or a bent wire loop for a
clip. They are bare copper: nothing to buy or fit.

| Label | Net | Expect |
|---|---|---|
| GND | ground | reference for the others |
| LINK | Iris link VBUS (after F2) | same as +V |
| +V | output rail (after D1) | jumper voltage minus about 0.4 V |
| GATE | Q1 gate | about half of VBUS below VBUS when on; equal to VBUS when off |
| VBUS | charger voltage (J1) | 5 V before the PD request, then 12, 15 or 20 V |
| CFG1 | CH224A voltage set pin | unpowered, ohms to GND: about 120k (no shunt), 56k (15V), 24k (12V) |

First bring-up, with nothing on J2, J3 or J4: plug the charger, read VBUS, then +V, for each jumper position.

The 220 Ω resistors and both divider resistors are on this board: wire the Robin side straight, with no parts in the
leads. J8 pin 2 needs no wire (the grounds join through J3).

## Ordering (Robotistan PCB service)

Files in [00_fabrication/motus-power-board](../../00_fabrication/motus-power-board/), made by `build.py`; the order of steps for both
boards is in [00_fabrication](../../00_fabrication/README.md):

| File | For |
|---|---|
| `motus-power-board-v0.1-gerber.zip` | PCB: copper, mask, silk, paste, outline, Excellon drill (PTH and NPTH) |
| `motus-power-board-v0.1-stencil-top.zip` | Stencil, top only (all SMD parts are on top) |
| `motus-power-board-v0.1-bom.csv` | BOM, columns as in Robotistan's sample plus Quantity, RobotistanPro (LCSC) codes checked 2026-12-29 |
| `motus-power-board-v0.1-cpl.csv` | Pick and place, columns as in Robotistan's sample, mm from the board's lower-left corner (not the Gerber origin) |

PCB options: 2 layers, FR-4 1.6 mm, 1 oz, 80 x 75 mm, HASL lead-free (or ENIG), any colour. Smallest track 0.2 mm,
smallest gap 0.15 mm (the link socket's D+/D- only, 0.2 mm elsewhere), smallest drill 0.4 mm (vias).

- **CH224A ground:** its only ground is the pad under the chip (with three vias). Make sure it is soldered.

- **Ask for placement approval** if they assemble: rotations of the ESSOP-10, SOIC-8, SOT-23 and the two USB-C sockets often
  differ between KiCad and the assembler's library.
- **Buy separately:** one 2.54 mm jumper shunt for J5.
- **No main fuse:** the PD charger limits the current (it drops the output on a short); F2 still guards the link
  cable's VBUS.
- **Fine pitch:** J1 and J2 (16-pin USB-C, 20 V 5 A) have 0.5 mm pins; hand soldering them needs paste and hot air. Everything else is
  0805 or larger, or through-hole.
- The four 1000 µF capacitors lie flat: bend the leads 90° about 2 mm from the can, minus lead into the round pad.

## Height

Tallest part about 14 mm (J3 screw terminal; J5 with its shunt about 11 mm), the capacitors 12.5 mm. The OAE's own lids (`ESP_lid`,
`driver_lid`) are 21.5 and 19.5 mm tall, but whether they clear this layout is not checked; the box comes later.

## Rebuilding

`build.py` is the only source: parts, LCSC codes, placement, nets and silk are tables in it. It builds the board,
autoroutes it with Freerouting (ground then goes only through the pours on both layers, tied together by a grid of vias, one beside each
ground pad and one in any pour island left over), runs KiCad's DRC (must be 0 errors, 0 unconnected) and
writes the fab files and renders.

```
FREEROUTING_JAR=/path/to/freerouting-2.6.0.jar python3 hardware/01_electronics/motus-power-board/build.py
```

Needs KiCad 9 (`pcbnew` Python module, `kicad-cli`, footprint and 3D libraries) and Java for Freerouting. The
autorouter is not deterministic: a rebuild gives different tracks, so order from the committed files in `00_fabrication/`.
`--pads` prints every pad's position and net.

The 3D shape of the lying capacitors is a plain prism made by `build.py` (`3d/`); the two USB-C
sockets show GCT models (KiCad has no HRO model), close in size.
