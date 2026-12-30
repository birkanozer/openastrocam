# Hardware: folders, parts and their versions

Each folder is one product. The folder, each PCB and each printed part have their own version, starting at v0.1.
This table is the list of the current ones.

| Folder | Version | PCBs and printed parts |
|---|---|---|
| [camera-arm](camera-arm/README.md) | v0.1 | `collar` v0.1, `arm` v0.1, `cup` v0.1, `carrier` v0.1 |
| [camera-cap](camera-cap/README.md) | v0.1 | `ring_25` v0.1, `ring_12.5` v0.1, `ring_8` v0.1, `base` v0.1, `lid` v0.1 |
| [focus-mount](focus-mount/README.md) | v0.1 | `bracket` v0.1, `motor_plate` v0.1, `knob_pulley` v0.1, `motor_pulley` v0.1 |
| [motus-box](motus-box/README.md) | v0.1 | `lid` v0.1, `tray` v0.1, `cover` v0.1, `screen_front` v0.1, `screen_back` v0.1, `dock` v0.1 |
| [motus-power-board](motus-power-board/README.md) | v0.1 | PCB `motus-power-board` v0.1 |

## Rules

- A new folder, PCB or printed part starts at v0.1.
- A change to what is made (shape, circuit, parts list, layout) raises that part's version and its folder's, once per
  merge to `dev`. A change to text or pictures only raises nothing.
- The version is in the name of every file that is printed or ordered: `lid-v0.1.stl`,
  `motus-power-board-v0.1-gerber.zip`. The new file replaces the old one; git keeps the old one.
- Every PCB has the same three-line name block on the silkscreen: `OpenAstroCam`, the board's name and version
  (`Iris camera module rev 0.1`), `github.com/birkanozer/openastrocam`.
- USB-C sockets on our PCBs are the 16-pin type (TYPE-C-31-M-12, LCSC C165948).
- Source files (`.scad`, `build.py`, `.kicad_pcb`) and folders keep their names without a version, so git can follow them.
- The same change updates this table and the folder's README.
