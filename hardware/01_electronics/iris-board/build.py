#!/usr/bin/env python3
"""OAC Iris camera module board v0.1 (m43): one table drives the KiCad board, the BOM and the renders.

System python3 with KiCad 9's pcbnew:
    python3 hardware/01_electronics/iris-board/build.py --place                       # placement and its checks only
    FREEROUTING_JAR=<jar> python3 hardware/01_electronics/iris-board/build.py         # placement, routing, finish, DRC
    python3 hardware/01_electronics/iris-board/build.py --finish                      # keep the saved routing, redo vias and pours
    python3 hardware/01_electronics/iris-board/build.py --fab                         # order files and drawing from the saved board, as it is
Board coordinates: millimetres, origin at the lower-left corner, y up, seen on the component face (antenna up).
The pipeline comes from the Motus power board (hardware/01_electronics/motus-power-board/build.py, m37). Circuit check: check_netlist.py.
SPDX-License-Identifier: GPL-3.0-or-later
"""
import csv, json, math, os, shutil, subprocess, sys, zipfile
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, 'iris-board.kicad_pcb')
LIB = '/usr/share/kicad/footprints/'
W = H = 58.0
OX, OY = 100.0, 100.0
mm = pcbnew.FromMM
GND = 'GND'


def P(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + H - y))


def U(v):
    return round(pcbnew.ToMM(v.x) - OX, 3), round(H - (pcbnew.ToMM(v.y) - OY), 3)


R08, C08, C12 = 'Resistor_SMD:R_0805_2012Metric', 'Capacitor_SMD:C_0805_2012Metric', 'Capacitor_SMD:C_1206_3216Metric'
SOT5, SOT6, TSOT = 'Package_TO_SOT_SMD:SOT-23-5', 'Package_TO_SOT_SMD:SOT-23-6', 'Package_TO_SOT_SMD:TSOT-23-6'
PARTS = []


def part(ref, fp, val, lcsc, mpn, pads):
    PARTS.append(dict(ref=ref, fp=fp, val=val, lcsc=lcsc, mpn=mpn, pads=pads))


def two(ref, kind, a, b):
    """Two-pad parts: kind -> footprint, value, LCSC, MPN. For diodes pad 1 is the cathode."""
    fp, val, lcsc, mpn = KINDS[kind]
    part(ref, fp, val, lcsc, mpn, {'1': a, '2': b})


KINDS = {
    '22R': (R08, '22R 1%', 'C17561', '0805W8F220JT5E'), '1k': (R08, '1k 1%', 'C17513', '0805W8F1001T5E'),
    '5k1': (R08, '5.1k 1%', 'C27834', '0805W8F5101T5E'),
    '10k': (R08, '10k 1%', 'C17414', '0805W8F1002T5E'), '62k': (R08, '62k 1%', 'C17783', '0805W8F6202T5E'),
    '78k7': (R08, '78.7k 1%', 'C2933499', 'FRC0805F7872TS'), '196k': (R08, '196k 1%', 'C2933352', 'FRC0805F1963TS'),
    '100p': (C08, '100pF 50V C0G', 'C62768', 'CC0805JRNPO9BN101'), '100n': (C08, '100nF 50V', 'C49678', 'CC0805KRX7R9BB104'),
    '1u': (C08, '1uF 50V', 'C28323', 'CL21B105KBFNNNE'), '10u': (C08, '10uF 25V', 'C15850', 'CL21A106KAYNNNE'),
    '22u': (C08, '22uF 25V', 'C45783', 'CL21A226MAQNNNE'), '10u50': (C12, '10uF 50V', 'C13585', 'CL31A106KBHNNNE'),
    'bead': (R08, '600R bead', 'C21519', 'MPZ2012S601AT000'),
    'tvs': ('Diode_SMD:D_SMB', 'SMBJ22A', 'C353375', 'SMBJ22A'), 'sch': ('Diode_SMD:D_SMA', 'B340A', 'C64982', 'B340A'),
    'led': ('LED_SMD:LED_0805_2012Metric', 'red', 'C2295', 'KT-0805R'),
    'L4u7': ('Inductor_SMD:L_Sunlord_SWPA4030S', '4.7uH', 'C167874', 'FNR4030S4R7MT'),
    'L6u8': ('Inductor_SMD:L_Sunlord_SWPA4030S', '6.8uH', 'C167876', 'FNR4030S6R8MT'),
}

# ESP32-S3-WROOM-1 pad -> net (module datasheet table 3-1). GPIOs as firmware/iris/include/boards/esp32s3_cam.hpp.
part('U1', 'RF_Module:ESP32-S3-WROOM-1', 'ESP32-S3-WROOM-1-N16R8', 'C2913202', 'ESP32-S3-WROOM-1-N16R8', {
    '1': GND, '40': GND, '41': GND, '2': '3V3', '3': 'EN', '4': 'SDA', '5': 'SCL', '6': 'VSYNC', '7': 'HREF', '8': 'XCLK_E',
    '9': 'Y9', '10': 'Y8', '11': 'Y7', '12': 'Y4', '13': 'USB_DN', '14': 'USB_DP', '17': 'Y3', '18': 'Y5', '19': 'Y2',
    '20': 'Y6', '21': 'PCLK', '22': 'IN2', '23': 'IN3', '24': 'IN4', '25': 'LEDP', '27': 'BOOT', '31': 'SD_CMD',
    '32': 'SD_CLK', '33': 'SD_D0', '34': 'RX', '35': 'TX', '38': 'NTC', '39': 'IN1'})
USBC = 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12'
USBG = {k: GND for k in ('A1', 'B1', 'A12', 'B12', 'S1')}
part('J1', USBC, 'USB (ESP32)', 'C165948', 'TYPE-C-31-M-12', {
    **USBG, **{k: 'VUSB' for k in ('A4', 'B4', 'A9', 'B9')}, 'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_DP', 'B6': 'USB_DP',
    'A7': 'USB_DN', 'B7': 'USB_DN'})
part('J2', USBC, 'MOTUS link', 'C165948', 'TYPE-C-31-M-12', {  # D+ = Motus TX -> our RX (docs/wiring.md); CC open
    **USBG, **{k: 'VLINK' for k in ('A4', 'B4', 'A9', 'B9')}, 'A6': 'RX', 'B6': 'RX', 'A7': 'TX', 'B7': 'TX'})
part('J3', 'Connector_JST:JST_XH_S5B-XH-A_1x05_P2.50mm_Horizontal', 'focus motor', 'C163038', 'S5B-XH-A-1(LF)(SN)',
     {'1': 'OUT1', '2': 'OUT2', '3': 'OUT3', '4': 'OUT4', '5': 'V5'})  # blue pink yellow orange red
part('J4', 'Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical', 'NTC', 'C158012', 'B2B-XH-A(LF)(SN)', {'1': 'NTC', '2': GND})
part('JP1', 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical', 'RX/TX LED', 'C492401', 'PZ254V-11-02P',
     {'1': '3V3', '2': 'LEDV'})
# Ribbon pin -> net: ESP32-S3-EYE V2.2 schematic, FPC_24P_CAM. The camera lies on the component face, lens barrel down through its hole, and
# plugs in without an extension; its contacts then look up (back of the lens side, photo 2026-12-30): top contact socket, pad = ribbon pin.
RIBBON_NETS = {2: GND, 3: 'SDA', 4: 'AVDD', 5: 'SCL', 6: 'CRST', 7: 'VSYNC', 8: 'PWDN', 9: 'HREF', 10: '1V5', 11: '2V8', 12: 'Y9', 13: 'XCLK',
               14: 'Y8', 15: GND, 16: 'Y7', 17: 'PCLK', 18: 'Y6', 19: 'Y2', 20: 'Y5', 21: 'Y3', 22: 'Y4'}
part('J5', 'Connector_FFC-FPC:Jushuo_AFC07-S24FCA-00_1x24-1MP_P0.50_Horizontal', 'camera', 'C262643', 'AFC07-S24ECA-00',
     {**{str(k): n for k, n in RIBBON_NETS.items()}, 'MP': GND})
part('J6', 'Connector_Card:microSD_HC_Molex_104031-0811', 'microSD', 'C585350', '1040310811', {
    '1': 'SD_D2', '2': 'SD_D3', '3': 'SD_CMD', '4': '3V3', '5': 'SD_CLK', '6': GND, '7': 'SD_D0', '8': 'SD_D1', '11': GND})
part('U5', SOT6, 'USBLC6-2SC6', 'C2827654', 'USBLC6-2SC6', {  # pin 5 on 3V3, never VBUS: a 20 V plug must not reach it
    '1': 'USB_DN', '6': 'USB_DN', '3': 'USB_DP', '4': 'USB_DP', '2': GND, '5': '3V3'})
part('U4', 'Package_SO:SOIC-16_3.9x9.9mm_P1.27mm', 'ULN2003A', 'C7512', 'ULN2003ADR', {
    '1': 'IN1', '2': 'IN2', '3': 'IN3', '4': 'IN4', '5': GND, '6': GND, '7': GND, '8': GND, '9': 'V5', '13': 'OUT4',
    '14': 'OUT3', '15': 'OUT2', '16': 'OUT1'})

# 5 V: AP63205 (datasheet table 3). Enable divider: on at 10.3 V, off at 9.3 V, so 5 V on the link starts nothing.
part('U2', TSOT, 'AP63205', 'C2071056', 'AP63205WU-7', {'1': 'V5', '2': 'EN5', '3': 'VLINK', '4': GND, '5': 'SW5', '6': 'BST5'})
two('D3', 'tvs', 'VLINK', GND); two('C1', '10u50', 'VLINK', GND); two('R1', '78k7', 'VLINK', 'EN5'); two('R2', '10k', GND, 'EN5')
two('C3', '100n', 'BST5', 'SW5'); two('L1', 'L4u7', 'SW5', 'V5'); two('C4', '22u', 'V5', GND); two('C5', '22u', 'V5', GND)
two('R21', '1k', 'V5', GND)      # bleeds D1's leakage when only USB feeds the board
two('C11', '22u', 'V5', GND)     # motor
two('D1', 'sch', 'VSYS', 'V5'); two('D2', 'sch', 'VSYS', 'VUSB')
two('D4', 'tvs', 'VUSB', GND); two('R7', '5k1', 'VUSB', GND)
# 3.3 V: AP63200 (datasheet table 1: 196k / 62k, 6.8 uH, 100 pF). EN open = always on.
part('U3', TSOT, 'AP63200', 'C2071868', 'AP63200WU-7', {'1': 'FB3', '3': 'VSYS', '4': GND, '5': 'SW3', '6': 'BST3'})
two('C6', '10u50', 'VSYS', GND); two('C7', '100n', 'BST3', 'SW3'); two('L2', 'L6u8', 'SW3', '3V3')
two('C8', '22u', '3V3', GND); two('C9', '22u', '3V3', GND)
two('R3', '196k', '3V3', 'FB3'); two('R4', '62k', 'FB3', GND); two('C10', '100p', 'FB3', '3V3')
# Camera rails: 1.5 V starts after 2.8 V (OV5640 datasheet 2.7: AVDD before DVDD); RESET held by 10k x 1 uF.
two('FB1', 'bead', '3V3', '3V3C'); two('C18', '10u', '3V3C', GND)
part('U6', SOT5, 'ME6211C28', 'C53099', 'ME6211C28M5G-N', {'1': '3V3C', '2': GND, '3': '3V3C', '5': '2V8'})
part('U7', SOT5, 'ME6211C15', 'C53100', 'ME6211C15M5G-N', {'1': '3V3C', '2': GND, '3': '2V8', '5': '1V5'})
two('C20', '10u', '2V8', GND); two('C21', '100n', '2V8', GND); two('C24', '10u', '1V5', GND); two('C25', '100n', '1V5', GND)
two('FB2', 'bead', '2V8', 'AVDD'); two('C22', '10u', 'AVDD', GND); two('C23', '100n', 'AVDD', GND)
two('R16', '10k', '2V8', 'CRST'); two('C26', '1u', 'CRST', GND); two('R17', '10k', 'PWDN', GND)
two('R18', '5k1', '2V8', 'SDA'); two('R19', '5k1', '2V8', 'SCL'); two('R20', '22R', 'XCLK_E', 'XCLK')
# ESP32 support
two('C12', '22u', GND, '3V3'); two('C13', '100n', GND, '3V3'); two('R8', '10k', '3V3', 'EN'); two('C14', '1u', 'EN', GND)
two('R9', '10k', '3V3', 'BOOT'); two('R5', '5k1', 'CC1', GND); two('R6', '5k1', 'CC2', GND)
two('R10', '10k', 'NTC', '3V3'); two('C15', '100n', 'NTC', GND)
for r, n in (('SW1', 'EN'), ('SW2', 'BOOT')):
    part(r, 'Button_Switch_SMD:SW_SPST_PTS810', 'RESET' if n == 'EN' else 'BOOT', 'C116501', 'PTS810SJM250SMTRLFS', {'1': n, '2': GND})
for r, n in (('R11', 'SD_CMD'), ('R12', 'SD_D0'), ('R13', 'SD_D1'), ('R14', 'SD_D2'), ('R15', 'SD_D3')):
    two(r, '10k', n, '3V3')
two('C16', '100n', '3V3', GND); two('C17', '10u', '3V3', GND)
# LEDs: LED1 only by GPIO48; LED2/LED3 only with JP1's shunt on, sunk by the signal lines
two('R22', '1k', 'LEDP', 'LEDPA'); two('LED1', 'led', GND, 'LEDPA')
two('R23', '1k', 'LEDV', 'LEDRA'); two('LED2', 'led', 'RX', 'LEDRA'); two('R24', '1k', 'LEDV', 'LEDTA'); two('LED3', 'led', 'TX', 'LEDTA')

# WiFi first (Espressif hardware design guidelines, module on a base board): this module's antenna is fed on its right, so it sits in
# the right-hand corner, 1 mm from the edge, antenna outside the board, no board within 15 mm to its left. Converters go to the other side.
PLACE = {
    'U1': (48.0, 45.25, 0), 'J1': (54.85, 26.1, 90), 'J2': (3.15, 47.5, 270), 'J3': (8.9, 18.1, 270), 'J5': (29.0, 13.1, 180),
    'J6': (51.6, 7.35, 270),
    # 5 V converter, beside the link socket
    'U2': (16.0, 52.5, 0), 'C1': (16.0, 49.4, 0), 'L1': (21.3, 52.5, 0), 'C3': (19.6, 55.9, 0), 'C4': (21.6, 49.1, 180), 'C5': (21.6, 47.0, 180),
    'R1': (11.6, 50.2, 180), 'R2': (11.6, 48.0, 0), 'D3': (12.7, 44.6, 0),
    # 3.3 V converter
    'U3': (14.05, 37.1, 0), 'C6': (14.25, 34.0, 0), 'L2': (19.35, 37.1, 0), 'C7': (17.75, 40.5, 0), 'C8': (19.75, 33.7, 180), 'C9': (19.75, 31.62, 180),
    'C10': (13.6, 40.8, 0), 'R3': (9.85, 39.4, 0), 'R4': (9.85, 37.2, 0),
    'U4': (5.8, 30.2, 270), 'D1': (4.5, 23.8, 180), 'C11': (10.3, 23.8, 180), 'R21': (14.0, 26.5, 0),
    # ESP32 support on the module's inner side, at 3V3 and EN
    'C13': (36.5, 49.6, 270), 'C12': (36.5, 46.1, 90), 'C14': (36.5, 42.6, 270), 'R8': (36.5, 39.1, 90), 'J4': (27.0, 44.5, 0), 'R10': (33.0, 36.9, 0), 'C15': (33.0, 39.0, 0),
    # USB below the module, at pads 13 and 14
    'D4': (45.1, 29.3, 180), 'U5': (46.8, 25.2, 0), 'D2': (45.55, 21.4, 0), 'R20': (39.6, 30.4, 180), 'R7': (39.6, 28.2, 0), 'R5': (39.6, 26.0, 0), 'R6': (39.6, 23.8, 0),
    'R18': (38.1, 21.7, 0), 'R19': (40.2, 19.65, 0), 'R9': (37.3, 3.65, 0),
    'R11': (45.5, 15.4, 0), 'R12': (49.05, 15.4, 0), 'R13': (41.9, 17.55, 0), 'R14': (45.5, 17.55, 0), 'R15': (49.05, 17.55, 0), 'C16': (37.3, 1.55, 0), 'C17': (40.6, 14.4, 0),
    'SW1': (42.7, 3.4, 90), 'SW2': (42.7, 9.6, 90),
    # below the socket: the camera's capacitors, at their pins, and its regulators
    'C21': (27.0, 9.2, 180), 'C25': (31.2, 9.2, 0), 'C23': (34.75, 9.2, 0), 'C26': (19.9, 9.2, 0), 'R16': (23.4, 9.2, 0),
    'R17': (38.35, 5.75, 0), 'C22': (34.75, 7.1, 0), 'FB2': (38.25, 8.1, 180),
    'C24': (31.2, 7.1, 0), 'C20': (27.4, 7.1, 180), 'C18': (22.3, 4.2, 0), 'FB1': (22.3, 6.4, 180), 'U7': (31.5, 4.1, 180), 'U6': (26.5, 4.1, 180),
    'JP1': (15.2, 11.7, 0), 'R22': (18.4, 1.5, 0), 'LED1': (18.4, 3.7, 180), 'R23': (14.8, 1.5, 0), 'LED2': (14.8, 3.7, 180),
    'R24': (11.2, 1.5, 0), 'LED3': (11.2, 3.7, 180),
}
HOLE = 3.0  # M2 screws with 5 mm washers: 0.5 mm of play every way, to centre the lens in the box
HOLES = [(2.5, 55.5), (55.5, 17.5), (2.5, 2.5)]
ANT_X = 24.0  # left of it the top strip is more than 15 mm from the module's antenna
OUTLINE = [(0, 0), (W, 0), (W, H - 6.1), (ANT_X + 0.3, H - 6.1), (ANT_X + 0.3, H), (0, H)]
# Camera (measured by the user 2026-12-30: barrel 7.9 mm, stands 4 mm out, square body 8.62 mm, 21.25 mm from its far side to the ribbon's end,
# so 16.94 mm from the lens centre). Round hole, not a slot: the body rests on what the hole leaves under its corners. Heatsink on top.
LENS = (29.0, 29.0, 8.3)  # x, y, diameter
CAMERA = [(23.7, 23.6, 34.3, 34.2), (22.5, 17.4, 35.5, 23.6)]  # no parts: under the body and its heatsink, under the ribbon (its end 17 mm from the lens centre)
TESTPADS = [  # on the back, beside the rail's own parts: a long stub would carry converter noise past the camera
    (GND, 33.5, 3.2), ('VLINK', 16.5, 47.0), ('V5', 25.2, 50.4), ('VSYS', 16.3, 31.6), ('3V3', 24.3, 38.5), ('2V8', 24.4, 3.2), ('1V5', 29.0, 3.2)]
SILK = [  # text, x, y, size, rotation, back side
    ('OAC Iris rev 0.1', 28.2, 1.2, 1.0, 0, False), ('USB', 50.6, 19.4, 0.8, 0, False),
    ('MOTUS', 4.4, 41.5, 1.0, 0, False), ('12-20V', 4.4, 39.9, 1.0, 0, False), ('NOT USB', 4.4, 38.3, 1.0, 0, False), ('1', 36.9, 9.9, 0.8, 0, False),
    ('BOOT', 43.3, 13.1, 0.8, 0, False), ('RST', 39.95, 3.4, 0.8, 90, False), ('NTC', 28.2, 39.7, 0.8, 0, False), ('LEDS', 17.7, 10.4, 0.8, 90, False),
    ('PWR', 18.4, 5.4, 0.8, 0, False), ('RX', 15.3, 5.4, 0.8, 0, False), ('TX', 13.3, 5.4, 0.8, 0, False),
    ('MOTUS 12-20V NOT USB', 37.5, 17.2, 1.4, 0, True), ('at the left-hand edge seen from the parts', 37.5, 15.0, 0.9, 0, True),
    # focus motor plug (JST XH, slots of the socket up): red is pin 5 = +5 V, blue is pin 1; checked on the user's plug
    ('RED 5V', 7.0, 4.0, 0.8, 0, False), ('BLUE', 6.0, 21.4, 0.9, 0, False), ('RED 5V', 8.9, 5.9, 1.2, 0, True), ('BLUE', 8.9, 20.3, 1.0, 0, True),
    # name block, the same three lines on every board: project, board and version, repo
    ('OpenAstroCam', 37.5, 49.8, 1.4, 0, True),
    ('Iris camera module rev 0.1', 37.5, 47.4, 1.2, 0, True),
    ('github.com/birkanozer/openastrocam', 44.3, 45.1, 0.9, 0, True),
]
CONVERTERS = ('U2', 'L1', 'C1', 'U3', 'L2', 'C6')


def body(fp):
    """Courtyard box in board mm: x0, y0, x1, y1."""
    c = fp.GetCourtyard(pcbnew.F_CrtYd)
    b = c.BBox()
    (x0, y1), (x1, y0) = U(b.GetPosition()), U(b.GetEnd())
    return x0, y0, x1, y1


def check_place(fps):
    errs, B = [], {r: body(f) for r, f in fps.items()}
    B.update({f'H{i + 1}': (x - 2.5, y - 2.5, x + 2.5, y + 2.5) for i, (x, y) in enumerate(HOLES)})
    hit = lambda a, b: a[0] < b[2] - 0.01 and b[0] < a[2] - 0.01 and a[1] < b[3] - 0.01 and b[1] < a[3] - 0.01
    names = list(B)
    errs += [f'overlap {a} {b}' for i, a in enumerate(names) for b in names[i + 1:] if hit(B[a], B[b])]
    errs += [f'{r} in the antenna strip' for r in B if r != 'U1' and B[r][3] > H - 6.0 and B[r][2] > ANT_X]
    f = B['J5']
    for r in CONVERTERS:
        d = math.hypot(max(f[0] - B[r][2], B[r][0] - f[2], 0), max(f[1] - B[r][3], B[r][1] - f[3], 0))
        if d < 7:
            errs.append(f'{r} only {d:.1f} mm from the camera socket')
    errs += [f'{r} under the camera' for r in B for c in CAMERA if hit(B[r], c)]
    return errs


def make_board():
    board = pcbnew.BOARD()
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(4); ds.SetBoardThickness(mm(1.6))
    ds.m_TrackMinWidth = mm(0.2); ds.m_MinClearance = mm(0.2); ds.m_ViasMinSize = mm(0.8); ds.m_MinThroughDrill = mm(0.4)
    ds.m_HoleToHoleMin = mm(0.5); ds.m_CopperEdgeClearance = mm(0.3)
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(0.2)); nc.SetTrackWidth(mm(0.2)); nc.SetViaDiameter(mm(0.8)); nc.SetViaDrill(mm(0.4))
    pts = OUTLINE + [OUTLINE[0]]
    for a, b in zip(pts, pts[1:]):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); board.Add(s)
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_CIRCLE); s.SetCenter(P(*LENS[:2])); s.SetEnd(P(LENS[0] + LENS[2] / 2, LENS[1]))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); board.Add(s)
    def no_copper(name, pts):  # the router keeps only the track gap from the board's edge and the lens hole, DRC wants 0.3 mm
        z = pcbnew.ZONE(board); z.SetIsRuleArea(True); z.SetLayerSet(pcbnew.LSET.AllCuMask(4)); z.SetZoneName(name)
        z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        z.Outline().NewOutline()
        for q in pts:
            z.Outline().Append(P(*q).x, P(*q).y)
        board.Add(z)
    ro = LENS[2] / 2 + 0.4
    no_copper('lens', [(LENS[0] + ro * math.cos(k * math.pi / 16), LENS[1] + ro * math.sin(k * math.pi / 16)) for k in range(32)])
    for a, b in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):
        x0, x1, y0, y1 = min(a[0], b[0]) - 0.31, max(a[0], b[0]) + 0.31, min(a[1], b[1]) - 0.31, max(a[1], b[1]) + 0.31
        no_copper('edge', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    nets = {}

    def net(n):
        if n not in nets:
            nets[n] = pcbnew.NETINFO_ITEM(board, n); board.Add(nets[n])
        return nets[n]

    for i, (x, y) in enumerate(HOLES):
        fp = pcbnew.FootprintLoad(LIB + 'MountingHole.pretty', 'MountingHole_2.2mm_M2')
        fp.SetReference(f'H{i + 1}'); fp.Reference().SetVisible(False); fp.SetPosition(P(x, y)); board.Add(fp)
        for pad in fp.Pads():
            pad.SetDrillSize(pcbnew.VECTOR2I(mm(HOLE), mm(HOLE))); pad.SetSize(pcbnew.VECTOR2I(mm(HOLE), mm(HOLE)))

    fps = {}
    for p in PARTS:
        lib, name = p['fp'].split(':')
        fp = pcbnew.FootprintLoad(LIB + lib + '.pretty', name)
        if p['ref'] == 'U1':  # the library courtyard is the antenna's 48 x 41 mm clear zone; use the module's body
            for g in [g for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_CrtYd]:
                fp.Delete(g)
            r = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_RECT); r.SetLayer(pcbnew.F_CrtYd); r.SetWidth(mm(0.05))
            r.SetStart(pcbnew.VECTOR2I(mm(-9.7), mm(-12.75))); r.SetEnd(pcbnew.VECTOR2I(mm(9.7), mm(13.45))); fp.Add(r)
        x, y, rot = PLACE[p['ref']]
        fp.SetReference(p['ref']); fp.SetValue(p['val']); fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot); board.Add(fp)
        fp.BuildCourtyardCaches()
        for pad in fp.Pads():
            n = p['pads'].get(pad.GetNumber())
            if n:
                pad.SetNet(net(n))
            if p['ref'] == 'U1' and pad.GetNumber() == '41' and pad.GetDrillSize().x:  # library: 0.2 mm, too fine to make
                pad.SetDrillSize(pcbnew.VECTOR2I(mm(0.4), mm(0.4))); pad.SetSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        fps[p['ref']] = fp
    for i, (n, x, y) in enumerate(TESTPADS):
        fp = pcbnew.FootprintLoad(LIB + 'TestPoint.pretty', 'TestPoint_Pad_D1.5mm')
        fp.SetReference(f'TP{i + 1}'); fp.Reference().SetVisible(False); fp.SetPosition(P(x, y)); board.Add(fp)
        fp.Flip(P(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        for pad in fp.Pads():
            pad.SetNet(net(n))
    print_texts(board)
    return board, fps, net


def print_texts(board):
    """Board print. A part's name sits under the part; 0805 parts, headers and the module have no room: assembly.svg."""
    for t in [t for t in board.GetDrawings() if t.Type() == pcbnew.PCB_TEXT_T]:
        board.Delete(t)
    for t, x, y, size, rot, back in SILK + [(n, x, y - 1.7, 0.8, 0, True) for n, x, y in TESTPADS]:
        o = pcbnew.PCB_TEXT(board); o.SetText(t); o.SetPosition(P(x, y)); o.SetTextAngleDegrees(rot)
        o.SetLayer(pcbnew.B_SilkS if back else pcbnew.F_SilkS); o.SetMirrored(back)
        o.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); o.SetTextThickness(mm(size * 0.15)); board.Add(o)
    for f in board.GetFootprints():
        n, r = f.GetReference(), f.Reference()
        r.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); r.SetTextThickness(mm(0.12))
        if n[0] in 'HT':
            continue
        if n[0] in 'RCF' or n in ('U1', 'J4', 'JP1', 'LED1', 'LED2', 'LED3'):
            r.SetLayer(pcbnew.F_Fab)
        else:
            x0, y0, x1, y1 = body(f)
            r.SetPosition(P((x0 + x1) / 2, (y0 + y1) / 2)); r.SetTextAngleDegrees(90 if n in ('U2', 'U3', 'U5', 'U6', 'U7') else 0)


CLASSES = {  # name: (track, nets); the gap is 0.2 mm everywhere, Robotistan publishes no finer limit
    'PWR': (0.8, ['VLINK', 'V5', 'VSYS', 'VUSB', 'SW5', 'SW3']), 'RAIL': (0.4, ['3V3', '3V3C']), 'THIN': (0.3, ['2V8', '1V5', 'AVDD', GND])}


def set_classes(board):
    ns = board.GetDesignSettings().m_NetSettings
    for name, (w, nets) in CLASSES.items():
        nc = pcbnew.NETCLASS(name)
        nc.SetTrackWidth(mm(w)); nc.SetClearance(mm(0.2)); nc.SetViaDiameter(mm(0.8)); nc.SetViaDrill(mm(0.4))
        ns.SetNetclass(name, nc)
        for n in nets:
            ns.SetNetclassPatternAssignment(n, name)
    ns.RecomputeEffectiveNetclasses(); board.SynchronizeNetsAndNetClasses(True)


def pour(board, layer, net=GND):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(board.FindNet(net))
    z.SetLocalClearance(mm(0.2)); z.SetMinThickness(mm(0.2)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.4))
    ol = z.Outline(); ol.NewOutline()
    for x, y in [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 6.4), (ANT_X, H - 6.4), (ANT_X, H - 0.3), (0.3, H - 0.3)]:  # nothing in the antenna strip
        ol.Append(P(x, y))
    board.Add(z)


def autoroute(passes):
    dsn, ses = PCB.replace('.kicad_pcb', '.dsn'), PCB.replace('.kicad_pcb', '.ses')
    board = pcbnew.LoadBoard(PCB)
    pcbnew.ExportSpecctraDSN(board, dsn)
    with open(os.path.join(HERE, 'route.log'), 'w') as log:
        subprocess.run(['java', '-jar', os.environ['FREEROUTING_JAR'], '--gui.enabled=false', '--router.autorouter.via_touching_pad=false', '--router.job_timeout=00:25:00', '-de', dsn, '-do', ses, '-mp', str(passes)],
                       check=True, stdout=log, stderr=subprocess.STDOUT, timeout=2700)
    key = lambda t: (t.Type(), t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y)
    hand = [t.Duplicate() for t in board.GetTracks() if t.IsLocked()]
    pcbnew.ImportSpecctraSES(board, ses)
    have = {key(t) for t in board.GetTracks()}
    back = [t for t in hand if key(t) not in have]  # the import drops what was laid by hand
    for t in back:
        board.Add(t)
    print('hand-laid items:', len(hand), 'put back:', len(back))
    os.remove(dsn); os.remove(ses)
    return board


POWER = ('VLINK', 'V5', 'VSYS', 'VUSB', '3V3', '3V3C')


LAYERS = (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)
AUTO = 0.41  # drill of the vias finish() adds, so a second run can find and drop them
# Vias set before routing, each tied to its pad by a 0.5 mm track: (ref, pad): how many (review of the first routing)
PADVIAS = {('D3', '1'): 2, ('C1', '1'): 2, ('U2', '4'): 2, ('C1', '2'): 3, ('D3', '2'): 3, ('C4', '2'): 2, ('C5', '2'): 2, ('U3', '4'): 2, ('C6', '2'): 3, ('C8', '2'): 2,
           ('C9', '2'): 2, ('U7', '2'): 2, ('U6', '2'): 2, ('D4', '2'): 2, ('C11', '2'): 2, ('C21', '2'): 1, ('C20', '2'): 1,
           ('C23', '2'): 1, ('C18', '2'): 1, ('C12', '1'): 1, ('C13', '1'): 1,
           ('L2', '2'): 2, ('C8', '1'): 2, ('C9', '1'): 1, ('C12', '2'): 2, ('C13', '2'): 1, ('FB1', '1'): 1, ('C17', '1'): 1}
# Tracks laid by hand before routing: net, width, points (board mm), top layer
HAND = [('1V5', 0.25, [(30.25, 11.5), (30.25, 9.2)]), ('2V8', 0.25, [(29.75, 11.5), (29.75, 10.5), (28.45, 9.2), (27.95, 9.2)]),
        ('AVDD', 0.25, [(33.25, 11.5), (33.25, 10.0), (33.8, 9.45)]),
        ('VLINK', 0.8, [(14.52, 49.4), (14.52, 50.7), (14.86, 51.3)]), ('VLINK', 0.5, [(12.51, 50.2), (14.52, 49.9)]),
        ('3V3', 0.8, [(20.85, 37.1), (20.7, 33.7), (20.7, 31.62)]),  # L2 to its capacitors without a via
        # camera rails: regulators and capacitors, each capacitor pair and the socket's ground pins
        ('3V3C', 0.4, [(27.64, 3.15), (28.65, 3.15), (29.0, 3.5), (29.0, 4.9), (28.85, 5.05), (27.64, 5.05)]), ('3V3C', 0.5, [(21.39, 6.4), (21.35, 4.2)]),
        ('2V8', 0.4, [(25.36, 3.15), (24.5, 3.15), (24.22, 3.43), (24.22, 5.6), (24.49, 5.87), (32.1, 5.87), (32.64, 5.33), (32.64, 5.05)]),
        ('2V8', 0.4, [(27.95, 9.2), (28.35, 7.1), (28.35, 5.87)]), ('1V5', 0.4, [(30.25, 9.2), (30.25, 7.1)]), ('AVDD', 0.4, [(33.8, 9.2), (33.8, 7.1)]),
        (GND, 0.5, [(32.15, 9.2), (32.15, 8.15), (32.15, 7.1)]), (GND, 0.5, [(31.3, 8.15), (32.15, 8.15)]), (GND, 0.5, [(26.05, 9.2), (26.45, 7.1)]), (GND, 0.5, [(35.7, 9.2), (35.7, 7.1)]),
        (GND, 0.2, [(27.75, 11.5), (27.75, 10.45), (26.6, 10.45), (26.05, 9.9), (26.05, 9.2)]), (GND, 0.2, [(34.25, 11.5), (34.25, 10.45), (35.15, 10.45), (35.7, 9.9), (35.7, 9.2)]),
        # both USB sockets' supply pads, joined on the back
        ('VUSB', 0.5, [(50.81, 23.65), (49.35, 23.65)]), ('VUSB', 0.6, [(49.35, 23.65), (47.55, 21.85), (47.55, 21.4)]), ('VUSB', 0.8, [(49.35, 23.65), (49.35, 28.55)], pcbnew.B_Cu),
        ('VUSB', 0.5, [(50.81, 28.55), (49.35, 28.55)]), ('VUSB', 0.6, [(49.35, 28.55), (48.6, 29.3), (47.1, 29.3)]),
        ('VLINK', 0.5, [(7.19, 49.95), (8.7, 49.95)]), ('VLINK', 0.5, [(7.19, 45.05), (8.7, 45.05)]), ('VLINK', 1.0, [(8.7, 49.95), (8.7, 45.05)], pcbnew.B_Cu),
        ('VLINK', 0.8, [(8.7, 45.05), (9.15, 44.6), (10.7, 44.6)])]
# the socket's signals leave straight toward the lens, so no track closes a neighbour in
HAND += [(n, 0.2, [(34.75 - 0.5 * (k - 1), 11.5), (34.75 - 0.5 * (k - 1), 12.8)]) for k, n in RIBBON_NETS.items() if n not in (GND, 'AVDD', '1V5', '2V8')]
HANDVIA = [(GND, 31.3, 8.15), ('3V3C', 29.0, 4.9), ('VUSB', 49.35, 23.65), ('VUSB', 49.35, 28.55), ('VLINK', 8.7, 49.95), ('VLINK', 8.7, 45.05)]


def free(items, p, code, links=()):
    """Room for a 0.8 mm via at p, with its tracks: inside the board, off every pad, 0.2 mm from other nets, 0.5 mm hole to hole."""
    x, y = U(p)
    if not (1 < x < W - 1 and 1 < y < (H - 1 if x < ANT_X - 0.8 else H - 7.1)) or math.hypot(x - LENS[0], y - LENS[1]) < LENS[2] / 2 + 0.8 or any(math.hypot(x - hx, y - hy) < 3.2 for hx, hy in HOLES):
        return False
    for o in items:
        same = o.GetNetCode() == code
        on = [la for la in LAYERS if o.IsOnLayer(la)]
        if o.Type() == pcbnew.PCB_PAD_T and any(o.GetEffectiveShape(la).Collide(p, mm(0.4 + (0.1 if same else 0.21))) for la in on):
            return False
        if o.Type() in (pcbnew.PCB_VIA_T, pcbnew.PCB_PAD_T) and o.HasHole() and o.GetEffectiveHoleShape().Collide(p, mm(0.2 + 0.52)):
            return False
        if not same and any(o.GetEffectiveShape(la).Collide(p, mm(0.61)) for la in on):
            return False
        if not same and any(o.IsOnLayer(t.GetLayer()) and o.GetEffectiveShape(t.GetLayer()).Collide(t.GetEffectiveShape(t.GetLayer()), mm(0.21))
                            for t in links):
            return False
    return True


def add_via(board, items, p, n, drill):
    v = pcbnew.PCB_VIA(board); v.SetPosition(p); v.SetWidth(mm(0.8)); v.SetDrill(mm(drill)); v.SetNet(n); board.Add(v); items.append(v)
    return v


def track(board, a, b, w, layer, n):
    t = pcbnew.PCB_TRACK(board); t.SetStart(a); t.SetEnd(b); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(n)
    return t


def lay_hand(board):
    have, new = {(t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y) for t in board.GetTracks()}, []
    for n, x, y in HANDVIA:
        if (P(x, y).x, P(x, y).y) * 2 not in have:
            v = add_via(board, new, P(x, y), board.FindNet(n), 0.4); v.SetLocked(True)
    for n, w, pts, *la in HAND:
        for a, b in zip(pts, pts[1:]):
            t = track(board, P(*a), P(*b), w, (la or [pcbnew.F_Cu])[0], board.FindNet(n)); t.SetLocked(True)
            if (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y) not in have:
                board.Add(t); new.append(t)
    return new


def preroute(board, fps):
    items = [p for f in board.GetFootprints() for p in f.Pads()] + lay_hand(board)
    short = []
    for (ref, num), want in PADVIAS.items():
        pad = next(p for p in fps[ref].Pads() if p.GetNumber() == num); c, got = pad.GetPosition(), 0
        spots = [(d, a) for d in (0.9, 1.1, 1.3, 1.5, 1.8, 2.1, 2.5, 3.0) for a in range(0, 360, 15)]
        for d, a in spots:
            if got == want:
                break
            p = pcbnew.VECTOR2I(int(c.x + mm(d) * math.cos(math.radians(a))), int(c.y + mm(d) * math.sin(math.radians(a))))
            t = track(board, c, p, 0.5, pcbnew.F_Cu, pad.GetNet())
            if free(items, p, pad.GetNetCode(), [t]):
                v = add_via(board, items, p, pad.GetNet(), 0.4); v.SetLocked(True); t.SetLocked(True); board.Add(t); items.append(t); got += 1
        pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        if got < want:
            short.append((ref, num, got, want))
    print('pad vias short:', short)


def finish(board):
    """On a routed board: no track under 0.2 mm, a twin for every supply via, ground stitching, pours."""
    set_classes(board)
    print_texts(board)
    print('hand tracks added:', len(lay_hand(board)))
    for z in [z for z in board.Zones() if not z.GetIsRuleArea()]:
        board.Delete(z)
    for t in [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetDrillValue() == mm(AUTO)]:
        board.Delete(t)
    for t in [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetWidth() < mm(0.2)]:
        t.SetWidth(mm(0.2))
    items = [t for t in board.GetTracks()] + [p for f in board.GetFootprints() for p in f.Pads()]
    twins, alone = 0, []
    for v in [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() in POWER and not t.IsLocked()]:
        c = v.GetPosition()
        used = {t.GetLayer() for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetCode() == v.GetNetCode() and t.HitTest(c)}
        for d, a in [(d, a) for d in (0.95, 1.1, 1.4) for a in range(0, 360, 15)]:
            p = pcbnew.VECTOR2I(int(c.x + mm(d) * math.cos(math.radians(a))), int(c.y + mm(d) * math.sin(math.radians(a))))
            links = [track(board, c, p, 0.6, la, v.GetNet()) for la in used]
            if free(items, p, v.GetNetCode(), links):
                add_via(board, items, p, v.GetNet(), AUTO)
                for t in links:
                    board.Add(t); items.append(t)
                twins += 1
                break
        else:
            alone.append((v.GetNetname(), U(c)))
    gnd, n = board.FindNet(GND), 0
    grid = [(ANT_X + 0.5 + 1.2 * k, H - 7.3 - d) for d in (0, 0.9) for k in range(28)]  # a close row along the antenna's edge
    grid += [(1.6 + 3 * i, 1.6 + 3 * j) for i in range(int(W / 3)) for j in range(int(W / 3))]
    for q in grid:
        if free(items, P(*q), gnd.GetNetCode()):
            add_via(board, items, P(*q), gnd, AUTO); n += 1
    print('supply vias twinned:', twins, 'alone:', alone, '| ground vias:', n)
    for f in board.GetFootprints():
        for pad in f.Pads():
            if pad.GetNumber() == 'S1':
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for la in LAYERS:
        pour(board, la, '3V3' if la == pcbnew.In2_Cu else GND)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def holes_in_pads(board):
    """A via hole in or at a solder pad drains it when soldering by hand; DRC does not look for that."""
    vias, bad = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T], []
    for f in board.GetFootprints():
        for p in f.Pads():
            if p.HasHole() or not p.IsOnLayer(pcbnew.F_Cu) or (f.GetReference(), p.GetNumber()) == ('U1', '41'):
                continue
            bad += [(f.GetReference(), p.GetNumber(), v.GetNetname()) for v in vias
                    if p.GetEffectiveShape(pcbnew.F_Cu).Collide(v.GetPosition(), mm(0.25))]
    print('via holes in pads:', len(bad), bad)
    return len(bad)


def drc():
    rep = os.path.join(HERE, 'drc.json')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '--all-track-errors', '-o', rep, PCB],
                   check=True, stdout=subprocess.DEVNULL)
    r = json.load(open(rep)); v, u = r.get('violations', []), r.get('unconnected_items', [])
    for x in v[:30]:
        print('  DRC', x['type'], '|', [i['description'] for i in x['items']])
    for x in u[:40]:
        print('  UNCONNECTED', [i['description'] for i in x['items']])
    print(f'DRC: {len(v)} violations, {len(u)} unconnected')
    return len(v) + len(u)


NAME = 'iris-board-v0.1'


def fab(board):
    """Order files in the formats Robotistan's form takes (see the Motus board), and assembly.svg for soldering by hand."""
    out = os.path.join(HERE, '../../00_fabrication/iris-board'); shutil.rmtree(out, ignore_errors=True)
    g = os.path.join(out, 'gerber'); os.makedirs(g)
    cli = ['kicad-cli', 'pcb', 'export']
    subprocess.run(cli + ['gerbers', '--layers', 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts',
                          '--subtract-soldermask', '-o', g, PCB], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(cli + ['drill', '--format', 'excellon', '--excellon-units', 'mm', '--excellon-separate-th', '-o', g + '/', PCB],
                   check=True, stdout=subprocess.DEVNULL)
    files = sorted(f for f in os.listdir(g) if not f.endswith('.gbrjob'))
    for name, keep in ((f'{NAME}-gerber.zip', files), (f'{NAME}-stencil-top.zip', [f for f in files if 'F_Paste' in f or 'Edge_Cuts' in f])):
        with zipfile.ZipFile(os.path.join(out, name), 'w', zipfile.ZIP_DEFLATED) as z:
            for f in keep:
                z.write(os.path.join(g, f), f)
        print(name, keep)
    shutil.rmtree(g)
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    groups = {}
    for p in PARTS:
        groups.setdefault(p['lcsc'], []).append(p)
    with open(os.path.join(out, f'{NAME}-bom.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['Comment', 'Designator', 'Footprint', 'RobotistanPro Part', 'Manufacturer Part Number (MPN)', 'Quantity'])
        for code, ps in groups.items():
            w.writerow([ps[0]['val'], ','.join(p['ref'] for p in ps), ps[0]['fp'].split(':')[1], code, ps[0]['mpn'], len(ps)])
    assembly(fps)


def assembly(fps):
    """One large top view: every part with its name and value, pad 1 (diodes and LEDs: the cathode) filled dark."""
    k, o = 20, []
    X, Y = lambda x: round((x + 2) * k, 1), lambda y: round((H + 2 - y) * k, 1)
    o.append('<polygon points="' + ' '.join(f'{X(x)},{Y(y)}' for x, y in OUTLINE) + '" fill="#f4f7f4" stroke="#333" stroke-width="3"/>')
    o.append(f'<circle cx="{X(LENS[0])}" cy="{Y(LENS[1])}" r="{LENS[2] / 2 * k}" fill="#fff" stroke="#333" stroke-width="3"/>')
    for x, y in HOLES:
        o.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{HOLE / 2 * k}" fill="#fff" stroke="#333" stroke-width="2"/>')
    texts = []
    for p in PARTS:
        fp = fps[p['ref']]
        x0, y0, x1, y1 = body(fp)
        o.append(f'<rect x="{X(x0)}" y="{Y(y1)}" width="{(x1 - x0) * k:.1f}" height="{(y1 - y0) * k:.1f}" fill="none" stroke="#9aa" stroke-width="1"/>')
        for pad in fp.Pads():
            b = pad.GetBoundingBox(); (a, d), (c, e) = U(b.GetPosition()), U(b.GetEnd())
            mark = pad.GetNumber() == '1' and p['ref'][0] not in 'RCFS' and p['ref'] not in ('L1', 'L2')
            o.append(f'<rect x="{X(a)}" y="{Y(d)}" width="{(c - a) * k:.1f}" height="{(d - e) * k:.1f}" fill="{"#c22" if mark else "#cdb97a"}"/>')
        cx, cy, up = X((x0 + x1) / 2), Y((y0 + y1) / 2), (y1 - y0) > 1.6 * (x1 - x0)
        val, small = p['val'].replace(' 1%', ''), p['ref'][0] in 'RCF' or p['ref'].startswith('LED')
        fs = 15 if small or p['ref'] in ('U2', 'U3', 'U5', 'U6', 'U7') else 22
        t = f'<g transform="translate({cx},{cy}){" rotate(-90)" if up else ""}" font-size="{fs}" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke">'
        texts.append(t + f'<text y="-1" font-weight="bold">{p["ref"]}</text><text y="{fs - 2}" font-size="{fs - 3}">{val.split(" ")[0] if small else val}</text></g>')
    size = (W + 4) * k
    with open(os.path.join(HERE, '../../00_fabrication/iris-board/assembly.svg'), 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size + 40}" font-family="sans-serif"><rect width="100%" height="100%" fill="#fff"/>'
                + ''.join(o + texts) + f'<text x="{size / 2}" y="{size + 20}" font-size="24" text-anchor="middle">Component face. Red pad = pin 1; on D1-D4 and LED1-LED3 = cathode.</text></svg>\n')


if __name__ == '__main__':
    if '--fab' in sys.argv:
        board = pcbnew.LoadBoard(PCB)
        if drc() + holes_in_pads(board):
            sys.exit('not clean: no order files written')
        fab(board)
        sys.exit()
    if '--finish' in sys.argv:
        board = pcbnew.LoadBoard(PCB)
    else:
        board, fps, net = make_board()
        errs = check_place(fps)
        for e in errs:
            print('PLACE', e)
        set_classes(board)
        preroute(board, fps)
        pour(board, pcbnew.In1_Cu)  # the router drops ground vias to this plane
        board.Save(PCB)
        print('saved', os.path.basename(PCB), len(PARTS), 'parts,', len(errs), 'placement errors')
        if errs or '--place' in sys.argv:
            sys.exit(bool(errs))
        board = autoroute(int(os.environ.get('PASSES', 25)))
    finish(board)
    board.Save(PCB)
    sys.exit(bool(drc() + holes_in_pads(board)))
