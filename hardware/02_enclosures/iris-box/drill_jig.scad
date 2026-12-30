// Drill jig: a hole through the exact centre of the camera heatsink's base, for the NTC (docs/wiring.md, camera temperature
// sensor). The heatsink sits in the guide's pocket, base against the guide; the bottom plate holds the fins.
// Pocket and guide hole are one part, so the centring does not depend on the assembly.
// Export: openscad -D 'part="guide"' -o guide-v0.1.stl drill_jig.scad   (guide | plate | fit | assembly)
// SPDX-License-Identifier: GPL-3.0-or-later
part = "assembly";

hs = [9.17, 9.17, 5.3]; // heatsink [width, length, height incl. fins], measured 2026-12-30: MEASURE YOURS
hole_d = 3;             // drill size
hole_clr = 0.15;        // guide hole over the drill
hs_clr = 0.15;          // pocket over the heatsink (total); print "fit" first
squeeze = 0.3;          // fins stand this far out of the pocket, so the screws clamp them
guide_h = 14;           // length that guides the drill
body = [34, 22];
plate_t = 5;
screw_x = 11.5;         // M3 x 16 from below into the guide, one each side
m3_pilot = 2.7;
m3_clear = 3.4;
m3_head = [6.2, 3.2];
$fn = 64;

module block(h) linear_extrude(h) offset(2) offset(-2) square(body, center = true);

module pocket(h) {
  linear_extrude(h) square([hs[0] + hs_clr, hs[1] + hs_clr], center = true);
  // corner reliefs: printed corners are round, the heatsink's are not
  for (x = [-1, 1], y = [-1, 1]) translate([x * hs[0] / 2, y * hs[1] / 2, 0]) cylinder(d = 1.2, h = h);
}

// Printed as drawn on its side "pocket up", used upside down
module guide() difference() {
  block(guide_h + hs[2] - squeeze);
  translate([0, 0, guide_h]) pocket(hs[2]);
  translate([0, 0, -1]) cylinder(d = hole_d + hole_clr, h = guide_h + 2);
  translate([0, 0, -0.01]) cylinder(d1 = hole_d + 3, d2 = hole_d, h = 1.5);      // lead-in for the drill
  for (s = [-1, 1]) translate([s * screw_x, 0, guide_h + hs[2] - squeeze - 12]) cylinder(d = m3_pilot, h = 13);
}

module plate() difference() {
  block(plate_t);
  translate([0, 0, -1]) cylinder(d = hole_d + 1.5, h = plate_t + 2);             // drill exit, chips
  for (s = [-1, 1]) translate([s * screw_x, 0, 0]) {
    translate([0, 0, -1]) cylinder(d = m3_clear, h = plate_t + 2);
    translate([0, 0, -0.01]) cylinder(d = m3_head[0], h = m3_head[1]);
  }
}

// 3 mm slice of the pocket: a five-minute print to check the heatsink's fit
module fit() difference() {
  linear_extrude(3) square([hs[0] + 6, hs[1] + 6], center = true);
  translate([0, 0, -1]) pocket(5);
}

module heatsink() color("silver") {
  linear_extrude(1.2) difference() { square([hs[0], hs[1]], center = true); circle(d = hole_d); }
  for (i = [-2 : 2]) translate([i * (hs[0] - 1) / 4 - 0.5, -hs[1] / 2, 0]) difference() {
    cube([1, hs[1], hs[2]]);
    translate([0.5 - i * (hs[0] - 1) / 4, hs[1] / 2, -1]) cylinder(d = hole_d, h = hs[2] + 2);
  }
}

module assembly() difference() {
  union() {
    color("#3a6ea5") plate();
    translate([0, 0, plate_t + hs[2]]) mirror([0, 0, 1]) heatsink();
    translate([0, 0, plate_t + guide_h + hs[2]]) mirror([0, 0, 1]) color("#e0903a") guide();
    color("#777") translate([0, 0, 1]) cylinder(d = hole_d - 0.02, h = 45);
  }
  translate([-50, -50, -1]) cube([100, 50, 100]);     // cut open at the axis
}

assert(guide_h + hs[2] - squeeze - 12 > 2, "screw holes break through the guide's top");
assert(screw_x - m3_pilot / 2 - hs[0] / 2 - hs_clr > 2, "wall between pocket and screw too thin");
if (part == "guide") guide();
else if (part == "plate") plate();
else if (part == "fit") fit();
else assembly();
