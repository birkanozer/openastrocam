# m42 Motus power board v0.1: design

## Intent

The Motus side is a Robin E3 plus loose parts: a PD trigger module, the D1/C1 hold-up stage, a 3 A fuse, the
supply-sense divider on a plug and a USB-C breakout for the Iris link. The user wants these on one board, and the
Robin E3 (about 101 x 70 mm) does not fit the mount's electronics seat. The new board takes the OAE board 1.0's seat;
the Robin goes into a box that comes in a later milestone.

## User decisions (2026-12-29)

- First a perfboard, then (same day) a fully custom PCB in KiCad instead. No JLCPCB (customs); the board is ordered
  from Robotistan (PCB, stencil and assembly service, parts from LCSC by C code). SMD parts 0805 and larger allowed.
- Outline and holes of the OAE board 1.0 (80 x 75 mm, notch, three M3 holes), from its Gerber.
- Layout: the Robin's signal JST and power terminal on the right edge, which faces the AZ motor in the mount (the
  stepper cables are there and must stay short); PD input and Iris link socket on the left edge, where their plugs do
  not run into the Robin. TX/RX cross the board (about 8 cm at 115200 baud). The first layout had these edges swapped:
  the board fits the seat one way only, checked against the OAE STEP model.
- Hold-up capacitor size counted in the height: they lie flat.
- Deliverables: 3D renders, Gerber, stencil, BOM (and placement) for a quote.

## Approaches

1. Perfboard with the existing modules (first proposal, approved, then replaced by the user).
2. PCB with the same modules on headers: simple, but keeps two fragile boards on top of a PCB.
3. **PCB with the chips on the board (picked):** CH224A PD sink (CH224K is out of stock; the A is its pin-compatible
   successor, set with one resistor), USB-C sockets soldered down. Fewer parts, reproducible by other builders.

## Design calls made by Claude

- Voltage by a 2 x 3 jumper (user request: 12/15/20 V): 120k always on CFG1 (no shunt = 20 V, CFG1 never floats),
  a shunt adds 30.1k (12 V) or 105k (15 V) in parallel.
- A P-FET switched by VBUS itself (6.8 V zener + 2N7002, on above about 8-10 V, so a 12 V source sagging under load stays clear), not by the CH224A's PG: the
  datasheet does not say whether PG asserts after a fallback (the user's present module gets 15 V from a power bank
  when set to 20 V, and the board must stay on then). Gate driven fully on at any PD level from 12 V up. A 940 nF
  gate-drain capacitor gives a slow start (bank inrush about 0.6 A at 20 V, about half the AO4407A single-pulse rating). Values in `hardware/01_electronics/motus-power-board/build.py`.
- Hold-up 4 x 1000 µF 35 V 12.5 x 20 mm lying flat (Rubycon YXJ), SMBJ22A TVS (20 V-safe), B540C back-flow Schottky (SMC, 5 A),
  2 A PTC on the link's VBUS (user: the Iris draw may grow). The 3 A fuse (BLX-A holder) was dropped at the user's request: the PD charger's
  own current limit covers a short.
- One USB-C part for both sockets (user request): the 16-pin TYPE-C-31-M-12, rated 20 V 5 A (distributor listings),
  which the link needs for D+ and D-. The input uses only VBUS, GND and CC.
- One Python table drives the board, BOM and placement file; Freerouting routes, KiCad's DRC gates (0 errors,
  0 unconnected).

## Robin E3 box and screen case (draft 8, not printed)

`hardware/02_enclosures/motus-box/motus_box.scad`, six printed parts:

- `lid`: one piece over the power board and the Robin beside it, on the AZ motor side. Its four mount screws sit inside
  the wall corners. The front two go through the board's own holes; the rear two press on the board's edge with a foot.
- `tray`: open box, the Robin stands in it component side up drops in at the rear and is pushed forward.
  14 mm behind it take the supply cable (2 x 0.75 mm2) to J2, the power terminal that faces the rear. The lid
  screws onto four heat-set inserts in the top 7 mm of its walls. 26.5 mm high with the lid.
- `cover`: L-shaped, clips into the opening over and in front of the Robin's screen socket (J26). A 16 x 13 mm notch in
  its front lets the cable out sideways while it is closed; pulls off by hand to unplug the screen.
- `screen_front`, `screen_back`: hand-held case for the stock Ender 3 LCD (ENH12864Z-1) on its own ribbon. The screen is
  not fixed to the mount (user decision: touch the mount as little as possible while using it). Hanging hole, four 6 x 3
  mm magnets in the back. LCD sizes come from Creality's own CAD, not from a measured part.
- `dock`: four matching magnets on a V-block, strapped to a tripod leg with 20 mm hook-and-loop tape.

Checked against the OAE STEP model at 25-65 degrees latitude over the RA turn (1.6 mm at the closest); the telescope,
cables and tripod are not in that check.

Mechanical parts stay in OpenSCAD (user decision, 2026-12-30; Onshape's free API limit is too low). The Robin sits level
with the power board, 15 mm under the lid; the box is 26.5 mm high with its lid.

Sockets moved (user, 2026-12-30): the mount's own step (top 0.1 mm below the board, ends at board Y 45.8) reached under a
full-size plug in PD IN, so J1 went 4.5 mm to the rear (Y 42.0 -> 37.5; 2.5 mm free in the model). J3 and J4 went to the
middle of the right edge (Y 44.5 -> 27.0, 57.0 -> 39.5, pin 1), nearer to the Robin's supply terminal. J4's plug now sits
under the lid: take the lid off to unplug it. Their cables leave through one 29 mm opening in the lid's right wall.

The case does not fit the Ender 3 V2's colour screen, which the firmware does
not drive.

The board's three holes match the OAE board's drill file and sit concentric with the mount's screw bosses in the model.

## Left open

- No KiCad schematic: the netlist lives in `build.py` (README shows the signal path). A schematic can follow if the
  board is kept.
- Clearance under the OAE lids is not checked; the box milestone settles it.
- Bench checks on arrival: each jumper position with two chargers, 20 V asked of a charger without 20 V (falls
  back to 15 V or stays at 5 V?), a non-PD charger leaves the board off, inrush, dropout hold
  time, link to Iris.
- Six labelled THT test pads (GND, LINK, +V, GATE, VBUS, CFG1; 2 mm pad, 1 mm hole) in the board's free middle,
  added at the user's request before the order; not in the BOM or CPL.
