/*
  juice-spectrometer-rig.scad
  Parametric sample station for the juice identification spectrometer.
  Owner: Owen, Cambridge Mobile Systems Research Lab. First iteration, 12 November 2026.

  LAYOUT (optical axis along +X, bench top is z = 0, beam height is axis_z):

    [lamp] -> [diffuser] -> [cuvette holder] -> [interface plate] -> [cassette]
                                                                    A: AS7343 (now)
                                                                    B: slit + collimator + grating + detector arm (later)

  Both cassettes dock on the same interface plate (same 4 screws, same 2 dowels),
  so changing detector means changing one part.

  HOW TO USE
    1. Set part = "assembly" and cfg = "A" or "B" to inspect.
    2. Print the fit coupon first (part = "fit_coupon") and set tol from it.
    3. Set the values marked MEASURE from calipers before printing anything else.
    4. Export one part at a time (part = "holder", and so on).

  ASSUMPTIONS (confirm; none of these has been measured):
    - 1 cm PMMA cuvette, 12.5 x 12.5 x 45 mm outer.
    - Window centre height of the cuvette (beam_h) is not known. 15 mm is a placeholder.
    - AS7343 board outline and sensor offset are placeholders (bd_w, bd_h, s_off_y, s_off_z).
    - Heatsink and LED star board are placeholders (20 mm star, 10 x 10 mm contact window).
    - M3 hardware. Holes are sized for thread-forming screws into PETG (2.8 mm) and clearance (3.4 mm).
    - Dowel pins are 3 mm rod (for example cut from a 3 mm steel or brass rod).
*/

// ============================================================ selector
part = "assembly";   // assembly, bench, lamp, lamp_lid, diffuser_ref, holder, holder_lid, shim,
                     // plate, cassette_a, cassette_a_cap, tray_b, tray_b_lid, turntable, arm,
                     // lens_ring, fit_coupon
cfg  = "A";          // "A" = AS7343 cassette, "B" = grating cassette (assembly view only)
arm_deg  = 30;       // detector arm angle in the assembly view (cassette B)
grat_deg = 15;       // grating rotation in the assembly view (cassette B)
show_lids = false;   // assembly view: show lamp, holder and tray lids
$fn = 48;

// ============================================================ print fit
tol     = 0.25;      // clearance added to the cuvette pocket. Set from the fit coupon.
m3_clear = 3.4;
m3_tap   = 2.8;
m3_head  = 6.4;
dowel_hole_blind = 3.0;   // press fit for 3 mm rod
dowel_hole_slide = 3.2;   // slip fit for 3 mm rod

// ============================================================ sample and optics
cuv_w = 12.5;        // cuvette outer width
cuv_h = 45;          // cuvette outer height
beam_h     = 15;     // MEASURE: cuvette base to window centre
beam_h_max = 16;     // pocket floor is set for this value; shim part fills the difference
axis_z = 30;         // optical axis height above bench top
ap_d   = 4;          // interface plate aperture diameter (replace the plate to change it)

// ============================================================ placeholders to MEASURE
bd_w = 18;  bd_h = 18;        // AS7343 breakout outline (width, height)
s_off_y = 0; s_off_z = 0;     // sensor centre offset from board centre
sb_w = 18;  sb_h = 18;        // board outline on the detector arm (cassette B)

// ============================================================ grating option (cassette B)
grat_w = 25;  grat_h = 25;  grat_t = 1.5;   // transmission slide or film in a mount
lens_d = 25.4; lens_t = 3;                  // collimating lens, optional (focal length about 50 mm)
lens_f = 50;                                // slit to lens distance, informative only

// ============================================================ main dimensions
floor_t = 6;
bench_l = 135; bench_w = 60; bench_t = 6; rail_w = 4; rail_h = 3;

lamp_x0 = 0;  lamp_l = 50;  lamp_w = 46;  lamp_h = 60;
hold_x0 = 50; hold_l = 30;  hold_w = 36;  hold_h = 40;  step_h = 7; step_in = 2;
seat_z  = axis_z - beam_h_max;
shim_t  = beam_h_max - beam_h;
lid_wall = 2.2;

plate_x0 = 80; plate_t = 6; plate_w = 60; plate_h = 60;
cas_x0   = 86;                 // front face of both cassettes
tray_x0  = cas_x0;
pivot_x  = 95;                 // grating pivot, measured from the tray front face
arm_r    = 60;

// bolt positions in global x, y (bench holes, one set per module)
lamp_bolts   = [[12,20],[12,-20],[38,20],[38,-20]];
holder_bolts = [[57,11],[57,-11],[73,11],[73,-11]];
casA_bolts   = [[96,18.5],[96,-18.5],[113,18.5],[113,-18.5]];
tray_bolts   = [[100,11],[100,-11],[120,11],[120,-11]];
all_bolts    = concat(lamp_bolts, holder_bolts, casA_bolts, tray_bolts);

// interface patterns, (y, z)
fl_pat    = [[26,8],[26,52],[-26,8],[-26,52]];   // cassette flange screws into the plate
dowel_pat = [[0,10],[0,50]];                     // cassette dowels
ph_bolts  = [[14,30],[-14,30]];                  // plate to holder screws
ph_dowels = [[14,22],[-14,22]];                  // plate to holder dowels

// ============================================================ helpers
module xcyl(d, h, x0, y, z) { translate([x0,y,z]) rotate([0,90,0]) cylinder(d=d, h=h); }
module rail_groove(x0, len) { translate([x0, -(rail_w+0.5)/2, -1]) cube([len, rail_w+0.5, rail_h+1.3]); }
module foot_holes(list, xoff=0) { for (b=list) translate([b[0]-xoff, b[1], -1]) cylinder(d=m3_tap, h=9); }

// ============================================================ bench
module bench() {
  difference() {
    union() {
      translate([0,-bench_w/2,-bench_t]) cube([bench_l, bench_w, bench_t]);
      translate([0,-rail_w/2,0]) cube([bench_l, rail_w, rail_h]);       // key rail sets the lateral position
    }
    for (b=all_bolts) translate([b[0], b[1], -bench_t-1]) {
      cylinder(d=m3_clear, h=bench_t+2);
      cylinder(d=m3_head, h=bench_t/2+1);                                 // head counterbore underneath
    }
  }
}

// ============================================================ lamp housing
module lamp() {
  difference() {
    translate([lamp_x0,-lamp_w/2,0]) cube([lamp_l, lamp_w, lamp_h]);
    translate([6,-17,floor_t]) cube([lamp_l-10, 34, lamp_h]);             // cavity, open top
    xcyl(12, 8, lamp_l-6, 0, axis_z);                                     // exit aperture, 12 mm
    translate([-1,-5,axis_z-5]) cube([8,10,10]);                          // heatsink contact window, 10 x 10
    xcyl(20.4, 2, 4.5, 0, axis_z);                                        // star board pocket (inner face)
    for (s=[-1,1]) xcyl(m3_tap, 5, 2, s*7.5, axis_z);                     // star screws, placeholder spacing
    translate([30,-19,3]) cube([2.8, 38, lamp_h]);                        // diffuser slot (2.5 mm acrylic)
    for (s=[-1,1]) for (x=[4,46]) translate([x, s*20, lamp_h-10]) cylinder(d=m3_tap, h=11);   // lid screws
    foot_holes(lamp_bolts);
    rail_groove(-1, lamp_l+2);
  }
}

module diffuser_ref() {   // reference only, cut from 2.5 mm opal acrylic
  translate([30.15,-18.5,4]) cube([2.5, 37, 50]);
}

module lamp_lid() {
  difference() {
    union() {
      translate([lamp_x0,-lamp_w/2,lamp_h]) cube([lamp_l, lamp_w, 3]);
      translate([0,0,lamp_h-3]) difference() {
        translate([6.2,-16.8,0]) cube([39.6, 33.6, 3.01]);
        translate([7.7,-15.3,-1]) cube([36.6, 30.6, 5]);
      }
    }
    for (s=[-1,1]) for (x=[4,46]) translate([x, s*20, lamp_h-1]) cylinder(d=m3_clear, h=6);
  }
}

// ============================================================ cuvette holder
module holder() {
  translate([hold_x0,0,0]) difference() {
    union() {
      translate([0,-hold_w/2,0]) cube([hold_l, hold_w, hold_h-step_h]);
      translate([step_in, -hold_w/2+step_in, 0]) cube([hold_l-2*step_in, hold_w-2*step_in, hold_h]);
    }
    translate([hold_l/2-(cuv_w+tol)/2, -(cuv_w+tol)/2, seat_z]) cube([cuv_w+tol, cuv_w+tol, hold_h]);
    xcyl(ap_d, hold_l+2, -1, 0, axis_z);                                   // beam aperture through both walls
    for (p=ph_bolts)  xcyl(m3_tap, 9, hold_l-8, p[0], p[1]);               // plate screws, rear face
    for (p=ph_dowels) xcyl(dowel_hole_blind, 6, hold_l-5, p[0], p[1]);     // plate dowels
    foot_holes(holder_bolts, hold_x0);
    rail_groove(-1, hold_l+2);
  }
}

module holder_lid() {   // stepped skirt gives a labyrinth joint
  lx = hold_l-2*step_in+0.6;  ly = hold_w-2*step_in+0.6;
  z0 = hold_h-step_h;
  zc = seat_z + shim_t + cuv_h + 2;
  translate([hold_x0+hold_l/2, 0, z0]) difference() {
    translate([-lx/2-lid_wall, -ly/2-lid_wall, 0]) cube([lx+2*lid_wall, ly+2*lid_wall, zc-z0+lid_wall]);
    translate([-lx/2, -ly/2, -1]) cube([lx, ly, zc-z0+1]);
  }
}

module shim() {   // sits under the cuvette, thickness fills beam_h_max - beam_h
  if (shim_t > 0) cube([cuv_w-1, cuv_w-1, shim_t]);
}

// ============================================================ interface plate (replaceable)
module plate() {
  translate([plate_x0,0,0]) difference() {
    translate([0,-plate_w/2,0]) cube([plate_t, plate_w, plate_h]);
    xcyl(ap_d, plate_t+2, -1, 0, axis_z);
    for (p=ph_bolts) { xcyl(m3_clear, plate_t+2, -1, p[0], p[1]); xcyl(m3_head, 4, plate_t-3, p[0], p[1]); }
    for (p=ph_dowels) xcyl(dowel_hole_blind, 4.5, -1, p[0], p[1]);         // blind from the holder side
    for (p=fl_pat)    xcyl(m3_tap, 6, plate_t-5, p[0], p[1]);              // cassette screws
    for (p=dowel_pat) xcyl(dowel_hole_blind, 4.5, plate_t-3.5, p[0], p[1]);
    rail_groove(-1, plate_t+2);
  }
}

// ============================================================ cassette A: AS7343
module cassette_a() {
  translate([cas_x0,0,0]) difference() {
    union() {
      translate([0,-30,0]) cube([4, 60, 60]);                              // flange
      translate([0,-22,0]) cube([34, 44, 60]);                             // body
    }
    translate([9,-15,15]) cube([26, 30, 30]);                              // cavity, open at the rear
    xcyl(8, 7.5, -1, 0, axis_z);                                           // sensor window
    translate([6, -s_off_y-(bd_w+0.4)/2, axis_z-s_off_z-(bd_h+0.4)/2]) cube([3.01, bd_w+0.4, bd_h+0.4]);   // board pocket
    for (p=fl_pat)    xcyl(m3_clear, 6, -1, p[0], p[1]);
    for (p=dowel_pat) xcyl(dowel_hole_slide, 4.5, -1, p[0], p[1]);
    for (y=[-18.5,18.5]) for (z=[12,48]) xcyl(m3_tap, 11, 24, y, z);       // cap screws
    foot_holes(casA_bolts, cas_x0);
    rail_groove(-1, 36);
  }
}

module cassette_a_cap() {   // press a foam pad between the cap lip and the board. MEASURE the stack.
  translate([cas_x0+34,0,0]) difference() {
    union() {
      translate([0,-22,0]) cube([3, 44, 60]);
      translate([-4,-14.8,15.2]) cube([4, 29.6, 29.6]);
    }
    for (y=[-18.5,18.5]) for (z=[12,48]) xcyl(m3_clear, 5, -1, y, z);
    translate([-5,-5,40]) cube([10, 10, 25]);                              // cable slot, bend the cable and add foam
    rail_groove(-5, 10);
  }
}

// ============================================================ cassette B: slit, collimator, grating, detector arm
tray_bolts_l = [for (b=tray_bolts) [b[0]-tray_x0, b[1]]];

module tray_b() {
  translate([tray_x0,0,0]) difference() {
    union() {
      difference() {
        translate([0,-65,0]) cube([170, 130, 64]);
        translate([6,-62,floor_t]) cube([161, 124, 70]);
      }
      translate([58,-62,floor_t-0.1]) cube([7, 124, 64-floor_t+0.1]);                // lens rib, full height, light-tight
      for (b=tray_bolts_l) translate([b[0],b[1],floor_t-0.1]) cylinder(d=9, h=8);   // bench screw bosses
      for (x=[6,159]) for (y=[-62,54]) translate([x,y,floor_t-0.1]) cube([8,8,64-floor_t+0.1]);   // lid bosses
      translate([pivot_x,0,floor_t-0.1]) cylinder(d=4, h=9);                         // pivot pin
      translate([pivot_x-6, 23, floor_t-0.1]) cube([12,8,8]);                        // arm lock block
      translate([pivot_x-6,-31, floor_t-0.1]) cube([12,8,10]);                       // turntable lock block
      for (y=[40,-55]) translate([150,y,-bench_t]) cube([15,15,bench_t+0.1]);        // rear feet
    }
    // slit and interface
    translate([-1,-5,axis_z-7]) cube([6, 10, 14]);                                   // slit window behind foil
    translate([4,-14,axis_z-14]) cube([2.01, 28, 28]);                               // slit foil pocket, 2 mm deep
    for (p=fl_pat) { xcyl(m3_clear, 8, -1, p[0], p[1]); xcyl(7, 5, 6, p[0], p[1]); } // flange screws from inside
    for (p=dowel_pat) xcyl(dowel_hole_slide, 4.5, -1, p[0], p[1]);
    // lens seat
    xcyl(23, 9, 57, 0, axis_z);
    xcyl(lens_d+0.4, lens_t+1.6, 65-(lens_t+1.6)+0.1, 0, axis_z);
    // lid screws, lock screws, cable slot
    for (x=[10,163]) for (y=[-58,58]) translate([x,y,64-10]) cylinder(d=m3_tap, h=11);
    translate([pivot_x-6+6, 22, floor_t+1.5]) rotate([-90,0,0]) cylinder(d=m3_tap, h=10);    // arm lock, M3 x 20
    translate([pivot_x, -22, floor_t+4.5]) rotate([90,0,0]) cylinder(d=m3_tap, h=10);        // turntable lock, M3 x 12
    translate([166,-6,floor_t+2]) cube([5, 12, 6]);
    // floor scales (engraved)
    for (a=[-60:5:60]) translate([pivot_x,0,floor_t-0.6]) rotate([0,0,180+a]) translate([23,-0.3,0]) cube([(a%10==0)?5:3, 0.6, 1]);
    for (a=[-60:5:60]) translate([pivot_x,0,floor_t-0.6]) rotate([0,0,a]) translate([66,-0.3,0]) cube([(a%10==0)?4:2, 0.6, 1]);
    foot_holes(tray_bolts, 0);
    translate([0,0,0]) rail_groove(-1, 50);
  }
}

module tray_b_lid() {
  translate([tray_x0,0,0]) difference() {
    union() {
      translate([0,-65,64]) cube([170, 130, 3]);
      translate([0,0,61]) difference() {
        translate([6.2,-61.8,0]) cube([160.6, 123.6, 3.01]);
        translate([7.7,-60.3,-1]) cube([157.6, 120.6, 6]);
        translate([57.8,-70,-1]) cube([7.4,140,6]);                                  // rib notch
        for (x=[5,158]) for (y=[-63,53]) translate([x,y,-1]) cube([10,10,6]);       // boss notches
      }
    }
    for (x=[10,163]) for (y=[-58,58]) translate([x,y,63]) cylinder(d=m3_clear, h=5);
  }
}

module turntable() {   // grating stage, rotates about the pivot pin. Lock with an M3 screw on the rim.
  z0 = floor_t+3;
  difference() {
    union() {
      translate([0,0,z0]) cylinder(d=44, h=3);
      translate([-2.5,-17,z0]) cube([5, 34, 46-z0]);
      translate([-26,-0.75,z0]) cube([6, 1.5, 3]);                                   // pointer for the floor scale
    }
    translate([0,0,z0-1]) cylinder(d=4.4, h=7);
    translate([-2.5-0.01, -(grat_w+0.3)/2, axis_z-(grat_h+0.3)/2]) cube([grat_t+0.4+0.01, grat_w+0.3, 47]);   // slide drops in from the top
    translate([-3,-11,axis_z-11]) cube([7, 22, 22]);                                 // clear window
  }
}

module arm() {         // detector arm, bar along +x, rotate about the pivot pin
  z0 = floor_t;
  difference() {
    union() {
      translate([0,0,z0]) cylinder(d=30, h=3);
      translate([0,-7,z0]) cube([arm_r-3, 14, 3]);
      translate([arm_r-3,-13,z0]) cube([6, 26, axis_z+14-z0]);
    }
    translate([0,0,z0-1]) cylinder(d=4.4, h=5);
    xcyl(8, 8, arm_r-4, 0, axis_z);                                                  // sensor window
    translate([arm_r, -(sb_w+0.4)/2, axis_z-(sb_h+0.4)/2]) cube([4, sb_w+0.4, sb_h+0.4]);   // board pocket from the back
  }
}

module lens_ring() {
  difference() {
    cylinder(d=lens_d+0.2, h=1.5);
    translate([0,0,-1]) cylinder(d=lens_d-3.5, h=4);
  }
}

// ============================================================ fit coupon
module fit_coupon() {
  for (i=[0:3]) translate([i*24,0,0]) difference() {
    cube([22,22,10]);
    translate([11-(cuv_w+0.1+0.1*i)/2, 11-(cuv_w+0.1+0.1*i)/2, 2]) cube([cuv_w+0.1+0.1*i, cuv_w+0.1+0.1*i, 10]);
    translate([3.2,3.2,-1]) cylinder(d=2.8+0.2*i, h=4);      // 2.8, 3.0, 3.2, 3.4 mm hole
    translate([18.8,18.8,-1]) cylinder(d=2.8+0.2*i, h=4);
  }
}

// ============================================================ assembly
module cuvette_ghost() { color("lightskyblue", 0.5) translate([hold_x0+hold_l/2-cuv_w/2, -cuv_w/2, seat_z+shim_t]) cube([cuv_w, cuv_w, cuv_h]); }

module assembly() {
  color("#2b2b2b") bench();
  color("#555555") lamp();
  color("white", 0.7) diffuser_ref();
  color("#555555") holder();
  color("#777777") shim_in_place();
  cuvette_ghost();
  color("#444444") plate();
  if (cfg == "A") {
    color("#666666") cassette_a();
    color("#888888") cassette_a_cap();
  } else {
    color("#666666") tray_b();
    translate([tray_x0+pivot_x,0,0]) { color("orange") rotate([0,0,grat_deg]) turntable();
                                       color("royalblue") rotate([0,0,arm_deg]) arm(); }
  }
  if (show_lids) {
    color("white", 0.25) lamp_lid();
    color("white", 0.25) holder_lid();
    if (cfg == "B") color("white", 0.25) tray_b_lid();
  }
}
module shim_in_place() { translate([hold_x0+hold_l/2-(cuv_w-1)/2, -(cuv_w-1)/2, seat_z]) shim(); }

// ============================================================ dispatch
if      (part == "assembly")       assembly();
else if (part == "bench")          bench();
else if (part == "lamp")           lamp();
else if (part == "lamp_lid")       translate([0,0,lamp_h+3]) rotate([180,0,0]) lamp_lid();
else if (part == "diffuser_ref")   diffuser_ref();
else if (part == "holder")         holder();
else if (part == "holder_lid")     { zt = seat_z+shim_t+cuv_h+2+lid_wall; translate([0,0,zt]) rotate([180,0,0]) holder_lid(); }
else if (part == "shim")           shim();
else if (part == "plate")          translate([plate_w/2,0,-plate_x0]) rotate([0,-90,0]) plate();
else if (part == "cassette_a")     cassette_a();
else if (part == "cassette_a_cap") cassette_a_cap();
else if (part == "tray_b")         tray_b();
else if (part == "tray_b_lid")     translate([0,0,67]) rotate([180,0,0]) tray_b_lid();
else if (part == "turntable")      turntable();
else if (part == "arm")            arm();
else if (part == "lens_ring")      lens_ring();
else if (part == "fit_coupon")     fit_coupon();
