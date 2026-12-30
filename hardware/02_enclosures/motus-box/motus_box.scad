// OAC Motus box v0.1: lid and Robin E3 tray. Frame: X = OAE model x (+ = AZ motor side), Y = towards the mount's front (-z),
// Z = height over the power board's top face. Two printed parts:
//   lid:  one piece over the power board (replaces the OAE ESP and driver lids) and over the Robin beside the AZ motor
//   tray: an open box, the Robin E3 stands in it component side up, long stepper side towards the mount; the lid screws onto it from above
$fn = 40; e = 0.01;
// screen: stock Ender 3 LCD (ENH12864Z-1), sizes from Creality's own CAD (github.com/Creality3DPrinting/Ender-3).
//   screen_front, screen_back: hand-held case on the LCD's own ribbon, not fixed to the mount; a hanging hole and four
//   magnets (6 x 3 mm, as in the camera cap) in its back.  dock: magnet plate, strapped to a tripod leg.
//   cover: L-shaped, closes the opening over and in front of the Robin's screen socket (J26); a notch lets the cable out sideways.
show = "assembly";                 // assembly | lid | tray | screen_front | screen_back | dock | cover | robin | board | lcd
explode = 0;                       // assembly only: mm between the parts, 0 = closed, 40 = taken apart
mount = "";                        // an STL of the mount in this frame, drawn grey in the assembly; not in the repo, the OAE model is CC BY-NC
under = 15; top = 17.6; wall = 2; fw = 2.3;  // tallest power board part is 14 mm; the mount's body comes down to 19.5 mm at 65 deg. The lid's top is one plane: it prints on it
xi = 61.5; zr = 84.5;              // Robin corner: stepper side at x = xi, power end at z = zr
pcb = -8.4;                        // Robin's top face, below the power board's: 25 mm from the Robin's underside to the lid's, for the cables
floor_ = pcb - 6.5; ft = 2.4;     // tray underside and thickness; 2.5 mm under the Robin for solder tails
bx = [60, 134.5]; bz = [-18.8, 100.5];       // outside of the Robin bay (z in mount direction); 14 mm behind the Robin for a 2 x 0.75 mm2 supply cable to its J2
tab = -6;                          // where the lid's rear rib rests in a notch of the tray's wall
bosses = [[70, bz[0] + 4], [bx[1] - 4, bz[0] + 4], [70, bz[1] - 4], [112, bz[1] - 4]];  // M3 heat-set inserts in the box walls, screws from above
ms = [[-36, -15.35, 12.6, 20], [36, -15.35, 12.6, 20], [-37.5, 60.2, 2.6, 12], [30.5, 61.05, 2.6, 12]];   // lid to mount: x, z, height under the head, M3 length.
                                   // The mount's holes (4.2 mm, for M3 inserts) end at -7.7 in front, -10.2 at the rear: tips stay above
rh = [[20.40, 3.0], [82.55, 3.0], [2.57, 38.0], [34.34, 40.6], [98.22, 67.5]]; // vendor size drawing, V1.1_003
lean = 12; sy = -34.2;             // screen tilt and its centre along the mount
xb = bx[1] + .3 + (top - floor_) * tan(lean);               // lower back edge of the screen case
print = false;                     // true: each part lies as it should be printed; none needs supports
// LCD frame, used by the screen parts: x right, y up, z = 0 the PCB's back
lh = [[-43.95, -24], [43.95, -24], [-43.95, 40.9], [43.95, 40.9]];   // LCD holes
mg = [[-18, -18], [18, -18], [-18, 18], [18, 18]]; md = 6.15; mt = 3.3;   // magnets, the same pattern in the case and the dock
ss = [28, -10];                                                      // shell to plate, one each side
module rbox(x, y, h) { translate([2 - x / 2, -y / 2, 0]) cube([x - 4, y, h]); translate([-x / 2, 2 - y / 2, 0]) cube([x, y - 4, h]);
  for (i = [-1, 1], j = [-1, 1]) translate([i * (x / 2 - 2), j * (y / 2 - 2), 0]) cylinder(r = 2, h = h); }
module box(a, b) translate(a) cube(b - a);
module at(x, z) translate([x, -z, 0]) children();
module zb(x0, x1, z0, z1, h0, h1) box([x0, -z1, h0], [x1, -z0, h1]);   // box given in mount z
module frontslope() translate([-42, 0, 0]) rotate([90, 0, 90]) linear_extrude(71)   // under the tilted body at 65 deg; 45 deg, prints without support
  polygon([[-17, top], [-8, top], [7, top - 15], [7, top - 17.4], [-7.8, under], [-17, under]]);
module lid() difference() {
  union() {
    zb(-42, 42, 10, 57.5, under, top);
    frontslope();
    zb(29, 42, -19.5, 17, under, top);                                    // strip over the Robin ports
    zb(-42, -40.3, 10.5, 63.8, -4, under + 1); zb(-42, -33.2, 63, 65.6, 1.5, under + 1); zb(26.2, 35.2, 63, 65.6, 1.5, under + 1); 
    zb(-42, -40.3, .3, 10.6, .2, under + 1);                             // walls, on the base's step
    zb(40.3, 42, 45.5, 57.5, 11.5, under + 1);   // right side open from the front post to the rear rib: the cables to the Robin
    zb(-42, 35.2, 57, 65.6, under, top); zb(-42, 35.2, 64, 65.6, 7.5, under + 1);   // rear wall, open below: the AZ slider moves there
    zb(31.5, 42, -19.5, -10.2, 0, under + 1);                            // front corners: screw through the board into the mount
    zb(-38.9, -31.5, -19.5, -10.2, 0, top); zb(-42, -31.5, 0, 20, under, top);   // left corner: up to the lid's
    zb(-42, -31.5, -19.5, 0.4, 11.2, top);                               // top face, so it prints from the bed; the slot under it takes the base's own wall
    zb(-42, -33.2, 56.2, 63.8, -4, under + 1); zb(-42, -36.5, 53.2, 57, 0, under + 1);   // rear corners: on the mount, with a foot on the board's edge
    zb(26.2, 35.2, 56.2, 63.8, -4, under + 1); zb(26.2, 35.2, 53.2, 57, 0, under + 1);
    // over the Robin
    zb(41, bx[1], bz[0] + 1.8, 49, under, top); zb(bx[0], bx[1], bz[0], bz[1], under, top);
    zb(41, bx[0] - .3, bz[0] + 1.8, bz[0] + 4.3, 4, under + 1);          // bridge ribs, front and rear
    zb(41, bx[0] - .3, 45.5, 48.5, -4, under + 1); zb(42.4, bx[0] - .3, 45.5, 48.5, floor_, under + 1);   // the rear rib stands on the mount's base (x to 42)
    zb(bx[0] - 1, bx[0] + 1.2, 45.5, 48.5, tab + .1, under + 1);         // and its tongue on the tray's half-height wall
    zb(bx[0] + .3, bx[0] + 2.3, 45.5, 61.5, under - 6, under + 1);       // free edge, up to the next rib
    for (q = [[42.5, 20, 132.1], [33, 40.5, 117], [bx[0] + .3, 60.5, 117]]) zb(q[0], q[2], q[1] - 1, q[1] + 1, under - 6, under + 1);   // stiffening ribs, along the cables, between the vents, not over the Robin's screw terminals (x 120.7 on)
    zb(97, 99, bz[0] + fw + .4, bz[1] - wall - .4, under - 6, under + 1);   // and one across
  }
  for (p = ms) at(p[0], p[1]) { translate([0, 0, -9]) cylinder(d = 3.6, h = 40); translate([0, 0, p[2]]) cylinder(d = 6.2, h = 30); }   // head pockets keep 0.9 mm or more to every face
  for (p = bosses) at(p[0], p[1]) cylinder(d = 3.4, h = 40);   // plain holes, the heads stand on the lid
  zb(102.2, 125.6, -20, 3, 0, 40); zb(100.7, 126.7, -20, 4.5, top - 1.6, 40);   // opening over the Robin's screen socket
  zb(-42.1, -39.2, -20, -0.01, -1, 11.2);                                // the base's own wall
  for (z = [18.05, 37.55]) zb(-41.2, -39, z - 5.2, z + 5.2, -5, 4.2);   // room for the sockets: the wall is 0.8 mm thick there
  for (z = [18.05, 37.55]) translate([-43, -z, 1.63]) rotate([90, 0, 90]) linear_extrude(4)   // PD and Iris USB-C: the socket's own shape (8.94 x 3.26 mm)
    hull() for (y = [-2.85, 2.85]) translate([y, 0]) circle(d = 3.9);                        // plus 0.3 mm; its mouth stands 0.5 mm inside the wall's face
  zb(-21, -9, -8, 3, 0, 30); zb(-2, 7, -2.5, 2, 0, 30);                  // voltage jumper, power LED
  for (x = [-34 : 7 : 30]) zb(x, x + 3, 36, 50, 0, 30);                  // vents: capacitors
  for (d = [14, 34, 54, 75]) for (k = [-1 : 1]) zb(xi + 8, xi + 24, zr - d + k * 5 - 1.5, zr - d + k * 5 + 1.5, 0, 40);   // motor drivers
}
module tray() difference() {
  union() {
    zb(bx[0], bx[1], bz[0], bz[1], floor_, floor_ + ft);
    zb(bx[1] - wall, bx[1], bz[0], bz[1], floor_, under);
    zb(bx[0], bx[1], bz[0], bz[0] + fw, floor_, under);
    zb(bx[0], bx[1], bz[1] - wall, bz[1], floor_, under);
    zb(bx[0], bx[0] + 1.2, bz[0], bz[1], floor_, (floor_ + under) / 2);  // half-height wall towards the mount, the cables come in over it
    for (p = bosses) {                                                   // 45 degrees below, from the wall's face: prints without support
      r = p[1] < 0; at(p[0], r ? bz[0] : bz[1]) mirror([0, r ? 1 : 0, 0]) translate([-4, 0, 0]) rotate([90, 0, 90]) linear_extrude(8)
        polygon([[0, under], [8, under], [8, under - 6], [2, under - 12], [0, under - 12]]);
    }
    for (p = rh) at(xi + p[1], zr - p[0]) translate([0, 0, floor_]) cylinder(d = 6, h = pcb - 1.6 - floor_);
  }
  for (p = rh) at(xi + p[1], zr - p[0]) translate([0, 0, floor_ - 1]) cylinder(d = 2.6, h = 12);   // through: M3 x 6 cut their own thread, tip stays inside
  for (p = bosses) at(p[0], p[1]) translate([0, 0, under - 7]) cylinder(d = 4, h = 8);
  zb(bx[0] - 1, bx[0] + 1.3, 84.6, 95, pcb - 2, under);                 // slot for the Robin's supply cable
  zb(bx[0] - 1, bx[0] + 1.3, 45.2, 48.8, tab, under);                   // notch for the lid's rear rib
  for (i = [0 : 8]) zb(xi + 12, xi + 32, zr - 90 + i * 9, zr - 87 + i * 9, floor_ - 1, floor_ + 5);
  zb(102.2, 125.6, bz[0] - 1, bz[0] + fw + .1, pcb + 1, 40);           // screen plug, cable leaves sideways
  zb(xi + 1.65, xi + 17.05, bz[0] - 1, bz[0] + 3, pcb - .4, pcb + 2.6);   // TF card
  zb(xi + 1.65, xi + 17.05, bz[0] + 1.1, bz[0] + 3, pcb - .4, pcb + 3);  // its slot stands 1.1 mm out of the board
  at(xi + 26.1, bz[0]) translate([0, 0, pcb + 2]) rotate([90, 0, 0]) mirror([0, 0, 1]) {   // mini USB: Robin's socket ends 2.5 mm behind the wall's face,
    translate([0, 0, -1.7]) linear_extrude(3) square([11.6, 7.8], center = true);                 // so the plug's body goes into a chamfered recess
    hull() { translate([0, 0, -.8]) linear_extrude(e) square([11.6, 7.8], center = true); translate([0, 0, e]) linear_extrude(e) square([13.2, 9.4], center = true); }
    translate([0, 0, -4]) linear_extrude(4) polygon([[-4.2, 2.3], [4.2, 2.3], [4.2, -1], [3.2, -2.3], [-3.2, -2.3], [-4.2, -1]]);   // the socket's own shape
  }
}
module screen_front() difference() {
  union() {
    translate([0, 0, -22.9]) rbox(98, 92, 38.3);
    translate([0, 53, 11.9]) cylinder(d = 16, h = 3.5); translate([0, 0, 11.9]) linear_extrude(3.5) polygon([[-14, 45], [14, 45], [6.6, 57.5], [-6.6, 57.5]]);   // hanging tab
  }
  translate([0, 53, 0]) cylinder(d = 8, h = 20);
  translate([0, -47, -24]) cube([15, 5, 6.2]);                           // ribbon
  translate([-47, -44, -24]) cube([94, 88, 37]);
  translate([-40.1, -17.8, 0]) cube([79.8, 52.6, 20]);                   // glass
  translate([31.1, -33.5, 0]) cylinder(d = 10, h = 20);                  // knob shaft
  for (y = ss, k = [-1, 1]) translate([k * 46, y, -16.5]) rotate([0, 90 * k, 0]) { cylinder(d = 3.4, h = 5); translate([0, 0, 1.2]) cylinder(d1 = 3.4, d2 = 7, h = 1.85); }
}
module screen_posts() difference() {
  for (p = lh) translate([p[0], p[1], 6]) cylinder(d = 6, h = 7.5);
  for (p = lh) translate([p[0], p[1], 5]) cylinder(d = 2.6, h = 8.5);    // M3 x 10 cut their own thread
}
module screen_back() difference() {
  union() {
    translate([-46.8, -43.8, -22.9]) cube([93.6, 87.6, 2.4]);
    for (y = ss, k = [0, 1]) mirror([k, 0, 0]) translate([37.8, y - 5, -21]) cube([9, 10, 8.5]);
    for (p = mg) translate([p[0], p[1], -21]) cylinder(d = 10, h = 2.5);
  }
  for (y = ss, k = [-1, 1]) translate([k * 47, y, -16.5]) rotate([0, -90 * k, 0]) cylinder(d = 4, h = 7);   // heat-set inserts
  for (p = mg) translate([p[0], p[1], -23]) cylinder(d = md, h = mt + .1);
}
module dock() difference() {                                             // z = 0 lies on the leg; 20 mm hook-and-loop strap
  rbox(50, 50, 16);
  rotate([90, 0, 0]) translate([0, 0, -30]) linear_extrude(60) polygon([[-11, -.01], [11, -.01], [2, 9], [-2, 9]]);
  for (x = [-17.5, 14]) translate([x, -10.5, -1]) cube([3.5, 21, 20]);
  translate([-17.5, -10.5, 13.5]) cube([35, 21, 5]);                     // the strap lies below the face
  for (p = mg) translate([p[0], p[1], 16 - mt]) cylinder(d = md, h = 5);
}
module cover() difference() {                                            // two springy tongues; print top face down
  union() {
    zb(100.9, 126.5, bz[0], 4.3, top - 1.5, top);
    zb(102.4, 125.4, bz[0], bz[0] + 1.6, pcb + 1.2, top);
    for (x = [102.4, 124.2]) zb(x, x + 1.2, -11, -1, under - 3, top - 1);
    for (x = [102.45, 125.35]) at(x, -1) translate([0, 0, under - .9]) rotate([90, 0, 0]) translate([0, 0, -10]) cylinder(d = 1.3, h = 10, $fn = 16);
  }
  zb(106, 122, bz[0] - 1, bz[0] + 3, pcb, pcb + 14);                           // cable, any shape up to 16 x 13 mm
  zb(109, 118, 3.3, 5, 0, 40);                                           // fingernail notch
}
module lcd_dummy() {
  translate([-46.5, -43.5, 0]) cube([93, 87, 1.5]); translate([-46.5, -26.5, 4.5]) cube([93, 70, 1.5]);
  translate([-39.67, -17.31, 6]) cube([78.9, 51.6, 8.6]); translate([-16.5, 28.5, -20]) cube([48, 10, 20]);
  translate([8.5, -34.5, -10]) cylinder(d = 13, h = 10); translate([31.1, -33.5, 1.5]) cylinder(d = 6, h = 24); translate([31.1, -33.5, 17]) cylinder(d = 25, h = 13);
}
module cable() {                          // 2 x 0.75 mm2, 7 mm sheath behind the Robin, its bare wires turn into J2
  translate([58, -88.6, pcb + 2]) rotate([0, 90, 0]) cylinder(d = 7, h = 57); zb(xi + 59.5, xi + 70, 84.6, 97.5, pcb, pcb + 9);
}
module robin_dummy() at(xi, zr) {     // local: x = Robin's y from the stepper side, y = Robin's x from the power end
  difference() { translate([0, 0, pcb - 1.6]) cube([70.25, 100.75, 1.6]); for (p = rh) translate([p[1], p[0], pcb - 5]) cylinder(d = 3.4, h = 9); }
  // [y, x, size y, size x, height above the PCB]; places from the vendor drawing; screw terminals measured (20 mm with the PCB), other heights estimated
  for (q = [[.4, 3, 6, 12.8, 11], [.4, 25, 6, 53.5, 11], [2, 86.5, 14.7, 15.35, 2], [22.3, 91.2, 7.6, 9.55, 4], [31.6, 75, 10.3, 25.7, 7],
            [42, 91.3, 20.4, 9.4, 9], [42, 71, 18.6, 20.4, 9], [59.2, 0, 11, 10.8, 18.4], [59.6, 11.2, 10.5, 31.4, 18.4], [42, 0, 16, 6.4, 11],
            [60, 43, 10, 50, 7], [24, 1.5, 7, 7, 8], [7.8, .5, 7, 7, 8], [9, 7.7, 13, 73.6, 12], [41, 7, 12, 14, 8]]) translate([q[0], q[1], pcb]) cube([q[2], q[3], q[4]]);
}
module flip() if (print) rotate([180, 0, 0]) children(); else children();
if (show == "lid") flip() lid();
if (show == "tray") tray();
if (show == "screen_front") flip() { screen_front(); screen_posts(); }
if (show == "screen_back") screen_back();
if (show == "dock") dock();
if (show == "cover") flip() cover();
if (show == "lcd") lcd_dummy();
if (show == "robin") robin_dummy();
module board_dummy() { difference() { box([-40, -55.6, -1.6], [40, 19.4, 0]); box([-5, 4.4, -3], [5, 20, 3]); }
  for (i = [0 : 3]) translate([20.25 + 13 * i - 40, -33.1, 6.25]) rotate([90, 0, 0]) cylinder(d = 12.5, h = 20);
  zb(29.8, 40, 20.7, 31.3, 0, 14); zb(32.6, 38.4, 6.1, 18.6, 0, 14.5);
  zb(-40.5, -33, 13.55, 22.55, 0, 3.3); zb(-40.5, -33, 33.05, 42.05, 0, 3.3); }
if (show == "board") board_dummy();
if (show == "assembly") {
  color("DarkOrange") translate([0, 0, 2 * explode]) lid();
  color("White") translate([0, 0, 3 * explode]) cover();
  color("Gold") translate([0, 0, -explode]) tray();
  color("RoyalBlue") robin_dummy();
  color("ForestGreen") board_dummy();
  if (mount != "") color("DimGray") import(mount);
}
