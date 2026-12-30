# Iris box: the case for the camera module PCB (v0.1)

![Box and lid, the lid lifted](box.png)

Holds the board from [hardware/01_electronics/iris-board](../../01_electronics/iris-board/README.md) flat, parts up, with the camera's lens looking down into the
eyepiece. A ring stays on each eyepiece; the box snaps onto it with magnets and always lands in the same place (three balls in three
grooves). Source: `iris_box.scad`. Not printed or tested yet.

## Parts

| File | Qty | What |
|---|---|---|
| `base` | 1 | The box |
| `lid` | 1 | With vents; four pins press the camera's heatsink down |
| `baffle` | 1 | Disc over the opening in the floor, around the lens: stops light and keeps a metal eyepiece off the solder |
| `gauge` | 1 | Centres the lens while you tighten the board; not part of the box |
| `ring_25`, `ring_12.5`, `ring_8` | 1 per eyepiece | Clamped on the eyepiece with three M3 screws |
| `depth_gauge_8` | 1 | Sets how deep the 8 mm eyepiece sits in its ring; the other two rings have their own stop |

To buy: 4 M2 x 8 screws (lid), 3 M2 x 5 screws with 5 mm washers (board), 3 steel balls 5 mm, 5 magnets 8 x 3 mm for the box and 5
per ring, 3 M3 x 12 thumbscrews and 3 M3 nuts per ring, 1 mm closed-cell foam, epoxy.

## Before printing

Measure your eyepieces: outer diameter where the ring grips, how far the eye lens lies below the rim, and the eye relief with the
Barlow in place. Put them into `tab` at the top of the source. The values there now (33 mm, 3 mm, 18/9/5 mm) are not measured:
**do not print the rings before that**. The box itself does not depend on them.

Eye relief: hold paper behind the eyepiece on a bright distant scene and find the distance where the bright disc is smallest.

## Printing

Matte black PETG, 0.2 mm layers, 4 perimeters. All files are in print position. Only `base` has bridges (the windows).

- `base`: open side up. `lid`: outer face down. `ring`: seat with the grooves up; slide the M3 nuts in from below.

```
openscad -o base-v0.1.stl -D 'part="base"' iris_box.scad
openscad -o ring_12.5-v0.1.stl -D 'part="ring"' -D eyepiece=12.5 iris_box.scad
```

## Assembly

1. **Trim** the legs of the through-hole parts under the board to 2 mm or less.
2. **Balls and magnets.** Glue the balls into the three small pockets in the box's underside until they touch the bottom of the
   pocket. Mark one pole on every magnet: marked face up in the ring, marked face into the box. Try each pair before the glue sets: it
   must pull.
3. **Baffle.** Glue it on the floor, inside the box, centred over the opening.
4. **Camera on the board.** Heatsink on the camera, lens down through the board's hole, ribbon into J5. Then the NTC: its cable makes a
   U above the heatsink and enters the hole in its middle. Keep the cable away from the ESP32's antenna.
5. **Board into the box**, screws only finger-tight. Push `gauge` into the opening from below until it stops: it takes the lens. Tighten the
   three screws, pull the gauge out.
6. **Foam.** A 1 mm foam pad on the tip of each of the lid's four pins. Close the lid: the pins must touch the heatsink lightly and stay
   off the NTC cable.
7. **Ring on the eyepiece**: against the stop, or with `depth_gauge_8` for the 8 mm eyepiece. Tighten the three screws evenly.

The microSD card is gripped from above and below through its window. No metal or magnet belongs near the antenna corner.

## Drill jig for the camera's heatsink

`drill_jig.scad` guides a 3 mm drill through the middle of the 9.17 x 9.17 x 5.3 mm heatsink, for the NTC.

1. Print `fit` first: the heatsink must slide in without play (`hs_clr` changes it). Then `guide` (pocket up) and `plate`.
2. Peel off the thermal tape. Heatsink into the pocket, flat base first, fins out. Screw the plate on with two M3 x 16.
3. Clamp the jig, guide up. Drill slowly with a drop of oil and lift often.
4. Deburr the flat side, wash off oil and chips. Cut the same hole into the tape. Never drill with the heatsink on the camera.
