#!/usr/bin/env python3
"""Parts lists for all our PCBs, written beside this file. order-bom.csv: what the boards need plus 5 spares of every
passive part, same LCSC code = one row, to upload at robotistanpro.com (BOM Listesi yukle). order-alternatives.csv: a second choice for every passive part.
python3 hardware/00_fabrication/order_bom.py [sets]     # sets of boards to solder, default 1
SPDX-License-Identifier: GPL-3.0-or-later"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BOARDS = {'IRIS': 'iris-board/iris-board-v0.1-bom.csv', 'MOTUS': 'motus-power-board/motus-power-board-v0.1-bom.csv'}
CODE, MPN = 'RobotistanPro Part', 'Manufacturer Part Number (MPN)'
PASSIVE = ('R_', 'C_', 'L_', 'CP_', 'Fuse_')  # footprints that get spares and must have an alternative
SPARES = 5  # per passive row, whatever the number of sets; the user adds spares of the other parts in the cart

# LCSC code -> alternative's LCSC code, MPN, maker. Same footprint and value; tolerance, voltage, power and dielectric equal or
# better, from the LCSC product pages; in stock at robotistanpro.com on 2026-12-30.
ALT = {
    'C17561': ('C107702', 'RC0805FR-0722RL', 'Yageo'), 'C17557': ('C114519', 'RC0805FR-07220RL', 'Yageo'),
    'C17513': ('C95781', 'RC0805FR-071KL', 'Yageo'), 'C27834': ('C84375', 'RC0805FR-075K1L', 'Yageo'),
    'C17414': ('C84376', 'RC0805FR-0710KL', 'Yageo'), 'C163407': ('C21841', '0805W8F3012T5E', 'UNI-ROYAL'),
    'C17713': ('C126351', 'RC0805FR-0747KL', 'Yageo'), 'C17783': ('C137502', 'RC0805FR-0762KL', 'Yageo'),
    'C2933499': ('C26012', '0805W8F7872T5E', 'UNI-ROYAL'), 'C149504': ('C96346', 'RC0805FR-07100KL', 'Yageo'),
    'C3000727': ('C273877', 'RC0805FR-07105KL', 'Yageo'), 'C17436': ('C114524', 'RC0805FR-07120KL', 'Yageo'),
    'C2933352': ('C273865', 'RC0805FR-07196KL', 'Yageo'),
    'C62768': ('C77059', 'GRM2165C1H101JA01D', 'Murata'), 'C49678': ('C77082', 'GRM21BR71H104KA01L', 'Murata'),
    'C2991505': ('C106843', 'CC0805KKX7R9BB474', 'Yageo'), 'C28323': ('C91185', 'CC0805KKX7R9BB105', 'Yageo'),
    'C377773': ('C326581', 'CC0805KKX5R9BB225', 'Yageo'), 'C15850': ('C84416', 'GRM21BR61E106KA73L', 'Murata'),
    'C13585': ('C77092', 'GRM31CR61H106KA12L', 'Murata'), 'C45783': ('C86816', 'GRM21BR61E226ME44L', 'Murata'),
    'C88743': ('C128518', 'EEUFR1V102', 'Panasonic'),  # 12.5 x 20 mm, 5 mm pitch, 105 C, 10000 h, ripple 2.6 A (1.9 A)
    'C167874': ('C6364810', 'ANR4030T4R7M', 'APV'), 'C167876': ('C6364812', 'ANR4030T6R8M', 'APV'),
    'C21519': ('C3716677', 'BLM21SP601SN1D', 'Murata'), 'C7433877': ('C18198343', '1812L200/33GR', 'LUTE'),
}


def merge(boards, sets):
    rows = {}
    for name, bom in boards.items():
        for r in bom:
            m = rows.setdefault(r[CODE], {**r, 'Designator': [], 'Quantity': 0})
            assert m[MPN] == r[MPN], r[CODE]
            m['Designator'].append(f"{name}: {r['Designator']}"); m['Quantity'] += int(r['Quantity']) * sets
    for m in rows.values():
        m['Designator'] = ' | '.join(m['Designator'])
    return list(rows.values())


def write(name, rows):
    with open(os.path.join(HERE, name), 'w', newline='') as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    print(name, len(rows), 'rows')


if __name__ == '__main__':
    sets = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    boms = {n: list(csv.DictReader(open(os.path.join(HERE, p)))) for n, p in BOARDS.items()}
    out = merge(boms, sets)
    assert sum(m['Quantity'] for m in out) == sets * sum(int(r['Quantity']) for b in boms.values() for r in b)
    passive = [m for m in out if m['Footprint'].startswith(PASSIVE)]
    for m in passive:
        m['Quantity'] += SPARES
    assert {m[CODE] for m in passive} == set(ALT), {m[CODE] for m in passive} ^ set(ALT)
    write('order-bom.csv', out)
    write('order-alternatives.csv', [{'Comment': m['Comment'], 'Designator': m['Designator'], 'Main part': m[CODE], 'Main MPN': m[MPN],
                                      'Alternative part': a, 'Alternative MPN': n, 'Alternative maker': b}
                                     for m in passive for a, n, b in [ALT[m[CODE]]]])
