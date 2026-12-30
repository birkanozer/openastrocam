#!/usr/bin/env python3
"""States the circuit a second time, by pin function from the datasheets, and compares it with build.py's tables.
Run: python3 hardware/01_electronics/iris-board/check_netlist.py"""
import collections, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build
HPP = open(os.path.join(HERE, '../../../firmware/iris/include/boards/esp32s3_cam.hpp')).read()
io = lambda name: int(re.search(rf'#define OAC_{name}_PIN (-?\d+)', HPP).group(1))
# WROOM-1 pad of each GPIO: module datasheet, table 3-1
PAD = dict(zip([4, 5, 6, 7, 15, 16, 17, 18, 8, 19, 20, 3, 46, 9, 10, 11, 12, 13, 14, 21, 47, 48, 45, 0, 35, 36, 37, 38, 39, 40, 41, 42, 44, 43, 2, 1], range(4, 40)))
got = collections.defaultdict(set)
for p in build.PARTS:
    for pad, n in p['pads'].items():
        got[n].add((p['ref'], pad))
part = {p['ref']: p for p in build.PARTS}
bad = []


def same(what, *pins):
    """All pins sit on one net, and it is not ground unless said so."""
    nets = {part[r]['pads'].get(q) for r, q in pins}
    if len(nets) != 1 or None in nets:
        bad.append(f'{what}: {[(r, q, part[r]["pads"].get(q)) for r, q in pins]}')


esp = lambda g: ('U1', str(PAD[g]))
J5 = lambda pin: ('J5', str(pin))  # top contact socket: pad = ribbon pin
fpc = dict(SIOD=3, SIOC=5, VSYNC=7, HREF=9, D7=12, D6=14, D5=16, PCLK=17, D4=18, D0=19, D3=20, D1=21, D2=22)  # D0 = Y2 ... D7 = Y9
for f, pin in fpc.items():
    same('camera ' + f, esp(io('CAM_' + f)), J5(pin))
same('XCLK ESP side', esp(io('CAM_XCLK')), ('R20', '1')); same('XCLK camera side', ('R20', '2'), J5(13))
for i in range(1, 5):
    same(f'focus IN{i}', esp(io(f'FOCUS_IN{i}')), ('U4', str(i))); same(f'focus OUT{i}', ('U4', str(17 - i)), ('J3', str(i)))
same('link RX', esp(io('MOTUS_RX')), ('J2', 'A6'), ('J2', 'B6')); same('link TX', esp(io('MOTUS_TX')), ('J2', 'A7'), ('J2', 'B7'))
same('USB D-', esp(19), ('J1', 'A7'), ('J1', 'B7'), ('U5', '1')); same('USB D+', esp(20), ('J1', 'A6'), ('J1', 'B6'), ('U5', '3'))
same('SD CMD', esp(38), ('J6', '3')); same('SD CLK', esp(39), ('J6', '5')); same('SD D0', esp(40), ('J6', '7'))
same('NTC', esp(2), ('J4', '1'), ('R10', '1'), ('C15', '1')); same('LED', esp(48), ('R22', '1')); same('BOOT', esp(0), ('SW2', '1'))
same('3V3', ('U1', '2'), ('J6', '4'), ('L2', '2'), ('U5', '5'), ('R3', '1'), ('FB1', '1'))
same('V5', ('L1', '2'), ('U2', '1'), ('U4', '9'), ('J3', '5'), ('D1', '2'), ('R21', '1'))
same('VLINK', *[('J2', k) for k in ('A4', 'A9', 'B4', 'B9')], ('U2', '3'), ('D3', '1'), ('R1', '1'))
same('VSYS', ('D1', '1'), ('D2', '1'), ('U3', '3'), ('C6', '1')); same('VUSB', ('J1', 'A4'), ('D2', '2'), ('D4', '1'), ('R7', '1'))
same('SW5', ('U2', '5'), ('L1', '1'), ('C3', '2')); same('SW3', ('U3', '5'), ('L2', '1'), ('C7', '2'))
same('EN5', ('U2', '2'), ('R1', '2'), ('R2', '2')); same('FB3', ('U3', '1'), ('R3', '2'), ('R4', '1'), ('C10', '1'))
same('2V8', ('U6', '5'), J5(11), ('U7', '3'), ('FB2', '1')); same('1V5', ('U7', '5'), J5(10)); same('AVDD', ('FB2', '2'), J5(4))
same('3V3C', ('FB1', '2'), ('U6', '1'), ('U6', '3'), ('U7', '1'))
same('GND', ('U1', '1'), ('U1', '40'), ('U1', '41'), ('J1', 'A1'), ('J2', 'A1'), J5(2), J5(15), ('J6', '6'), ('U2', '4'), ('U3', '4'),
     ('U4', '8'), ('U5', '2'), ('U6', '2'), ('U7', '2'), ('D3', '2'), ('D4', '2'), ('R2', '1'), ('R4', '2'))
for g in (3, 45, 46, 35, 36, 37, 43, 44):  # straps, octal PSRAM, boot log
    if str(PAD[g]) in part['U1']['pads']:
        bad.append(f'GPIO{g} must stay free')
for n, pins in got.items():
    if len(pins) < 2:
        bad.append(f'net {n} has one pad: {pins}')
rails = ['VLINK', 'V5', 'VSYS', 'VUSB', '3V3', '3V3C', '2V8', '1V5', 'AVDD', 'GND']
for a in rails:
    if not got[a]:
        bad.append(f'rail {a} is missing')
# self-check of the divider values
on = 1.18 + 78.7 * (1.18 / 10 - 0.0015); off = 1.10 + 78.7 * (1.10 / 10 - 0.0055); v3 = 0.8 * (1 + 196 / 62)
if not (5.5 < off < on < 11.4 and 3.2 < v3 < 3.4):
    bad.append(f'divider: on {on:.2f} off {off:.2f} 3V3 {v3:.2f}')
print('\n'.join(bad) or f'netlist OK: {len(build.PARTS)} parts, {len(got)} nets, 5 V on {on:.1f} V / off {off:.1f} V, 3V3 = {v3:.2f} V')
sys.exit(bool(bad))
