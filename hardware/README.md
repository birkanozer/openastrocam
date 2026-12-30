# Hardware: folders, parts and their versions

Each folder in `01_electronics/` and `02_enclosures/` is one product. The folder, each PCB and each printed part have their own version, starting at v0.1.
This table is the list of the current ones.

| Folder | What is in it |
|---|---|
| [00_fabrication](00_fabrication/README.md) | what goes to the manufacturer and the parts shop, and how to order it |
| 01_electronics | the boards: KiCad file, the script that makes it, build guide |
| 02_enclosures | printed parts: OpenSCAD source, STL files beside it, print guide |

| Product | Version | PCBs and printed parts |
|---|---|---|
| [iris-board](01_electronics/iris-board/README.md) | v0.1 | PCB `iris-board` v0.1 |
| [motus-power-board](01_electronics/motus-power-board/README.md) | v0.1 | PCB `motus-power-board` v0.1 |
| [iris-box](02_enclosures/iris-box/README.md) | v0.1 | `base` v0.1, `lid` v0.1, `baffle` v0.1, `gauge` v0.1, `ring_25` v0.1, `ring_12.5` v0.1, `ring_8` v0.1, `depth_gauge_8` v0.1; drill jig `guide` v0.1, `plate` v0.1, `fit` v0.1 |
| [motus-box](02_enclosures/motus-box/README.md) | v0.1 | `lid` v0.1, `tray` v0.1, `cover` v0.1, `screen_front` v0.1, `screen_back` v0.1, `dock` v0.1 |
| [focus-mount](02_enclosures/focus-mount/README.md) | v0.1 | `bracket` v0.1, `motor_plate` v0.1, `knob_pulley` v0.1, `motor_pulley` v0.1 |

## Rules

- `00_fabrication/` is never edited by hand: each board's `build.py` writes its folder there, `order_bom.py` the merged parts list. The boards'
  own folders hold no second copy.
- A new folder, PCB or printed part starts at v0.1.
- The owner says when a version goes up. Until then a changed part or board keeps its number (nothing is ordered or in use yet).
- The version is in the name of every file that is printed or ordered: `lid-v0.1.stl`,
  `motus-power-board-v0.1-gerber.zip`. The new file replaces the old one; git keeps the old one.
- Every PCB has the same three-line name block on the silkscreen: `OpenAstroCam`, the board's name and version
  (`Iris camera module rev 0.1`), `github.com/birkanozer/openastrocam`.
- Every passive part (resistor, capacitor, inductor, ferrite bead, PTC fuse) has at least one alternative with the same footprint and value and
  equal or better ratings, in `00_fabrication/order_bom.py`; the script stops when one is missing.
  The merged order list has 5 spares of each passive part, none of the active parts.
- USB-C sockets on our PCBs are the 16-pin type (TYPE-C-31-M-12, LCSC C165948).
- Source files (`.scad`, `build.py`, `.kicad_pcb`) and folders keep their names without a version, so git can follow them.
- The same change updates this table and the folder's README.
