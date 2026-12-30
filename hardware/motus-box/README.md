# Motus box (v0.1): lid, Robin E3 tray and screen case

**Prototype, not printed or tried on a mount yet.** Parametric OpenSCAD model `motus_box.scad`; print files in `stl/`
(`<part>-v<version>.stl`), already
turned for the bed. The lid covers the Motus power board (`../motus-power-board/`) in the OAE mount and the box beside it, on the
AZ motor side, that holds the MKS Robin E3.

![lid, tray and cover on the mount](preview.png)

| Part | Version | What | Supports |
|---|---|---|---|
| `lid` | v0.1 | one piece over the power board and the Robin (about 177 x 120 mm) | none; top face on the bed |
| `tray` | v0.1 | open box, the Robin lies in it component side up | none |
| `cover` | v0.1 | clip-in cover over the Robin's screen socket, with a cable notch | none |
| `screen_front`, `screen_back` | v0.1 | hand-held case for the stock Ender 3 LCD (ENH12864Z-1), not the V2's colour screen | none |
| `dock` | v0.1 | magnet plate for the case, strapped to a tripod leg (20 mm strap) | none |

Hardware: 8 M3 heat-set inserts (4 mm holes): 4 in the tray, 4 in `screen_back`. Lid to mount: M3 x 16 (front left), M3 x 20
(front right), 2 M3 x 12 (rear). Lid to tray: 4 M3 x 8, their heads stand on the lid. Robin: 5 M3 x 6. LCD: 4 M3 x 10. Case: 4 M3 x 8 countersunk.
8 magnets 6 x 3 mm, half in the case and half in the dock: check the polarity before the glue sets.

Order: Robin into the tray (from the rear, then forward), its cables, the board's cables (J4's plug sits under the lid), lid.
The lid goes on at a slant: hook its two USB-C holes over the board's sockets with the Robin side about 4 mm higher and the lid
0.4 mm to the left, then lower that side. Straight down it does not pass the sockets.
Keep the TX/RX/GND wires twisted together and apart from the motor cables; cross those at a right angle.

Checked against the OAE STEP model at 25-65 degrees latitude: nothing touches, 1.7 mm at the closest. The
telescope, cables and tripod are not in that check.
