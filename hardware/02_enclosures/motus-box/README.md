# Motus box (v0.1): lid, Robin E3 tray and screen case

**Prototype, not printed or tried on a mount yet.** Parametric OpenSCAD model `motus_box.scad`; print files in `stl/`
(`<part>-v<version>.stl`), already
turned for the bed. The lid covers the Motus power board (`../../01_electronics/motus-power-board/`) in the OAE mount and the box beside it, on the
AZ motor side, that holds the MKS Robin E3.

![lid, tray and cover on the mount](preview.png)

| Part | Version | What | Supports |
|---|---|---|---|
| `lid` | v0.1 | one piece over the power board and the Robin (about 177 x 120 mm) | none; top face on the bed |
| `tray` | v0.1 | open box, the Robin lies in it component side up | none |
| `cover` | v0.1 | clip-in cover over the Robin's screen socket, with a cable notch | none |
| `screen_front`, `screen_back` | v0.1 | hand-held case for the stock Ender 3 LCD (ENH12864Z-1), not the V2's colour screen | none |
| `dock` | v0.1 | magnet plate for the case, strapped to a tripod leg (20 mm strap) | none |

`motus_box.scad` opens as the whole assembly (`show = "assembly"`; `explode = 40` takes it apart). The STL files are exports of it.
Print `lid`, `tray` and `cover` from the same state of the file: their heights belong together.

## Screws

| Where | Screw | Into |
|---|---|---|
| Robin to tray | 5 M3 x 6 | the plastic posts, they cut their own thread |
| Lid to mount, front (through the power board) | 2 M3 x 20 | the mount's holes |
| Lid to mount, rear | 2 M3 x 12 | the mount's holes |
| Lid to tray | 4 M3 x 8, heads on top of the lid | 4 M3 heat-set inserts in the tray (4 mm holes, 7 mm deep) |
| LCD to `screen_front` | 4 M3 x 10 | the plastic posts |
| `screen_front` to `screen_back` | 4 M3 x 8 countersunk | 4 M3 heat-set inserts in `screen_back` |

Heads of the lid's mount screws: 6 mm wide at most. The mount's four holes are 4.2 mm wide in the OAE model, the size for M3 heat-set inserts;
if yours are empty, put inserts of at most 5 mm in. The holes end 7.7 mm (front) and 10.2 mm (rear) below the power
board's top face: longer screws do not clamp the lid.

8 magnets 6 x 3 mm, half in the case and half in the dock: check the polarity before the glue sets.

## Assembly

Pictures: [wiki](../../../docs/wiki/Hardware.md#motus-box-for-the-board-and-the-robin-e3-v01-prototype).

1. Heat-set inserts into the tray. Robin into the tray (from the rear, then forward), 5 M3 x 6. No solder tail under it may be longer than 2.5 mm.
2. Power board into the mount, then the cables between the two (J4's plug sits under the lid). They pass through the open side of the
   lid, over the tray's half-height wall; the Robin's supply cable leaves the tray through its own 10 mm slot in that wall, goes under the AZ motor and
   under the lid's rear rib, then up between the mount and the tray to the power board. A 7 mm cable hangs about 5 mm below the mount's base
   there, still above the Arca plate's underside. The motor and the tray are only 2.5 mm apart, it does not fit between them.
   From the Robin's underside to the lid's there are 25 mm, 19 mm under the stiffening ribs (none over the screw terminals, 20 mm high). The supply goes to the Robin's J2, the terminal that faces the rear: the PWR pair of J3
   next to it opens towards the tray's long wall, less than 1 mm away.
3. Lid onto the mount, 4 screws. Tray up against the lid, 4 M3 x 8. Cover last.

The lid goes on at a slant: hook its two USB-C holes over the board's sockets with the Robin side about 4 mm higher and the lid
0.4 mm to the left, then lower that side. Straight down it does not pass the sockets.
Keep the TX/RX/GND wires twisted together and apart from the motor cables; cross those at a right angle.

Checked against the OAE STEP model at 25-65 degrees latitude: nothing touches: 1.9 mm to the moving parts, 1.7 mm to the fixed ones at the closest. The
telescope, cables and tripod are not in that check.
