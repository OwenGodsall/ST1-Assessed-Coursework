/*
  juice-spectrometer-optical-box.scad
  Small optical box for the juice spectrometer. New design, 18 November 2026.
  Owner: Owen, Cambridge Mobile Systems Research Lab.

  LAYOUT (light travels along +X, z = 0 is the underside of the box):

    [LED mount + cable exit] -> tunnel A -> [cuvette well, 4 mm apertures] -> tunnel B -> [AS7343 mount]
      rear cap (x < 0)                                                                    rear cap (x > L)

  LIGHT-TIGHTNESS
    - The cuvette well is a pocket cut in a full-width, full-height block. There is no gap beside the cuvette
      through which light can travel. The only openings are the two 4 mm apertures on the optical axis.
    - The well opens at the top only. A collar around it and a lid skirt that overlaps it make a stepped joint.
    - The tunnels are closed on all sides (printed with a bridged roof, so print with supports or ironing off).
    - The LED and the AS7343 are inserted from the rear and sealed by the rear caps. Cables leave through a slot in each cap.

  ASSUMPTIONS (confirm; each one is a parameter):
    - Cuvette 12 x 12 mm outer, 10 mm path, 45 mm tall (height assumed). Window height is NOT known: beam_h = 15 mm is a placeholder (MEASURE).
    - AS7343 board is 19 mm wide (y) x 20 mm tall (z), 1.6 mm thick, pins along the bottom edge pointing out of the back.
      Front-face features (two mounting holes, Qwiic box, LEDs, chips) were read from photos, so each is +-0.5 mm. MEASURE.
      The Qwiic box is on the +y side (the left as you look at the board from the cuvette side). Turn the board around and it will not fit.
    - LED flange thickness 1.5 mm, and the 14 mm overall length includes the flange.
    - No mounting holes are used on the AS7343 board. It is held by a tight pocket and two posts on the rear cap.
    - M3 screws: 2.8 mm holes for thread-forming into PETG, 3.4 mm clearance in the caps.
*/

part = "assembly";   // assembly, box, lid, shim, led_cap, sensor_cap, fit_coupon
section = false;     // assembly view: cut away the y < 0 half to see inside
$fn = 48;

// ------------------------------------------------------------ fit
tol    = 0.25;       // cuvette pocket clearance. Set from the fit coupon.
led_tol = 0.3;       // LED bore clearance
bd_tol  = 0.4;       // AS7343 pocket clearance (each side)
m3_tap = 2.8;  m3_clear = 3.4;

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
conn_len = 15;      // ASSUMED allowance for the jumper connector behind the pins
sw_d = 6;           // window through the front wall, over the sensor
foam_t = 1.0;       // foam pad on the post tips
// features on the FRONT face of the board, read from your photos (scale uncertain, +-0.5 mm: MEASURE)
hole_d = 2.4;  hole_dy = 13.9;  hole_from_top = 3.1;    // two mounting holes near the top corners
peg_d  = 2.0;  peg_l = 2.4;                             // locating pegs on the front wall go through those holes
qw_y0 = 4.8;  qw_y1 = 9.2;  qw_ztop = 2.5;  qw_zbot = 9.3;   // Qwiic connector: y range (+y side), depth below the sensor axis
qw_h  = 4.0;        // connector stands this far proud of the board (photo suggests 3 to 4 mm)
comp_h = 1.8;       // clearance for the small chips and solder joints below the sensor
led_y = 5.9;  led_pk = 3.6;  led_pk_d = 1.5;    // the two onboard white LEDs, either side of the sensor

// ------------------------------------------------------------ box
axis_z = 30;
H = 44;  box_w = 36;
wall_p = 3;         // partition thickness either side of the well
x_sh   = 6;         // LED flange shoulder position
tunA = 8;  tunB = 6;
tun_w = 18;  tun_h = 18;
wall_s = 6;         // wall in front of the AS7343 board, thick enough for the connector pocket
collar_w = 2.5;  collar_h = 4;
lid_wall = 2.2;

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
cav_len = bd_t + bd_tol + pin_len + conn_len + 3;
L = sens_x0 + wall_s + cav_len;                    // box length
led_cap_holes = [[14,22],[-14,22],[14,38],[-14,38]];   // (y, z)
sen_cap_holes = [[14,15],[-14,15],[14,35],[-14,35]];
bd_x_front = sens_x0 + wall_s;
hole_z = axis_z + s_from_top - hole_from_top;
x_board_rear  = bd_x_front + bd_t;
post_len      = L - x_board_rear - foam_t;

module xcyl(d, h, x0, y, z) { translate([x0,y,z]) rotate([0,90,0]) cylinder(d=d, h=h); }

// ============================================================ main box
module box() {
 union() {
  difference() {
    union() {
      translate([0,-box_w/2,0]) cube([L, box_w, H]);
      translate([pk_x0-collar_w, -pk_w/2-collar_w, H-0.01]) cube([pk_l+2*collar_w, pk_w+2*collar_w, collar_h+0.01]);
    }
    // LED: flange passage from the rear, shoulder at x_sh, bore to the tunnel
    xcyl(led_fl_d+0.4, x_sh+1, -1, 0, axis_z);
    xcyl(led_d+led_tol, tA0-x_sh+0.02, x_sh-0.01, 0, axis_z);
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
    translate([sens_x0+wall_s, -(bd_w/2+bd_tol), bd_z0]) cube([cav_len+1, bd_w+2*bd_tol, bd_h+2*bd_tol]);
    // cap screws
    // front-face clearances behind the wall: below the sensor row (chips, solder), deeper pocket for the Qwiic box, two LED pockets
    translate([bd_x_front-comp_h, -(bd_w/2+bd_tol), bd_z0]) cube([comp_h+0.01, bd_w+2*bd_tol, (axis_z-qw_ztop)-bd_z0]);
    translate([bd_x_front-qw_h-0.4, qw_y0-0.4, axis_z-qw_zbot-0.4]) cube([qw_h+0.41, qw_y1-qw_y0+0.8, qw_zbot-qw_ztop+0.8]);
    for (s=[-1,1]) translate([bd_x_front-led_pk_d, s*led_y-led_pk/2, axis_z-led_pk/2]) cube([led_pk_d+0.01, led_pk, led_pk]);
    for (p=led_cap_holes) xcyl(m3_tap, 9, -1, p[0], p[1]);
    for (p=sen_cap_holes) xcyl(m3_tap, 9, L-8, p[0], p[1]);
  }
  // locating pegs for the board's two mounting holes
  for (s=[-1,1]) xcyl(peg_d, peg_l+0.01, bd_x_front-0.01, s*hole_dy/2, hole_z);
 }
}

// ============================================================ lid (stepped joint over the collar)
module lid() {
  lx = pk_l+2*collar_w+0.6;  ly = pk_w+2*collar_w+0.6;
  zc = seat_z + shim_t + cuv_h + 2;
  translate([pk_x0+pk_l/2, 0, H]) difference() {
    translate([-lx/2-lid_wall, -ly/2-lid_wall, 0]) cube([lx+2*lid_wall, ly+2*lid_wall, zc-H+lid_wall]);
    translate([-lx/2, -ly/2, -1]) cube([lx, ly, zc-H+1]);
  }
}

module shim() { if (shim_t > 0) cube([cuv_w-1, cuv_d-1, shim_t]); }

// ============================================================ LED rear cap: boss presses the flange, slot lets the wires out
module led_cap() {
  difference() {
    union() {
      translate([-3,-box_w/2,0]) cube([3, box_w, H]);
      xcyl(led_fl_d, x_sh-led_fl_t, -0.01, 0, axis_z);
    }
    translate([-4,-4,axis_z-2]) cube([4+x_sh, 8, 4]);                 // wire slot, 8 x 4 mm
    for (p=led_cap_holes) xcyl(m3_clear, 5, -4, p[0], p[1]);
  }
}

// ============================================================ AS7343 rear cap: posts press the board, slot lets the jumper wires out
module sensor_cap() {
  zpost = hole_z - 3;
  difference() {
    union() {
      translate([L,-box_w/2,0]) cube([3, box_w, H]);
      for (y=[-7,7]) xcyl(3, post_len+0.01, L-post_len, y, zpost);
    }
    translate([L-1,-8,bd_z0-1]) cube([5, 16, 8]);                     // cable slot, 16 x 8 mm, at the pin row
    for (p=sen_cap_holes) xcyl(m3_clear, 5, L-1, p[0], p[1]);
  }
}

// ============================================================ fit coupon
module fit_coupon() {
  for (i=[0:3]) translate([i*24,0,0]) difference() {
    cube([22,22,10]);
    translate([11-(cuv_w+0.1+0.1*i)/2, 11-(cuv_d+0.1+0.1*i)/2, 2]) cube([cuv_w+0.1+0.1*i, cuv_d+0.1+0.1*i, 10]);
  }
  for (i=[0:3]) translate([i*24,26,0]) difference() {
    cube([22,22,10]);
    translate([11,11,2]) cylinder(d=led_d+0.1+0.1*i, h=10);           // LED bore trials
  }
  translate([0,52,0]) difference() {
    cube([30,30,6]);
    translate([15-(bd_w+0.4)/2, 15-(bd_t+0.4)/2, 2]) cube([bd_w+0.4, bd_t+0.4, 10]);   // board slot trial
  }
}

// ============================================================ assembly
module ghosts() {
  color("lightskyblue",0.5) translate([pk_x0+(pk_l-cuv_d)/2, -cuv_w/2, seat_z+shim_t]) cube([cuv_d, cuv_w, cuv_h]);
  color("gold",0.9) { xcyl(led_d, led_len-led_fl_t, x_sh, 0, axis_z); xcyl(led_fl_d, led_fl_t, x_sh-led_fl_t, 0, axis_z); }
  color("seagreen",0.9) translate([bd_x_front, -bd_w/2, axis_z+s_from_top-bd_h]) cube([bd_t, bd_w, bd_h]);
  color("seagreen",0.9) translate([bd_x_front+bd_t, -6.35, axis_z+s_from_top-bd_h+1.2]) cube([pin_len, 12.7, 2.5]);
  color("white",0.9) translate([bd_x_front-qw_h, qw_y0, axis_z-qw_zbot]) cube([qw_h, qw_y1-qw_y0, qw_zbot-qw_ztop]);   // Qwiic box
}
module assembly() {
  difference() {
    union() {
      color("#555555") box();
      color("#777777") translate([0,0,0]) lid();
      color("#888888") led_cap();
      color("#888888") sensor_cap();
      ghosts();
    }
    if (section) translate([-20,-60,-5]) cube([L+60,60,H+80]);
  }
}

// ============================================================ dispatch (print orientations applied)
if      (part == "assembly")   assembly();
else if (part == "box")        box();
else if (part == "lid")        { zt = seat_z+shim_t+cuv_h+2+lid_wall; translate([0,0,zt]) rotate([180,0,0]) lid(); }
else if (part == "shim")       shim();
else if (part == "led_cap")    translate([H,0,3]) rotate([0,-90,0]) led_cap();
else if (part == "sensor_cap") translate([0,0,L+3]) rotate([0,90,0]) sensor_cap();
else if (part == "fit_coupon") fit_coupon();
