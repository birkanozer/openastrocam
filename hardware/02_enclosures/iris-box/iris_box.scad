// OAC Iris box for the m43 board (hardware/01_electronics/iris-board): the board lies flat, parts up; the camera looks down through its hole.
// Printed parts: base, lid, baffle, gauge (centres the lens), ring (one per eyepiece), depth_gauge (8 mm eyepiece only).
//   openscad -o base.stl -D 'part="base"' iris_box.scad        ring: -D 'part="ring"' -D eyepiece=12.5
// Frame: optical axis = z axis, z = 0 the board's underside, x and y as on the board (its middle is 0,0). Millimetres.
// SPDX-License-Identifier: GPL-3.0-or-later
part = "assembly";   // base | lid | baffle | gauge | ring | depth_gauge | assembly | section | clash
eyepiece = 12.5;     // 25 | 12.5 | 8
$fn = 96; e = 0.01;

// --- board, from hardware/01_electronics/iris-board/build.py
bd = 58; pcb_t = 1.6;
screws = [[-26.5, 26.5], [26.5, -11.5], [-26.5, -26.5]];
rest = [27, 12];                       // plain support, no part legs there
lens_out = 2.4;                        // lens front below the board's underside: barrel 4 mm less the board
sink_top = pcb_t + 2.4 + 5.3;          // camera body and heatsink
usb = [[1, -2.9], [-1, 18.5]];         // side, y
jst_y = -15.9; sd_y = -21.65;

// --- box
wall = 3; gap = 1.5; gap_ant = 4;      // gap_ant: free room at the antenna's edge
floor_top = -2.5; under = -6.5;        // the floor holds balls and magnets; part legs reach 2 mm below the board, trim them
in_top = 21; lid_t = 2;                // room for the NTC cable's turn above the heatsink
xi = bd / 2 + gap; y0 = -bd / 2 - gap; y1 = bd / 2 + gap_ant; ri = 3; ro = 5;
lid_scr = [[-xi - 0.4, y0 - 0.4], [xi + 0.4, y0 - 0.4], [-xi - 0.4, y1 + 0.4], [xi + 0.4, y1 + 0.4]];
play = 0.5;                            // the board can shift this much on its screws

// --- kinematic seat: 3 balls in V grooves, 5 magnets 8 x 3; none at 52 degrees, the antenna is above it
seat_r = 24.3; seat_or = 29.5; bore = 19.2;
ball_d = 5; ball_out = 3; groove = 3.2; ball_a = [90, 210, 330];
mag_d = 8.15; mag_t = 3.3; mag_a = [8, 128, 172, 248, 292]; scr_a = [30, 150, 270]; key_a = 30;
seat_gap = ball_out - ball_d / 2 + (ball_d / 2 * sqrt(2) - groove);
zs = under - seat_gap;                 // the ring's seat plane

// --- eyepieces: housing OD, eye relief with the Barlow, eye lens below the rim. MEASURE yours (README.md)
tab = [[25, 33, 18, 3], [12.5, 33, 9, 3], [8, 33, 5, 3]];
row = [for (r = tab) if (r[0] == eyepiece) r][0];
rim_gap = row[2] - row[3] - 1.5;       // rim to lens front; the aperture stop sits 1.5 mm behind the front glass
z_rim = -lens_out - rim_gap;
r_grip = row[1] / 2 + 0.5;
shoulder = z_rim + 1.6 <= under + 2;   // room for a stop at the rim; if not, depth_gauge sets the depth
z_bot = min(zs - 8, z_rim - 10);
assert(r_grip + 1.5 < bore, "the eyepiece housing does not fit the box's bore");
assert(z_rim < floor_top - 0.3, "the eyepiece rim would touch the baffle");
assert(seat_r - mag_d / 2 - bore > 0.8 && seat_or - seat_r - mag_d / 2 > 0.8, "thin wall beside a magnet");
assert(min(xi, -y0) >= bd / 2 + play + 0.5, "the board needs room to shift");
assert(-floor_top + under + mag_t <= -0.6 || floor_top - under - mag_t >= 0.6, "thin floor over a magnet");

module rbox(d, r, z0, z1) translate([0, 0, z0]) linear_extrude(z1 - z0)
  hull() for (x = [-xi - d + r, xi + d - r], y = [y0 - d + r, y1 + d - r]) translate([x, y]) circle(r);
module slot3(s, y, w, z0, z1, x0 = xi - 1, x1 = xi + wall + 1)   // rounded window through the wall at side s
  hull() for (dy = [-1, 1], z = [z0 + 1, z1 - 1]) translate([s * x0, y + dy * (w / 2 - 1), z]) rotate([0, s * 90, 0]) cylinder(r = 1, h = x1 - x0, $fn = 24);

module base() difference() {
  union() {
    difference() { rbox(wall, ro, under, in_top); rbox(0, ri, floor_top, in_top + 1); }
    for (p = screws) translate([p[0], p[1], floor_top - e]) cylinder(d = 5, h = -floor_top + e);
    translate([rest[0], rest[1], floor_top - e]) cylinder(d = 4, h = -floor_top + e);
  }
  translate([0, 0, under - 1]) cylinder(r = bore, h = 10);
  for (p = screws) translate([p[0], p[1], under + 0.8]) cylinder(d = 1.7, h = 10, $fn = 24);
  for (p = lid_scr) translate([p[0], p[1], in_top - 9]) cylinder(d = 1.7, h = 10, $fn = 24);
  for (a = ball_a) rotate(a) translate([seat_r, 0, under - 1]) cylinder(d = ball_d + 0.2, h = 1 + ball_d - ball_out, $fn = 48);
  for (a = mag_a) rotate(a) translate([seat_r, 0, under - 1]) cylinder(d = mag_d, h = 1 + mag_t, $fn = 48);
  rotate(key_a) translate([26, -2.1, under - 1]) cube([4.2, 4.2, 3.6]);
  for (u = usb) slot3(u[0], u[1], 15, -1, 7.8);                 // the plug's body goes through
  slot3(-1, jst_y, 18, 0.4, 10);                                // motor plug
  slot3(1, sd_y, 13.5, -0.8, 6.6);                              // microSD card, tall enough to pinch it
  hull() for (z = [-1, 7]) translate([xi + 0.9, sd_y, z]) rotate([0, 90, 0]) scale([1, 1.9]) cylinder(r1 = 4, r2 = 6, h = 2.2);  // finger recess, 0.9 mm of wall left
  for (x = [-22 : 5.5 : 22]) translate([x - 1.25, y0 - wall - 1, 7]) cube([2.5, wall + 2, 10]);
  for (x = [-22 : 5.5 : 22]) translate([x - 1.25, y1 - 1, 7]) cube([2.5, wall + 2, 10]);
}

module lid() difference() {
  union() {
    rbox(wall, ro, in_top, in_top + lid_t);
    difference() { rbox(-0.25, ri - 0.25, in_top - 2, in_top + e); rbox(-1.65, ri - 1, in_top - 3, in_top); }
    for (x = [-1, 1], y = [-1, 1]) translate([x * 3.1, y * 3.1, sink_top + 1]) cylinder(d1 = 2.8, d2 = 4, h = in_top - sink_top - 1 + e, $fn = 24);  // hold the heatsink down over 1 mm foam pads
  }
  for (p = lid_scr) translate([p[0], p[1], in_top - 3]) { cylinder(d = 2.4, h = 10, $fn = 24); translate([0, 0, 3 + lid_t - 0.8]) cylinder(d = 4.4, h = 5, $fn = 32); }
  for (y = [-20 : 5 : 25]) for (x = [-17, 17]) if (true) translate([x - 9, y - 1.1, in_top - 3]) cube([18, 2.2, 10]);
  for (y = [-15, -10, 10, 15]) translate([-6, y - 1.1, in_top - 3]) cube([12, 2.2, 10]);
}

module baffle() difference() { cylinder(r = 21, h = 0.8); translate([0, 0, -1]) cylinder(d = 14, h = 3);
  translate([0, 0, 0.4]) difference() { cylinder(r = 18, h = 3); translate([0, 0, -1]) cylinder(r = 13, h = 5); } }   // the groove clears the NTC socket's legs. Glued on the floor over the bore: keeps metal rims off the solder, stops light

module gauge() difference() {   // from below into the bore: its hub takes the lens, so the lens sits on the bore's axis
  union() { cylinder(r = bore + 4, h = 3); cylinder(r = bore - 0.12, h = 3 + floor_top - under - 0.3); cylinder(d = 13, h = 3 - under - 0.4); }
  translate([0, 0, -1]) cylinder(d = 8.05, h = 20);
}

module ring() difference() {
  union() {
    rotate_extrude() polygon([[0, z_bot], [25, z_bot], [25, min(zs - 8, z_bot + 0.01)], [25, zs - 8 - 4.5 > z_bot ? zs - 12.5 : z_bot], [seat_or, max(zs - 8, z_bot)], [seat_or, zs], [0, zs]]);
    translate([0, 0, zs - e]) cylinder(r = bore - 0.6, h = max(under + 2, z_rim + (shoulder ? 1.6 : -2)) - zs);   // light lip, stands in the box's bore
    rotate(key_a) translate([26.6, -1.5, zs - e]) cube([2.6, 3, seat_gap + 1.8]);
  }
  translate([0, 0, z_bot - 1]) cylinder(r = r_grip, h = z_rim - z_bot + 1 + (shoulder ? 0 : 20));
  translate([0, 0, z_bot - 1]) cylinder(r = 10, h = 60);
  for (a = ball_a) rotate(a) translate([bore + 0.4, 0, zs]) rotate([0, 90, 0]) linear_extrude(20) polygon([[-groove - 1, -groove - 1 - groove], [-1, -groove - 1], [groove, 0], [-1, groove + 1]]);
  for (a = mag_a) rotate(a) translate([seat_r, 0, zs - mag_t]) cylinder(d = mag_d, h = 5, $fn = 48);
  for (a = scr_a) rotate(a) {
    translate([5, 0, z_bot + 4]) rotate([0, 90, 0]) cylinder(d = 3.4, h = 40, $fn = 24);
    translate([r_grip + 2.6, -2.9, z_bot - 1]) cube([2.7, 5.8, 8.3]);    // M3 nut, pushed in from below
  }
}

module depth_gauge() difference() {   // on the table; ring upside down on it, push the eyepiece in until it touches
  cylinder(r = 31, h = 8 + z_rim - zs); translate([0, 0, 8]) cylinder(r = bore + 0.3, h = 20);
  rotate(-key_a) translate([26, -2.5, 4]) cube([6, 5, 20]);
}

module board() import(str("board.stl"));
module ghosts() { color("#2f8f5b") board(); color("#222") translate([0, 0, -lens_out]) cylinder(d = 7.9, h = 4); color("#333") translate([-4.31, -4.31, pcb_t]) cube([8.62, 8.62, 2.4]); color("#aab") translate([-4.6, -4.6, pcb_t + 2.4]) cube([9.17, 9.17, 5.3]); }
module eyepiece_ghost() color("#555") translate([0, 0, z_rim - 25]) difference() { cylinder(d = row[1], h = 25); translate([0, 0, 25 - row[3]]) cylinder(d = 20, h = 10); }
module all(x = 0) { color("#d9a441") ring(); color("#e8e8e8") translate([0, 0, x]) base(); translate([0, 0, 2 * x]) ghosts(); color("#222") translate([0, 0, floor_top + x]) baffle(); color("#c8d4e0") translate([0, 0, 3 * x]) lid(); eyepiece_ghost(); }

if (part == "base") translate([0, 0, -under]) base();
else if (part == "lid") translate([0, 0, in_top + lid_t]) rotate([180, 0, 0]) lid();
else if (part == "baffle") baffle();
else if (part == "gauge") gauge();
else if (part == "ring") translate([0, 0, -z_bot]) ring();
else if (part == "depth_gauge") { assert(!shoulder, "this ring has its own stop"); depth_gauge(); }
else if (part == "section") difference() { all(); translate([0, -100, -100]) cube(200); }
else if (part == "exploded") all(28);
else if (part == "clash") intersection() { union() { base(); lid(); translate([0, 0, floor_top]) baffle(); } translate([0, 0, 0.05]) board(); }
else all();
