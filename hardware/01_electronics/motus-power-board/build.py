#!/usr/bin/env python3
"""OAC Motus power board v0.1: one table drives the KiCad board, the BOM and the placement file.

Run with the system python3 that has KiCad's pcbnew module (KiCad 9):
    python3 hardware/01_electronics/motus-power-board/build.py            # board + DRC + fab files + renders
    python3 hardware/01_electronics/motus-power-board/build.py --repour   # keep the saved routing, redo stitching vias, pours, DRC, fab
    python3 hardware/01_electronics/motus-power-board/build.py --repour --vias  # the same, and twin the supply vias
    python3 hardware/01_electronics/motus-power-board/build.py --pads     # print every pad position (y-up board mm), for routing

Board coordinates in this file are millimetres with the origin at the board's lower-left corner and y up, the same
frame as the OAE board 1.0 Gerber the outline and holes come from. KiCad's frame (y down) is ORIGIN + (x, H - y).
"""
import csv, json, math, os, subprocess, sys, zipfile
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '../../00_fabrication/motus-power-board')
PCB = os.path.join(HERE, 'motus-power-board.kicad_pcb')
LIB = '/usr/share/kicad/footprints/'
M3D = '${KICAD9_3DMODEL_DIR}/'
W, H = 80.0, 75.0
OX, OY = 100.0, 100.0  # KiCad position of the board's lower-left... top-left corner is (OX, OY)


def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + H - y))


def U(v):  # KiCad point -> board mm (y up)
    return round(pcbnew.ToMM(v.x) - OX, 3), round(H - (pcbnew.ToMM(v.y) - OY), 3)


# ---------------------------------------------------------------------------------------------------------------
# Parts. pads: footprint pad number -> net. Pads left out stay unconnected (no net).
# lcsc / mpn: the RobotistanPro (LCSC) part and the maker's part number, both checked on lcsc.com (2026-12-29).
# ---------------------------------------------------------------------------------------------------------------
R0805, C0805 = 'Resistor_SMD:R_0805_2012Metric', 'Capacitor_SMD:C_0805_2012Metric'
GND = 'GND'
PARTS = [
    # USB-C PD input (the same 16-pin receptacle as the link) and the PD sink chip. Voltage by jumper J5 (CH224A table 5-1):
    # R1 120k alone = 20 V (also with no shunt, so CFG1 never floats); + R10 105k = 56k = 15 V; + R11 30.1k = 24k = 12 V.
    dict(ref='J1', fp='Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', val='USB-C PD IN',
         lcsc='C165948', mpn='TYPE-C-31-M-12', comment='USB-C 16P receptacle 20V 5A',
         model='Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.wrl',
         # Same socket as J2 (one part code). D+/D- unused. CC1/CC2 are interchangeable (plug orientation): A5 goes to
         # the chip's CC2 so the lines do not cross.
         pads={'A4': 'VBUS', 'B4': 'VBUS', 'A9': 'VBUS', 'B9': 'VBUS', 'A1': GND, 'B1': GND, 'A12': GND, 'B12': GND,
               'S1': GND, 'A5': 'CC2', 'B5': 'CC1'}),
    dict(ref='U1', fp='Package_SO:SSOP-10-1EP_3.9x4.9mm_P1mm_EP2.1x3.3mm_ThermalVias', val='CH224A',
         lcsc='C42459160', mpn='CH224A', comment='USB PD sink controller ESSOP-10',
         pads={'1': 'VBUS', '8': 'VBUS', '7': 'CC1', '6': 'CC2', '9': 'CFG1', '11': GND}),
    dict(ref='C6', fp=C0805, val='2.2uF 50V', lcsc='C377773', mpn='CL21A225KBQNNNE', comment='2.2uF 50V X5R 0805',
         pads={'1': 'VBUS', '2': GND}),
    dict(ref='C7', fp=C0805, val='1uF 50V', lcsc='C28323', mpn='CL21B105KBFNNNE', comment='1uF 50V X7R 0805',
         pads={'1': 'VBUS', '2': GND}),
    dict(ref='R1', fp=R0805, val='120k 1%', lcsc='C17436', mpn='0805W8F1203T5E', comment='120k 1% 0805 (20 V request)',
         pads={'1': 'CFG1', '2': GND}),
    dict(ref='R10', fp=R0805, val='105k 1%', lcsc='C3000727', mpn='FRC0805F1053TS', comment='105k 1% 0805 (15 V position)',
         pads={'1': 'SEL15', '2': GND}),
    dict(ref='R11', fp=R0805, val='30.1k 1%', lcsc='C163407', mpn='RC0805FR-0730K1L', comment='30.1k 1% 0805 (12 V position)',
         pads={'1': 'SEL12', '2': GND}),
    dict(ref='J5', fp='Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical', val='12V 15V 20V', lcsc='C65114',
         mpn='2.54-2*3P', comment='Pin header 2x3 2.54mm (voltage jumper; shunt bought separately)',
         pads={'1': 'CFG1', '3': 'CFG1', '5': 'CFG1', '2': 'SEL12', '4': 'SEL15'}),  # pin 6: parking spot (20 V)
    # High-side P-FET, on whenever VBUS is above about 8-10 V (any PD level from 12 V up), off at 5 V. Not tied to the
    # CH224A's PG: the datasheet does not say whether PG asserts when the charger falls back to a lower level than asked.
    # D4 (6.8 V zener, 6.4-7.2 V) + R12 switch Q2 on above Vz + Vth (2N7002 Vth up to 2.5 V): at most 9.7 V, so a
    # 12 V source sagging under load stays well clear; 5.5 V stays below the zener. Q2 pulls the gate through R2, so R3/R2 hold it at
    # -0.5 x VBUS (-6 V at 12 V, AO4407A RDS(on) < 17 mOhm there; -10 V at 20 V). Cgd (C9 + C10, 940 nF) slows the
    # turn-on: the bank charges at about 0.6 A over about 130 ms at 20 V (13 W peak, 0.8 J in Q1, inside the AO4407A's
    # single-pulse rating with about 2x margin). Plug-in 0 -> 5 V couples about 1.5 V onto Vgs (Vth min 1.7 V).
    dict(ref='Q1', fp='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', val='AO4407A', lcsc='C16072', mpn='AO4407A',
         comment='P-MOSFET 30V 12A SOIC-8',
         pads={'1': 'VBUS', '2': 'VBUS', '3': 'VBUS', '4': 'GATE', '5': 'VSW', '6': 'VSW', '7': 'VSW', '8': 'VSW'}),
    dict(ref='R2', fp=R0805, val='100k 1%', lcsc='C149504', mpn='0805W8F1003T5E', comment='100k 1% 0805',
         pads={'1': 'GATE', '2': 'GDRV'}),
    dict(ref='R3', fp=R0805, val='100k 1%', lcsc='C149504', mpn='0805W8F1003T5E', comment='100k 1% 0805',
         pads={'1': 'VBUS', '2': 'GATE'}),
    dict(ref='C8', fp=C0805, val='2.2uF 50V', lcsc='C377773', mpn='CL21A225KBQNNNE', comment='2.2uF 50V X5R 0805',
         pads={'1': 'VBUS', '2': 'GATE'}),
    dict(ref='C9', fp=C0805, val='470nF 50V', lcsc='C2991505', mpn='0805B474K500CT-C', comment='470nF 50V X7R 0805',
         pads={'1': 'GATE', '2': 'VSW'}),
    dict(ref='C10', fp=C0805, val='470nF 50V', lcsc='C2991505', mpn='0805B474K500CT-C', comment='470nF 50V X7R 0805',
         pads={'1': 'GATE', '2': 'VSW'}),
    dict(ref='Q2', fp='Package_TO_SOT_SMD:SOT-23', val='2N7002', lcsc='C65189', mpn='2N7002,215', comment='N-MOSFET 60V SOT-23',
         pads={'1': 'ZN', '2': GND, '3': 'GDRV'}),
    dict(ref='D4', fp='Diode_SMD:D_SOD-123', val='BZT52C6V8', lcsc='C353510', mpn='BZT52C6V8', comment='Zener 6.8V SOD-123',
         pads={'1': 'VBUS', '2': 'ZN'}),
    dict(ref='R12', fp=R0805, val='47k 1%', lcsc='C17713', mpn='0805W8F4702T5E', comment='47k 1% 0805',
         pads={'1': 'ZN', '2': GND}),
    # Back-flow diode, hold-up bank, TVS (no fuse: the PD charger limits the current, F2 guards the link)
    dict(ref='D1', fp='Diode_SMD:D_SMC', val='B540C', lcsc='C72264', mpn='B540C-13-F', comment='Schottky 40V 5A SMC',
         pads={'1': 'V15', '2': 'VSW'}),
    dict(ref='D2', fp='Diode_SMD:D_SMB', val='SMBJ22A', lcsc='C353375', mpn='SMBJ22A', comment='TVS 22V 600W SMB',
         pads={'1': 'V15', '2': GND}),
    *[dict(ref=f'C{i}', fp='flatcap', val='1000uF 35V', lcsc='C88743', mpn='35YXJ1000M12.5X20',
           comment='1000uF 35V 105C 12.5x20 radial, mounted lying flat', pads={'1': 'V15', '2': GND}) for i in (1, 2, 3, 4)],
    dict(ref='C5', fp=C0805, val='100nF 50V', lcsc='C49678', mpn='CC0805KRX7R9BB104', comment='100nF 50V X7R 0805',
         pads={'1': 'V15', '2': GND}),
    # Robin side: power out, signals, supply sense, power LED, the Iris link socket
    dict(ref='J3', fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal', val='ROBIN PWR',
         lcsc='C474881', mpn='KF301-5.0-2P', comment='Screw terminal 2P 5.0mm',
         pads={'1': 'V15', '2': GND}),
    dict(ref='J4', fp='Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical', val='ROBIN SIG', lcsc='C144395',
         mpn='B4B-XH-A(LF)(SN)', comment='JST XH 4P vertical: TX(PA2) RX(PA3) GND SENSE(J8)',
         pads={'1': 'TX', '2': 'RX', '3': GND, '4': 'SENSE'}),
    dict(ref='R7', fp=R0805, val='100k 1%', lcsc='C149504', mpn='0805W8F1003T5E', comment='100k 1% 0805 (sense top)',
         pads={'1': 'V15', '2': 'SENSE'}),
    dict(ref='R8', fp=R0805, val='10k 1%', lcsc='C17414', mpn='0805W8F1002T5E', comment='10k 1% 0805 (sense bottom)',
         pads={'1': 'SENSE', '2': GND}),
    dict(ref='R9', fp=R0805, val='5.1k', lcsc='C27834', mpn='0805W8F5101T5E', comment='5.1k 1% 0805',
         pads={'1': 'V15', '2': 'LED'}),
    dict(ref='D3', fp='LED_SMD:LED_0805_2012Metric', val='RED', lcsc='C2295', mpn='KT-0805R', comment='LED red 0805',
         pads={'1': GND, '2': 'LED'}),
    dict(ref='F2', fp='Fuse:Fuse_1812_4532Metric', val='2A PTC', lcsc='C7433877', mpn='BSMD1812-200-33V',
         comment='PTC 2A hold 33V 1812 (link VBUS)', pads={'1': 'V15', '2': 'VLINK'}),
    dict(ref='R5', fp=R0805, val='220R', lcsc='C17557', mpn='0805W8F2200T5E', comment='220R 1% 0805',
         pads={'1': 'TX', '2': 'LDP'}),
    dict(ref='R6', fp=R0805, val='220R', lcsc='C17557', mpn='0805W8F2200T5E', comment='220R 1% 0805',
         pads={'1': 'RX', '2': 'LDN'}),
    # Link to Iris: supply (12-20 V) + serial on a USB-C cable, NOT USB. Both contact rows joined; CC left open (wiring.md).
    dict(ref='J2', fp='Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', val='IRIS LINK NOT USB',
         lcsc='C165948', mpn='TYPE-C-31-M-12', comment='USB-C 16P receptacle 20V 5A',
         model='Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.wrl',
         pads={'A1': GND, 'B1': GND, 'A12': GND, 'B12': GND, 'S1': GND, 'A4': 'VLINK', 'B4': 'VLINK', 'A9': 'VLINK',
               'B9': 'VLINK', 'A6': 'LDP', 'B6': 'LDP', 'A7': 'LDN', 'B7': 'LDN'}),
]

# Placement: board mm (y up), rotation in KiCad degrees (counter-clockwise on screen).
PLACE = {
    # Left edge (away from the AZ motor): both USB-C sockets, their mouths 1.5 mm out of the board, in
    # the box wall's Type-C holes. Right edge (AZ motor side, next to the Robin): J3 and J4.
    'J1': (2.15, 37.5, 270), 'U1': (14.0, 43.5, 180), 'C7': (19.7, 45.5, 0), 'R1': (8.0, 49.4, 90),
    'C6': (10.6, 33.6, 270), 'R2': (11.0, 51.0, 180),
    'Q1': (18.0, 34.5, 0), 'R3': (13.2, 38.4, 0), 'C8': (16.8, 39.2, 0), 'C9': (21.0, 39.2, 0), 'C10': (24.4, 39.2, 0),
    'D1': (30.0, 34.0, 180), 'D2': (41.5, 30.0, 180), 'C5': (49.0, 30.0, 180),
    'C1': (20.25, 24.5, 0), 'C2': (33.25, 24.5, 0), 'C3': (46.25, 24.5, 0), 'C4': (59.25, 24.5, 0),
    'J3': (75.0, 27.0, 90), 'J4': (75.4, 39.5, 90), 'R7': (52.0, 56.0, 180), 'R8': (52.0, 59.0, 180),
    'R9': (46.0, 56.0, 180), 'D3': (42.0, 56.0, 0),
    'J2': (2.15, 18.0, 270), 'F2': (10.8, 27.5, 90), 'R5': (11.4, 16.5, 180), 'R6': (11.4, 19.5, 180),
    'J5': (22.46, 58.0, 0), 'R10': (28.96, 54.8, 0), 'R11': (28.96, 59.2, 0),
    'Q2': (7.0, 55.0, 180), 'D4': (6.5, 59.0, 180), 'R12': (11.0, 55.0, 90),
}
SILK = [  # text, x, y, size (mm), rotation
    # name block, the same three lines on every board: project, board and version, repo
    ('OpenAstroCam', 19.5, 70.0, 1.4, 0),
    ('Motus power board rev 0.1', 19.5, 67.6, 1.2, 0),
    ('github.com/birkanozer/openastrocam', 19.5, 65.4, 1.0, 0),
    ('PD IN', 4.4, 46.0, 1.0, 0), ('12-20V', 4.4, 44.3, 1.0, 0),
    ('IRIS LINK', 6.0, 11.6, 1.0, 0), ('NOT USB', 6.0, 9.9, 1.0, 0),
    ('ROBIN', 75.6, 51.6, 1.2, 0), ('+V', 67.3, 27.4, 1.2, 0), ('GND', 66.9, 32.0, 1.2, 0),
    ('12V', 18.06, 58.0, 1.0, 0), ('15V', 18.06, 55.46, 1.0, 0), ('20V', 18.06, 52.92, 1.0, 0),
    ('VOLTS', 18.06, 60.8, 1.0, 0),
    ('ONE SHUNT ONLY', 21.0, 50.4, 0.9, 0), ('NO SHUNT = 20V', 21.0, 48.9, 0.9, 0), ('UNPLUG TO CHANGE', 21.0, 47.4, 0.9, 0),
    ('TX', 69.0, 39.5, 1.0, 0), ('RX', 69.0, 42.0, 1.0, 0), ('GND', 68.6, 44.5, 1.0, 0), ('SENSE', 67.8, 47.0, 1.0, 0),
]
HOLES = [(4.0, 71.0), (76.0, 71.0), (8.0, 4.0)]  # OAE board 1.0, M3
OUTLINE = [(0, 0), (80, 0), (80, 75), (45, 75), (45, 60), (35, 60), (35, 75), (0, 75)]


# ---------------------------------------------------------------------------------------------------------------
def model(fp, path, offset=(0, 0, 0), rot=(0, 0, 0)):
    m = pcbnew.FP_3DMODEL()
    m.m_Filename = path
    m.m_Offset = pcbnew.VECTOR3D(*offset)
    m.m_Rotation = pcbnew.VECTOR3D(*rot)
    fp.Models().clear()
    fp.Models().append(m)


def add_line(fp, layer, a, b, w=0.12):
    s = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]), pcbnew.FromMM(a[1])))
    s.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(b[0]), pcbnew.FromMM(b[1])))
    s.SetLayer(layer)
    s.SetWidth(pcbnew.FromMM(w))
    fp.Add(s)


def add_rect(fp, layer, x0, y0, x1, y1, w=0.12):
    for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        add_line(fp, layer, a, b, w)


# Test pads: bare 2 mm plated holes (1 mm drill) for a probe tip or a wire loop for a clip. Not in the BOM or the CPL.
TESTPADS = [  # ref, net, label, x, y
    ('TP1', GND, 'GND', 56.0, 43.0), ('TP2', 'VLINK', 'LINK', 51.0, 43.0), ('TP3', 'V15', '+V', 46.0, 43.0),
    ('TP4', 'GATE', 'GATE', 41.0, 43.0), ('TP5', 'VBUS', 'VBUS', 36.0, 43.0), ('TP6', 'CFG1', 'CFG1', 31.0, 43.0),
]


def th_pad(fp, num, x, y, size, drill):
    p = pcbnew.PAD(fp)
    p.SetNumber(num)
    p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetShape(pcbnew.PAD_SHAPE_RECT if num == '1' else pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    p.SetDrillSize(pcbnew.VECTOR2I(pcbnew.FromMM(drill), pcbnew.FromMM(drill)))
    p.SetLayerSet(pcbnew.PAD.PTHMask())
    p.SetFPRelativePosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    fp.Add(p)


def flatcap(board):
    """12.5 x 20 mm radial electrolytic, leads bent 90 degrees so the can lies on the board (height 12.5 mm).
    Pads 5.0 mm apart at the footprint origin; the can lies toward +y (KiCad, i.e. toward the board's bottom edge)."""
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID('oac', 'CP_Radial_D12.5mm_P5.00mm_LyingFlat'))
    th_pad(fp, '1', -2.5, 0, 2.0, 1.0)
    th_pad(fp, '2', 2.5, 0, 2.0, 1.0)
    y0, y1 = 2.0, 22.0  # can from 2 mm below the pads to 22 mm (lead bend + 20 mm body)
    add_rect(fp, pcbnew.F_Fab, -6.25, y0, 6.25, y1, 0.1)
    add_rect(fp, pcbnew.F_SilkS, -6.4, y0 - 0.15, 6.4, y1 + 0.15)
    add_line(fp, pcbnew.F_SilkS, (-4.2, -1.4), (-4.2, 1.4))  # + mark beside pad 1
    add_line(fp, pcbnew.F_SilkS, (-5.6, 0), (-2.8, 0))
    add_rect(fp, pcbnew.F_CrtYd, -6.5, -1.25, 6.5, y1 + 0.25, 0.05)
    model(fp, '${KIPRJMOD}/3d/CP_D12.5x20_flat.wrl')
    return fp


def load(board, spec):
    if spec == 'flatcap':
        return flatcap(board)
    lib, name = spec.split(':')
    return pcbnew.FootprintLoad(LIB + lib + '.pretty', name)


def write_models():
    """Plain shape for the part KiCad has no model of, true to size so the render shows real heights.
    VRML units: 1 = 2.54 mm; VRML y is the board's up-screen direction (footprint -y), z is height."""
    d = os.path.join(HERE, '3d')
    os.makedirs(d, exist_ok=True)
    s = 1 / 2.54
    shape = 'Shape { appearance Appearance { material Material { diffuseColor %s } } geometry %s }'
    # KiCad's VRML reader has no Cylinder node: the can is a 32-sided prism (axis along y, 2 to 22 mm below the pads).
    n, r, zc = 32, 6.25, 6.25
    ring = [(r * math.cos(2 * math.pi * i / n), zc + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    pts = [(x, -y0, z) for y0 in (2.0, 22.0) for x, z in ring]
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    coords = ', '.join('%.4f %.4f %.4f' % (x * s, y * s, z * s) for x, y, z in pts)
    idx = ' '.join(' '.join(map(str, f)) + ' -1' for f in faces)
    with open(os.path.join(d, 'CP_D12.5x20_flat.wrl'), 'w') as f:
        f.write('#VRML V2.0 utf8\n' + shape % ('0.1 0.25 0.6', 'IndexedFaceSet { solid FALSE coord Coordinate { point [ %s ] } '
                                               'coordIndex [ %s ] }' % (coords, idx)) + '\n')


def make_board():
    board = pcbnew.BOARD()
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    ds.SetBoardThickness(pcbnew.FromMM(1.6))
    ds.m_TrackMinWidth = pcbnew.FromMM(0.2)
    ds.m_MinClearance = pcbnew.FromMM(0.15)
    ds.m_ViasMinSize = pcbnew.FromMM(0.6)
    ds.m_MinThroughDrill = pcbnew.FromMM(0.3)
    ds.m_HoleToHoleMin = pcbnew.FromMM(0.5)
    ds.m_CopperEdgeClearance = pcbnew.FromMM(0.3)
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(pcbnew.FromMM(0.2))
    nc.SetTrackWidth(pcbnew.FromMM(0.3))
    nc.SetViaDiameter(pcbnew.FromMM(0.8))
    nc.SetViaDrill(pcbnew.FromMM(0.4))

    pts = OUTLINE + [OUTLINE[0]]
    for a, b in zip(pts, pts[1:]):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1))
        board.Add(s)

    nets = {}

    def net(name):
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name)
            board.Add(n)
            nets[name] = n
        return nets[name]

    for i, (x, y) in enumerate(HOLES):
        fp = pcbnew.FootprintLoad(LIB + 'MountingHole.pretty', 'MountingHole_3.2mm_M3')
        fp.SetReference(f'H{i + 1}'); fp.Reference().SetVisible(False)
        fp.SetPosition(P(x, y)); board.Add(fp)

    for text, x, y, size, rot in SILK:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(text); t.SetPosition(P(x, y)); t.SetLayer(pcbnew.F_SilkS); t.SetTextAngleDegrees(rot)
        t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
        t.SetTextThickness(pcbnew.FromMM(size * 0.15))
        board.Add(t)

    fps = {}
    for part in PARTS:
        fp = load(board, part['fp'])
        x, y, rot = PLACE[part['ref']]
        fp.SetReference(part['ref']); fp.SetValue(part['val'])
        fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
        if 'model' in part:
            model(fp, M3D + part['model'])
        board.Add(fp)
        for pad in fp.Pads():
            n = part['pads'].get(pad.GetNumber())
            if n:
                pad.SetNet(net(n))
            # USB-C shell legs and the JST's GND pin sit too close to the edge or to tracks for 2 thermal spokes
            if pad.GetNumber() == 'S1' or (part['ref'] in ('J4', 'C7', 'R12') and n == GND):
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        fps[part['ref']] = fp
    for ref, n, label, x, y in TESTPADS:
        fp = pcbnew.FootprintLoad(LIB + 'TestPoint.pretty', 'TestPoint_THTPad_D2.0mm_Drill1.0mm')
        fp.SetReference(ref); fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
        fp.SetPosition(P(x, y)); board.Add(fp)
        for pad in fp.Pads():
            pad.SetNet(net(n))
        t = pcbnew.PCB_TEXT(board)
        t.SetText(label); t.SetPosition(P(x, y - 2.3)); t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0))); t.SetTextThickness(pcbnew.FromMM(0.15))
        board.Add(t)
    return board, fps, net


def dump_pads(fps):
    for ref, fp in fps.items():
        print(ref, PLACE[ref])
        for pad in fp.Pads():
            print(f"   {pad.GetNumber() or '-':>4} {pad.GetNetname() or '':8s} {U(pad.GetPosition())}")


# Track widths per net (mm). 3 A path at 1.5 mm on 1 oz; VBUS is 0.8 mm because the PD socket's pads are 1 mm apart.
# LINKSIG: the link's D+/D- (and the PD socket's CC lines) leave 0.3 mm pads at 0.5 mm pitch, so 0.2 mm tracks with 0.15 mm gaps there.
CLASSES = {'PWR': (1.5, ['VSW', 'V15']), 'VBUS': (0.8, ['VBUS']), 'LINK': (1.0, ['VLINK']), 'GNDC': (0.6, ['GND']),
           'LINKSIG': (0.2, ['LDP', 'LDN', 'CC1', 'CC2'])}
FREEROUTING = os.environ.get('FREEROUTING_JAR', '')


def set_classes(board):
    ns = board.GetDesignSettings().m_NetSettings
    for name, (w, nets) in CLASSES.items():
        nc = pcbnew.NETCLASS(name)
        nc.SetTrackWidth(pcbnew.FromMM(w)); nc.SetClearance(pcbnew.FromMM(0.15 if name == 'LINKSIG' else 0.2))
        nc.SetViaDiameter(pcbnew.FromMM(1.0 if w >= 0.8 else 0.8)); nc.SetViaDrill(pcbnew.FromMM(0.5 if w >= 0.8 else 0.4))
        ns.SetNetclass(name, nc)
        for n in nets:
            ns.SetNetclassPatternAssignment(n, name)
    ns.RecomputeEffectiveNetclasses()
    board.SynchronizeNetsAndNetClasses(True)


def autoroute():
    """Freerouting on the saved board (pcbnew's DSN export crashes on a board built in memory), then reload."""
    dsn, ses = PCB.replace('.kicad_pcb', '.dsn'), PCB.replace('.kicad_pcb', '.ses')
    board = pcbnew.LoadBoard(PCB)
    pcbnew.ExportSpecctraDSN(board, dsn)
    subprocess.run(['java', '-jar', FREEROUTING, '--gui.enabled=false', '-de', dsn, '-do', ses, '-mp', '40'],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, timeout=900)
    pcbnew.ImportSpecctraSES(board, ses)
    os.remove(dsn); os.remove(ses)
    # Ground goes through the two pours instead (Freerouting's thin GND tracks only cut them up); the DRC's
    # unconnected check proves every GND pad still reaches the pours.
    for t in list(board.GetTracks()):
        if t.GetNetname() == 'GND':
            board.Remove(t)
    return board


def stitch(board, pitch=4.0):
    """GND vias on a grid wherever they fit, so a pour cut up by tracks on one layer reaches the other layer.
    Skips spots near tracks, pads, holes, footprint bodies and the outline."""
    gnd, clr = board.FindNet('GND'), pcbnew.FromMM(0.3)
    r = pcbnew.FromMM(0.4)  # via 0.8 mm
    tracks = [t for t in board.GetTracks()]
    pads = [p for f in board.GetFootprints() for p in f.Pads()]
    bodies = []
    for f in board.GetFootprints():
        bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox() if f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else f.GetBoundingBox(False)
        bodies.append(bb)
    inside = pcbnew.SHAPE_POLY_SET(); inside.NewOutline()
    for x, y in OUTLINE:
        inside.Append(P(x, y))
    inside.Deflate(pcbnew.FromMM(1.2), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.05))
    n = 0
    y = 2.0
    while y < H - 1:
        x = 2.0
        while x < W - 1:
            p = P(x, y)
            ok = inside.Contains(p) and all(math.hypot(x - hx, y - hy) > 4.0 for hx, hy in HOLES)
            ok = ok and not any(bb.Contains(p) for bb in bodies)
            ok = ok and not any(t.HitTest(p, r + clr) for t in tracks)
            ok = ok and not any(pd.HitTest(p, r + clr) for pd in pads)
            if ok:
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(p); v.SetWidth(pcbnew.FromMM(0.8)); v.SetDrill(pcbnew.FromMM(0.4)); v.SetNet(gnd)
                board.Add(v); tracks.append(v); n += 1
            x += pitch
        y += pitch
    # One via beside every SMD ground pad too: small pour islands between dense parts then still reach the other layer.
    for pd in pads:
        if pd.GetNetname() != 'GND' or pd.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
            continue
        c, half = pd.GetPosition(), max(pd.GetSize().x, pd.GetSize().y) / 2
        for d in [half + pcbnew.FromMM(e) for e in (0.9, 1.4, 1.9, 2.4)]:
            for k in range(16):
                a = 2 * math.pi * k / 16
                p = pcbnew.VECTOR2I(int(c.x + d * math.cos(a)), int(c.y + d * math.sin(a)))
                if (inside.Contains(p) and not any(t.HitTest(p, r + clr) for t in tracks)
                        and not any(q.HitTest(p, r + clr) for q in pads if q.GetNetname() != 'GND')
                        and not any(q.HitTest(p, r + pcbnew.FromMM(0.15)) for q in pads)):
                    v = pcbnew.PCB_VIA(board)
                    v.SetPosition(p); v.SetWidth(pcbnew.FromMM(0.8)); v.SetDrill(pcbnew.FromMM(0.4)); v.SetNet(gnd)
                    board.Add(v); tracks.append(v); n += 1
                    break
            else:
                continue
            break
    print('stitching vias:', n)


def pours(board):
    gnd = board.FindNet('GND')
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer); z.SetNet(gnd)
        z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetMinThickness(pcbnew.FromMM(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)  # SMD pads solid, PTH with reliefs
        z.SetThermalReliefGap(pcbnew.FromMM(0.4)); z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.6))
        ol = z.Outline(); ol.NewOutline()
        for x, y in OUTLINE:
            ol.Append(P(x, y))
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def fix_islands(board, rounds=3):
    """Give every ground-pour fragment that has no via or through-hole pad one via inside it, then refill."""
    gnd, r, clr = board.FindNet('GND'), pcbnew.FromMM(0.4), pcbnew.FromMM(0.3)
    for _ in range(rounds):
        tracks = list(board.GetTracks())
        pads = [p for f in board.GetFootprints() for p in f.Pads()]
        links = [t.GetPosition() for t in tracks if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == 'GND']
        links += [p.GetPosition() for p in pads if p.GetNetname() == 'GND' and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
        added = 0
        for z in board.Zones():
            fill = z.GetFilledPolysList(z.GetLayer())
            for i in range(fill.OutlineCount()):
                frag = pcbnew.SHAPE_POLY_SET(); frag.AddOutline(fill.Outline(i))
                bb = fill.Outline(i).BBox()
                if any(bb.Contains(p) and frag.Contains(p) for p in links):
                    continue
                frag.Deflate(r + pcbnew.FromMM(0.05), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.02))
                for j in range(frag.OutlineCount()):
                    o = frag.Outline(j)
                    for k in range(0, o.PointCount(), max(1, o.PointCount() // 40)):
                        p = o.CPoint(k)
                        if (not any(t.HitTest(p, r + clr) for t in tracks if t.GetNetname() != 'GND')
                                and not any(q.HitTest(p, r + pcbnew.FromMM(0.15)) for q in pads)):
                            v = pcbnew.PCB_VIA(board)
                            v.SetPosition(p); v.SetWidth(pcbnew.FromMM(0.8)); v.SetDrill(pcbnew.FromMM(0.4))
                            v.SetNet(gnd); board.Add(v); tracks.append(v); links.append(p); added += 1
                            break
                    else:
                        continue
                    break
        if not added:
            return
        print('island vias:', added)
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def drc():
    rep = os.path.join(HERE, 'drc.json')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '--all-track-errors',
                    '-o', rep, PCB], check=True, stdout=subprocess.DEVNULL)
    r = json.load(open(rep))
    v = r.get('violations', []); u = r.get('unconnected_items', [])
    for x in v[:40]:
        print('  DRC', x['type'], '|', x['description'], '|', [i['description'] for i in x['items']])
    for x in u[:40]:
        print('  UNCONNECTED', [i['description'] for i in x['items']])
    print(f'DRC: {len(v)} violations, {len(u)} unconnected')
    return len(v) + len(u)


def fab(board):
    """Gerbers + Excellon drill (one zip, ASCII names, Protel extensions), the stencil (F.Paste is in the zip: every
    SMD part is on the top), the BOM and the placement file in the column names of Robotistan's samples, renders."""
    import shutil
    shutil.rmtree(OUT, ignore_errors=True)
    g = os.path.join(OUT, 'gerber')
    os.makedirs(g)
    cli = ['kicad-cli', 'pcb', 'export']
    subprocess.run(cli + ['gerbers', '--layers', 'F.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts',
                          '--subtract-soldermask', '-o', g, PCB], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(cli + ['drill', '--format', 'excellon', '--excellon-units', 'mm', '--excellon-separate-th',
                          '--generate-map', '--map-format', 'gerberx2', '-o', g + '/', PCB], check=True,
                   stdout=subprocess.DEVNULL)
    with zipfile.ZipFile(os.path.join(OUT, 'motus-power-board-v0.1-gerber.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(g)):
            if not f.endswith(('drl_map.gbr', '.gbrjob')):  # an upload form may read a drill map as a layer
                z.write(os.path.join(g, f), f)
    with zipfile.ZipFile(os.path.join(OUT, 'motus-power-board-v0.1-stencil-top.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for f in ('motus-power-board-F_Paste.gtp', 'motus-power-board-Edge_Cuts.gm1'):  # the stencil order needs only these
            z.write(os.path.join(g, f), f)
    shutil.rmtree(g)

    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    with open(os.path.join(OUT, 'motus-power-board-v0.1-cpl.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for part in PARTS:
            fp = fps[part['ref']]
            x, y = U(fp.GetPosition())
            w.writerow([part['ref'], f'{x:.4f}mm', f'{y:.4f}mm', 'T', round(fp.GetOrientationDegrees()) % 360])
    groups = {}
    for part in PARTS:
        groups.setdefault(part['lcsc'], []).append(part)
    with open(os.path.join(OUT, 'motus-power-board-v0.1-bom.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['Comment', 'Designator', 'Footprint', 'RobotistanPro Part', 'Manufacturer Part Number (MPN)', 'Quantity'])
        for code, ps in groups.items():
            fpname = fps[ps[0]['ref']].GetFPID().GetLibItemName().wx_str()
            w.writerow([ps[0]['comment'], ','.join(p['ref'] for p in ps), fpname, code, ps[0]['mpn'], len(ps)])

    for name, args in [('top', ['--side', 'top']), ('bottom', ['--side', 'bottom']),
                       ('iso', ['--rotate', '-45,0,30']), ('side', ['--rotate', '-90,0,0', '--zoom', '1.2'])]:
        subprocess.run(['kicad-cli', 'pcb', 'render', '-o', os.path.join(HERE, f'render-{name}.png'), '--width', '1600',
                        '--height', '1200', '--quality', 'high', '--background', 'opaque'] + args + [PCB],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


REF_AT = {'C7': (23.4, 45.5), 'U1': (12.2, 47.2)}  # reference texts moved off other print


def tidy_refs(board):
    for f in board.GetFootprints():
        if f.GetReference() in REF_AT:
            f.Reference().SetPosition(P(*REF_AT[f.GetReference()]))


def double_power_vias(board):
    """The router changes layer with one 0.4 mm via; give every supply via a twin so 2-3 A does not hang on one barrel."""
    layers, mm = (pcbnew.F_Cu, pcbnew.B_Cu), pcbnew.FromMM
    nets = ('VBUS', 'VSW', 'V15', 'VLINK')
    items = [i for i in board.GetTracks() if i.GetNetname() != 'GND'] + [p for f in board.GetFootprints() for p in f.Pads()]
    vias = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() in nets]
    done, left = 0, []
    for v in vias:
        c = v.GetPosition()
        for k in [(d, a) for d in (0.95, 1.1, 1.3) for a in range(0, 360, 15)]:
            p = pcbnew.VECTOR2I(c.x + mm(k[0] * math.cos(math.radians(k[1]))), c.y + mm(k[0] * math.sin(math.radians(k[1]))))
            twin = pcbnew.PCB_VIA(board)
            twin.SetPosition(p); twin.SetDrill(mm(0.4)); twin.SetWidth(mm(0.8)); twin.SetNet(v.GetNet())
            links = []
            for la in layers:
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(c); t.SetEnd(p); t.SetWidth(mm(0.8)); t.SetLayer(la); t.SetNet(v.GetNet()); links.append(t)
            ok = True
            for o in items:
                same = o.GetNetCode() == v.GetNetCode()
                if o.Type() == pcbnew.PCB_PAD_T and same and o.GetEffectiveShape(pcbnew.F_Cu).Collide(p, mm(0.45)):
                    ok = False  # no via in or at the edge of a solder pad
                elif o.Type() in (pcbnew.PCB_VIA_T, pcbnew.PCB_PAD_T) and o.HasHole() and o is not v and o.GetPosition() != c \
                        and o.GetEffectiveHoleShape().Collide(p, mm(0.2 + 0.52)):
                    ok = False
                elif not same and any(o.IsOnLayer(la) and o.GetEffectiveShape(la).Collide(t.GetEffectiveShape(la), mm(0.21))
                                      for la, t in zip(layers, links)):
                    ok = False
                if not ok:
                    break
            if ok:
                for i in [twin] + links:
                    board.Add(i); items.append(i)
                done += 1
                break
        else:
            left.append((v.GetNetname(), U(c)))
    print('supply vias doubled:', done, 'of', len(vias), 'no room at', left)


if __name__ == '__main__':
    board, fps, net = make_board()
    if '--pads' in sys.argv:
        dump_pads(fps)
        sys.exit(0)
    write_models()
    set_classes(board)
    if '--repour' not in sys.argv:  # --repour works on the routed board already saved
        board.Save(PCB)
    if '--place' not in sys.argv:
        if '--repour' in sys.argv:  # keep the committed routing, redo only vias and pours
            board = pcbnew.LoadBoard(PCB)
            for z in list(board.Zones()):
                board.Delete(z)
            for t in [t for t in board.GetTracks() if t.GetNetname() == 'GND' and t.Type() == pcbnew.PCB_VIA_T]:
                board.Delete(t)
            tidy_refs(board)
            if '--vias' in sys.argv:  # once, on a board routed before the twins existed
                double_power_vias(board)
        else:
            board = autoroute()
            for t in board.GetTracks():  # Freerouting leaves a stub under the 0.2 mm minimum now and then; DRC checks the gaps
                if t.Type() == pcbnew.PCB_TRACE_T and t.GetWidth() < pcbnew.FromMM(0.2):
                    t.SetWidth(pcbnew.FromMM(0.2))
            tidy_refs(board)
            double_power_vias(board)
        stitch(board)
        pours(board)
        fix_islands(board)
        board.Save(PCB)
    print('saved', PCB)
    if '--place' not in sys.argv:
        if drc():
            sys.exit(1)
        fab(board)
        print('fab files in', OUT)
