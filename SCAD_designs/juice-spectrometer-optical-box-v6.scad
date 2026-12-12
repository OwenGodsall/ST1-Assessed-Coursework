/*
  juice-spectrometer-optical-box-v6.scad
  Optical box with a built-in electronics bay. Version 6, 10 December 2026.
  Owner: Owen, Cambridge Mobile Systems Research Lab.

  WHAT STAYS EXACTLY AS IN v3 (so data stay comparable)
    The LED position, tunnel A, the cuvette well and its apertures, tunnel B, the sensor wall, window, pegs and
    pockets are the v3 geometry, lifted straight up by zo. Nothing in the optical path moves relative to anything else.

  v6 CHANGES OVER v5: the button wires no longer use the LED leg slot. They drop through their own hole at x 11 to 15,
    y 12.4 to 14.6 beside the strap. The LED end is identical to v4.

  v5 CHANGES OVER v4 (v4 and v3 are untouched)
    - OLED on the TOP face at the sensor end, face up, PCB sunk into a recess, header pins through a slot into the
      sensor cavity (wires from the OLED and sensor share that space and drop through the floor slot into the bay).
    - Button on the TOP face at the LED end, body in a pocket, its wires go through a channel and a vertical hole into
      the LED leg slot, then down into the bay.
    - Bay height cut from 32 to 16 mm: wires are soldered to the Nano (no Dupont plugs), 10 mm below the board.
    - Box 4.5 mm longer than v4 at the sensor end so that the OLED clears the lid. Height drops by 16 mm.

  v4 CHANGES OVER v3
    1. Sensor section shortened: the cavity behind the AS7343 is 16 mm deep instead of 32 mm (no jumper connector).
       The five wires are soldered to the pin tips and drop through a slot in the cavity floor into the bay.
    2. LED legs stay inside the box. The LED is no longer fed in from the rear. It snaps up into a trough from the bay
       below and a strap (led_strap) clamps it. Its flange sits in a groove, so its position matches v3. The legs hang
       down into the bay.
    3. Electronics bay under the optical block: shelves hold the Nano 33 by its end strips, with room below for the
       header pins, Dupont plugs and wires. USB opening in the rear wall. Base plate closes the bay from below.
    4. OLED window and mount on the front (LED-end) face, button on the +y side wall.

  WHY THE OLED IS NOT ON TOP
    The top surface behind the cuvette lid is only about 27 x 36 mm, and the block under it is solid or holds the sensor
    cavity. A 26.3 x 28.8 mm OLED plus a button cannot fit there. The front face of the bay can take both.

  ASSUMPTIONS (every one is a parameter; MEASURE what you can)
    - Nano 33 BLE Sense Rev2: 45 x 18 x 1.6 mm, header pins soldered pointing down, Dupont plugs underneath (26 mm below
      the board), up to 4 mm of parts and USB connector above the board.
    - OLED mounted upside down (pins at the bottom) so the header stays clear of the LED legs. Use display.setRotation(2).
      Module 28.8 mm wide x 26.3 mm tall, mounting holes 3 mm in from each edge (placeholder), glass outline 25 x 18.6 mm.
    - Button: 12 x 12 mm body, plunger 7.5 mm diameter standing 3.2 mm above the body (placeholders).
    - All v3 assumptions (cuvette window height 15 mm, board thickness, flange thickness) still apply.
*/
part = "assembly";   // assembly, box, base, lid, shim, led_strap, sensor_cap, oled_test, button_test, fit_coupon
section = false;     // assembly view: cut away the y < 0 half to see inside
$fn = 48;

// ------------------------------------------------------------ fit
tol    = 0.1;        // cuvette pocket clearance. Set from the fit coupon (smallest pocket, 12.1 mm, fitted).
led_tol = 0.1;       // LED bore clearance. Set from the fit coupon (smallest bore, 10.1 mm, fitted).
bd_tol  = 0.4;       // AS7343 pocket clearance (each side)
m3_tap = 2.8;  m3_clear = 3.4;  m3_head = 6.0;

// ------------------------------------------------------------ cuvette (your measurements)
cuv_w = 12;  cuv_d = 12;  cuv_h = 45;   // 12 x 12 outer, 10 mm path. cuv_d is along the light path. Height 45 is ASSUMED.
beam_h     = 15;    // MEASURE: cuvette base to centre of the clear window
beam_h_max = 16;    // well floor is set for this value; the shim part fills the difference
ap_d = 4;           // beam aperture diameter, front and rear of the well

// ------------------------------------------------------------ LED (your measurements)
led_d = 10;  led_fl_d = 11;  led_len = 14;
led_fl_t = 1.5;     // ASSUMED flange thickness

// ------------------------------------------------------------ AS7343 (your measurements)
bd_w = 19;  bd_h = 20;
bd_t = 1.6;         // ASSUMED board thickness
s_from_top = 4.1;   // from the photo: top edge of board to centre of sensor
pin_len  = 12;      // pins protrude from the back (your measurement)
wire_len = 2;       // clearance behind the pin tips for the soldered wires (no connector any more)
sw_d = 6;           // window through the front wall, over the sensor
foam_t = 1.0;       // foam pad on the post tips
// features on the FRONT face of the board, read from your photos (scale uncertain, +-0.5 mm: MEASURE)
hole_d = 2.4;  hole_dy = 13.9;  hole_from_top = 3.1;    // two mounting holes near the top corners
peg_d  = 2.0;  peg_l = 2.4;                             // locating pegs on the front wall go through those holes
qw_y0 = 4.8;  qw_y1 = 9.2;  qw_ztop = 2.5;  qw_zbot = 9.3;   // Qwiic connector: y range (+y side), depth below the sensor axis
qw_h  = 5.0;        // connector stands this far proud of the board (measured by owner, about 5 mm)
comp_h = 1.8;       // clearance for the small chips and solder joints below the sensor
led_y = 5.9;  led_pk = 3.6;  led_pk_d = 1.5;    // the two onboard white LEDs, either side of the sensor


// ------------------------------------------------------------ box (optical block: unchanged from v3)
axis_z = 30;
H = 44;  box_w = 36;
wall_p = 3;         // partition thickness either side of the well
x_sh   = 6;         // LED flange front face (groove front wall)
tunA = 8;  tunB = 6;
tun_w = 18;  tun_h = 18;
wall_s = qw_h + 2;  // wall in front of the AS7343 board: connector pocket depth (qw_h + 0.4) plus 1.6 mm of wall
collar_w = 2.5;  collar_h = 4;
lid_wall = 2.2;
skin_z = 12;        // height in v3 coordinates below which the solid block is now the bay

// ------------------------------------------------------------ electronics bay (new)
wall_b = 3;                                   // bay wall thickness
base_t = 3;                                   // base plate thickness
nano_len = 45;  nano_w = 18;  nano_t = 1.6;
nano_below = 10;    // MEASURE: board underside to the lowest solder joint, wire and its bend (no plugs)
nano_above = 4;     // parts and micro-USB above the board
bay_h  = ceil(nano_below + nano_t + nano_above);   // inner height of the bay
zo     = bay_h - skin_z;                      // lift of the optical block
z_nb   = bay_h - nano_above - nano_t;         // underside of the Nano
shelf_t = 2;  shelf_in = 7;                   // shelves reach in to |y| = 7, so the board edge (|y| = 9) rests 2 mm on them
oled_wall = 3;                                // front wall, thick enough for M2 screws
oled_w = 28.8;  oled_h = 26.3;  oled_zc = 15;
oled_hole = 2.5;  oled_hole_d = 2.5;  oled_pilot = 1.7;           // M2 self-tapping screws
oled_t = 1.6;  oled_rec_tol = 0.3;                                // PCB thickness (MEASURE) and recess clearance
oled_hdr_w = 12;  oled_hdr_l = 3.2;  oled_hdr_edge = 0.5;          // header slot (MEASURE the header block): 4 pins at 2.54 pitch, at the +x edge
top_ext = 4.5;
btn_body = 12;  btn_pocket = 12.4;  btn_body_h = 4.3;           // MEASURE: body height without plunger
btn_plunger_d = 7.5;  btn_plunger_h = 3.2;                        // MEASURE
btn_x = 13;
usb_w = 11;  usb_h = 5.4;

// ------------------------------------------------------------ derived
seat_z = axis_z - beam_h_max;
shim_t = beam_h_max - beam_h;
pk_l = cuv_d + tol;  pk_w = cuv_w + tol;           // pocket: l along x, w along y
tA0   = x_sh + led_len - led_fl_t + 0.3;           // end of LED bore, start of tunnel A
well_x0 = tA0 + tunA;
pk_x0 = well_x0 + wall_p;
well_x1 = pk_x0 + pk_l + wall_p;
sens_x0 = well_x1 + tunB;
bd_z0 = axis_z + s_from_top - bd_h - bd_tol;       // bottom of board pocket
cav_len = bd_t + bd_tol + pin_len + wire_len + top_ext;   // v3 was 32 mm
L = sens_x0 + wall_s + cav_len;                    // box length
oled_x0 = L - 2 - oled_h;  oled_x1 = L - 2;
bd_x_front = sens_x0 + wall_s;
hole_z = axis_z + s_from_top - hole_from_top;
x_board_rear  = bd_x_front + bd_t;
post_len      = L - x_board_rear - foam_t;
sen_cap_holes = [[14,20],[-14,20],[14,38],[-14,38]];   // (y, z) in v3 coordinates
nano_x0 = L - wall_b - 1 - nano_len;
base_posts = [[24,13.5],[24,-13.5],[46,13.5],[46,-13.5],[67,13.5],[67,-13.5]];

module xcyl(d, h, x0, y, z) { translate([x0,y,z]) rotate([0,90,0]) cylinder(d=d, h=h); }

// ============================================================ optical cuts (v3 coordinates; the caller lifts them by zo)
module optical_cuts() {
  // LED: flange groove, bore, trough open downward into the bay, room for the legs
  xcyl(led_fl_d+0.4, x_sh-4.3, 4.3, 0, axis_z);                                   // flange groove, x 4.3 to 6
  xcyl(led_d+led_tol, tA0-x_sh+0.02, x_sh-0.01, 0, axis_z);                       // bore, as v3
  translate([x_sh-0.01, -(led_d+led_tol)/2, skin_z-1]) cube([tA0-x_sh+0.02, led_d+led_tol, axis_z-skin_z+1]);   // trough
  translate([4.3, -(led_fl_d+0.4)/2, skin_z-1]) cube([x_sh-4.3, led_fl_d+0.4, axis_z-skin_z+1]);              // flange trough
  translate([1.5, -2.6, skin_z-1]) cube([2.9, 5.2, axis_z+1.2-skin_z+1]);        // leg slot, wall behind the flange stays at |y| > 2.6
  // tunnel A
  translate([tA0-0.01, -tun_w/2, axis_z-tun_h/2]) cube([tunA+0.02, tun_w, tun_h]);
  // cuvette well, open at the top through the collar
  translate([pk_x0, -pk_w/2, seat_z]) cube([pk_l, pk_w, H+collar_h-seat_z+1]);
  // beam apertures through both partitions
  xcyl(ap_d, well_x1-well_x0+2, well_x0-1, 0, axis_z);
  // tunnel B
  translate([well_x1-0.01, -tun_w/2, axis_z-tun_h/2]) cube([tunB+0.02, tun_w, tun_h]);
  // sensor window and board cavity (open at the rear)
  xcyl(sw_d, wall_s+1, sens_x0-0.5, 0, axis_z);
  translate([bd_x_front, -(bd_w/2+bd_tol), bd_z0]) cube([cav_len+1, bd_w+2*bd_tol, bd_h+2*bd_tol]);
  // front-face clearances behind the wall (as v3)
  translate([bd_x_front-comp_h, -(bd_w/2+bd_tol), bd_z0]) cube([comp_h+0.01, bd_w+2*bd_tol, (axis_z-qw_ztop)-bd_z0]);
  translate([bd_x_front-qw_h-0.4, qw_y0-0.4, axis_z-qw_zbot-0.4]) cube([qw_h+0.41, qw_y1-qw_y0+0.8, qw_zbot-qw_ztop+0.8]);
  for (s=[-1,1]) translate([bd_x_front-led_pk_d, s*led_y-led_pk/2, axis_z-led_pk/2]) cube([led_pk_d+0.01, led_pk, led_pk]);
  // wires from the soldered pin tips drop through the cavity floor into the bay
  translate([x_board_rear+1, -8, skin_z-1]) cube([(L-wall_b-0.2)-(x_board_rear+1), 16, bd_z0-skin_z+2]);
  // sensor cap screws
  for (p=sen_cap_holes) xcyl(m3_tap, 9, L-8, p[0], p[1]);
  // LED strap screws, tapped into the ceiling
  for (y=[-9,9]) translate([13.5, y, skin_z-1]) cylinder(d=m3_tap, h=9);
}

// ============================================================ main box
module box() {
 union() {
  difference() {
    union() {
      translate([0,-box_w/2,0]) cube([L, box_w, zo+H]);
      translate([pk_x0-collar_w, -pk_w/2-collar_w, zo+H-0.01]) cube([pk_l+2*collar_w, pk_w+2*collar_w, collar_h+0.01]);
    }
    translate([0,0,zo]) optical_cuts();
    // bay
    translate([oled_wall, -(box_w/2-wall_b), -1]) cube([L-wall_b-oled_wall, box_w-2*wall_b, bay_h+1]);
    // USB opening in the rear wall
    translate([L-wall_b-0.5, -usb_w/2, z_nb-0.4]) cube([wall_b+1, usb_w, usb_h]);
    // OLED on top: PCB recess, M2 pilots, header slot into the sensor cavity
    translate([oled_x0-oled_rec_tol/2, -oled_w/2-oled_rec_tol/2, zo+H-oled_t-0.1]) cube([oled_h+oled_rec_tol, oled_w+oled_rec_tol, oled_t+0.2]);
    for (sy=[-1,1]) for (sx=[0,1])
      translate([oled_x0+oled_hole+sx*(oled_h-2*oled_hole), sy*(oled_w/2-oled_hole), zo+H-oled_t-4.5]) cylinder(d=oled_pilot, h=5);
    translate([oled_x1-oled_hdr_edge-oled_hdr_l, -oled_hdr_w/2, zo+axis_z]) cube([oled_hdr_l, oled_hdr_w, H-axis_z+1]);
    // button on top: body pocket, wire channel to the LED leg slot, vertical wire hole
    translate([btn_x-btn_pocket/2, -btn_pocket/2, zo+H-btn_body_h-0.2]) cube([btn_pocket, btn_pocket, btn_body_h+1]);
    // wires leave the pocket sideways (+y), then drop down beside the LED strap into the bay. The LED leg slot,
    // trough and bore are not touched: no cut in this block reaches x < 10 or |y| < 12.
    translate([btn_x-2, 0, zo+H-btn_body_h-2.5]) cube([4, 14.5, 3.5]);
    translate([btn_x-2, 12.4, zo-1]) cube([4, 2.2, H-btn_body_h-1.5+1]);
    // base plate screws, tapped into the posts
    for (p=base_posts) translate([p[0], p[1], -1]) cylinder(d=m3_tap, h=9);
  }
  // shelves under the end strips of the Nano (no pins there), reaching in from the side walls
  for (sy=[-1,1]) for (xx=[nano_x0-0.5, nano_x0+nano_len-3.0]) {
    translate([xx, sy>0 ? shelf_in : -(box_w/2-wall_b+0.5), z_nb-shelf_t]) cube([3.5, box_w/2-wall_b-shelf_in+0.5, shelf_t]);
  }
  // posts for the base plate screws
  difference() {
    for (p=base_posts) translate([p[0], p[1], 0]) cylinder(d=7, h=10);
    for (p=base_posts) translate([p[0], p[1], -1]) cylinder(d=m3_tap, h=9);
  }
  // pegs through the sensor board's mounting holes (as v3)
  translate([0,0,zo]) for (s=[-1,1]) xcyl(peg_d, peg_l+0.01, bd_x_front-0.01, s*hole_dy/2, hole_z);
 }
}

// ============================================================ lid (v3 shape, lifted)
module lid() {
  lx = pk_l+2*collar_w+0.6;  ly = pk_w+2*collar_w+0.6;
  zc = seat_z + shim_t + cuv_h + 2;
  translate([pk_x0+pk_l/2, 0, zo+H]) difference() {
    translate([-lx/2-lid_wall, -ly/2-lid_wall, 0]) cube([lx+2*lid_wall, ly+2*lid_wall, zc-H+lid_wall]);
    translate([-lx/2, -ly/2, -1]) cube([lx, ly, zc-H+1]);
  }
}

module shim() { if (shim_t > 0) cube([cuv_w-1, cuv_d-1, shim_t]); }

// ============================================================ base plate
module base() {
  difference() {
    translate([0,-box_w/2,-base_t]) cube([L, box_w, base_t]);
    for (p=base_posts) translate([p[0], p[1], -base_t-1]) { cylinder(d=m3_clear, h=base_t+2); cylinder(d=m3_head, h=1+1.5); }
  }
}

// ============================================================ LED strap: tongue fills the trough, pushes the LED up into the bore
module led_strap() {
  zc = zo + skin_z;
  difference() {
    union() {
      translate([8.5, -12, zc-3]) cube([10.5, 24, 3]);
      translate([x_sh+0.15, -(led_d+led_tol)/2+0.15, zc-3]) cube([tA0-x_sh-0.3, led_d+led_tol-0.3, (zo+axis_z)-(zc-3)]);
    }
    xcyl(led_d+led_tol, 40, 0, 0, zo+axis_z);                    // LED seat, concave top
    for (y=[-9,9]) translate([13.5, y, zc-4]) cylinder(d=m3_clear, h=6);
  }
}

// ============================================================ sensor cap: posts press the board, no cable slot (wires go down inside)
module sensor_cap() {
  zpost = zo + hole_z - 3;
  difference() {
    union() {
      translate([L,-box_w/2,zo+skin_z]) cube([3, box_w, H-skin_z]);
      for (y=[-7,7]) xcyl(3, post_len+0.01, L-post_len, y, zpost);
    }
    for (p=sen_cap_holes) xcyl(m3_clear, 5, L-1, p[0], zo+p[1]);
  }
}

// ============================================================ test plates (print these before the box)
module oled_test() {
  // lay the OLED module in the recess: check outline, the four screw holes and the header slot
  difference() {
    translate([-4, -oled_w/2-4, 0]) cube([oled_h+8, oled_w+8, 6]);
    translate([-oled_rec_tol/2, -oled_w/2-oled_rec_tol/2, 6-oled_t-0.1]) cube([oled_h+oled_rec_tol, oled_w+oled_rec_tol, oled_t+0.2]);
    for (sy=[-1,1]) for (sx=[0,1]) translate([oled_hole+sx*(oled_h-2*oled_hole), sy*(oled_w/2-oled_hole), 6-oled_t-4.5]) cylinder(d=oled_pilot, h=5);
    translate([oled_h-oled_hdr_edge-oled_hdr_l, -oled_hdr_w/2, -1]) cube([oled_hdr_l, oled_hdr_w, 8]);
  }
}
module button_test() {
  difference() {
    translate([0,0,0]) cube([4*20+4, 40, 3]);
    for (i=[0:3]) translate([14+i*20, 10, -1]) cylinder(d=btn_plunger_d-0.5+0.5*i, h=5);     // plunger holes 7.0, 7.5, 8.0, 8.5
    for (i=[0:3]) translate([14+i*20-(btn_body+0.2+0.1*i)/2, 22, 1.8]) cube([btn_body+0.2+0.1*i, btn_body+0.2+0.1*i, 2]);   // body pockets 12.2 to 12.5
  }
}

// ============================================================ fit coupon (unchanged from v3)
module fit_coupon() {
  for (i=[0:3]) translate([i*24,0,0]) difference() {
    cube([22,22,10]);
    translate([11-(cuv_w+0.1+0.1*i)/2, 11-(cuv_d+0.1+0.1*i)/2, 2]) cube([cuv_w+0.1+0.1*i, cuv_d+0.1+0.1*i, 10]);
  }
  for (i=[0:3]) translate([i*24,26,0]) difference() {
    cube([22,22,10]);
    translate([11,11,2]) cylinder(d=led_d+0.1+0.1*i, h=10);
  }
  translate([0,52,0]) difference() {
    cube([30,30,6]);
    translate([15-(bd_w+0.4)/2, 15-(bd_t+0.4)/2, 2]) cube([bd_w+0.4, bd_t+0.4, 10]);
  }
}

// ============================================================ assembly
module ghosts() {
  translate([0,0,zo]) {
    color("lightskyblue",0.5) translate([pk_x0+(pk_l-cuv_d)/2, -cuv_w/2, seat_z+shim_t]) cube([cuv_d, cuv_w, cuv_h]);
    color("gold",0.9) { xcyl(led_d, led_len-led_fl_t, x_sh, 0, axis_z); xcyl(led_fl_d, led_fl_t, x_sh-led_fl_t, 0, axis_z); }
    color("seagreen",0.9) translate([bd_x_front, -bd_w/2, axis_z+s_from_top-bd_h]) cube([bd_t, bd_w, bd_h]);
    color("seagreen",0.9) translate([bd_x_front+bd_t, -6.35, axis_z+s_from_top-bd_h+1.2]) cube([pin_len, 12.7, 2.5]);
    color("white",0.9) translate([bd_x_front-qw_h, qw_y0, axis_z-qw_zbot]) cube([qw_h, qw_y1-qw_y0, qw_zbot-qw_ztop]);
  }
  color("navy",0.9) translate([nano_x0, -nano_w/2, z_nb]) cube([nano_len, nano_w, nano_t]);                         // Nano
  color("navy",0.6) translate([nano_x0+4.7, -7.62-1.27, z_nb-2.5-14]) cube([35.6, 2.54, 16.5]);                     // Dupont plugs, -y row
  color("navy",0.6) translate([nano_x0+4.7,  7.62-1.27, z_nb-2.5-14]) cube([35.6, 2.54, 16.5]);                     // +y row
  color("orange",0.9) translate([oled_x0, -oled_w/2, zo+H-oled_t]) cube([oled_h, oled_w, oled_t]);               // OLED
  color("red",0.9) translate([btn_x-btn_body/2, -btn_body/2, zo+H-btn_body_h]) cube([btn_body, btn_body, btn_body_h+3.2]); // button
}
function oled_pcb_t_vis() = 1.6;

module assembly() {
  difference() {
    union() {
      color("#555555") box();
      color("#444444") base();
      color("#777777") lid();
      color("#888888") led_strap();
      color("#888888") sensor_cap();
      ghosts();
    }
    if (section) translate([-20,-60,-10]) cube([L+60,60,zo+H+80]);
  }
}

// ============================================================ dispatch (print orientations applied)
if      (part == "assembly")    assembly();
else if (part == "box")         translate([0,0,zo+H+collar_h]) rotate([180,0,0]) box();     // printed upside down: bay opening up
else if (part == "base")        translate([0,0,base_t]) base();
else if (part == "lid")         { zt = seat_z+shim_t+cuv_h+2+lid_wall; translate([0,0,zt+0]) rotate([180,0,0]) translate([0,0,-zo]) lid(); }
else if (part == "shim")        shim();
else if (part == "led_strap")   translate([0,0,-(zo+skin_z-3)]) led_strap();
else if (part == "sensor_cap")  translate([-(zo+skin_z),0,L+3]) rotate([0,90,0]) sensor_cap();
else if (part == "oled_test")   oled_test();
else if (part == "button_test") button_test();
else if (part == "fit_coupon")  fit_coupon();
