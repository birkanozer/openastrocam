# Order files: both boards

Written by `build.py` of each board and by `order_bom.py`, never by hand. Not built or tested yet: these are the first boards.

| File | For |
|---|---|
| [iris-board/](iris-board/) | Gerber zip, top stencil, parts list of one board, `assembly.svg` (where each part goes, pin 1 in red) |
| [motus-power-board/](motus-power-board/) | Gerber zip, top stencil, parts list of one board, pick and place file |
| [order-bom.csv](order-bom.csv) | parts of one board each in one list, plus 5 spares of every passive part. For buying; for soldering use the boards' own lists |
| [order-alternatives.csv](order-alternatives.csv) | a second choice for every resistor, capacitor, inductor, ferrite bead and PTC fuse, if the main one is sold out |

## 1. Boards: robotistan.com/pcb-servisi

Two uploads, one cart.

| | Iris | Motus |
|---|---|---|
| Gerber | `iris-board-v0.1-gerber.zip` | `motus-power-board-v0.1-gerber.zip` |
| Layers | **4** (F_Cu, In1_Cu, In2_Cu, B_Cu) | 2 |
| Size | 58 x 58 mm | 80 x 75 mm |
| Thickness | 1.6 mm | 1.6 mm |
| Copper, outer layers | 1 oz | 1 oz |
| Copper, inner layers | 0.5 oz (1 oz is fine too) | none |
| Surface | ENIG (flatter for the camera socket) | lead-free HASL or ENIG |
| Vias | **Tented (Maskeli), required** | Tented (Maskeli) |
| Quantity | 5 (minimum) | 5 (minimum) |
| Assembly | none | none |
| Stencil, top | `iris-board-v0.1-stencil-top.zip` | `motus-power-board-v0.1-stencil-top.zip` |

## 2. Parts: robotistanpro.com/bom-yukle-teklif-al

Upload `order-bom.csv`; for more than one set of boards run `order_bom.py <sets>` first. Many parts have a minimum quantity (10, 50 or
100); the shop raises the row to it. Passive parts have 5 spares in the list;
active parts, sockets and modules have none: raise those in the cart if you want some. Look at the shop's match and stock for every row before paying. Sold out: take the part from
`order-alternatives.csv`, it fits the same place.

## 3. Bought elsewhere

- **ESP32-S3-WROOM-1-N16R8**, if the shop has none (0 on 2026-12-30). Exactly this name: not `-1U` (no antenna), not N8R8, not a look-alike.
- Two 2.54 mm jumper shunts: Iris JP1, Motus J5.
- Screws, magnets and balls: the README of each box.

## 4. Then

Print the boxes (`02_enclosures/`), solder by each board's README (`01_electronics/`), and do its meter checks before the first power-up.

## Writing the files again

    python3 hardware/01_electronics/iris-board/build.py --fab
    python3 hardware/00_fabrication/order_bom.py

The Motus board has no such option: `build.py --repour` also redoes its vias and pours.
