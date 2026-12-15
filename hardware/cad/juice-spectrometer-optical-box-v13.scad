/*
  juice-spectrometer-optical-box-v15.scad
  Small optical box for the juice spectrometer. Version 15, 11 December 2026. v14 panel plus a shared under-plate.

  v15 OVER v14 (only the panel and the new under_plate; everything else is v14)
    - Panel: v14 unchanged except two M3 through-holes (3.4 mm, pan or cap heads on top) on the housing centre line,
      one beyond the button (LED end) and one beyond the OLED.
    - under_plate: one flat 3 mm plate under the OLED and the button, held by the two M3 screws with nuts underneath.
      Flat under the button (no tongue), wider exits for the button legs, a roomy notch for the OLED header, and four
      corner supports that rise into the OLED pocket and clamp the board against the panel's corner pads.

  v14 OVER v13 (panel, button plate and OLED test plate only)
    - Panel is one flat 5 mm plate (z 44 to 49): no raised plinth, so the corner pads are part of the full-thickness
      panel instead of hanging off a thin rim. The OLED pocket (3 mm from below) and the open area above it are unchanged.
    - The button now sits entirely inside the thicker panel, so the frame walls and bosses under the panel are gone.
      The backing plate screws flat to the panel underside (2 x M2 into pilots in the panel) and has a 0.77 mm raised
      tongue that reaches up into the pocket and presses the body. Leg reliefs are cut into the panel underside.
    - Panel screws into the box: use M3 x 12 (the panel is 2 mm thicker).

  v13 OVER v12 (panel and OLED test plate only)
    - The plinth over the OLED is open across the whole board outline. Only four corner pads remain, one at each screw
      hole. The strip between the pin slot and the window is gone; pins, glass and wiring are all exposed.
    - Screws now go in from BELOW: 4 x M2 x 4 self-tapping through the board holes into the pads. No nuts. A screw head on
      top would have overlapped the glass, because the holes sit only 0.8 mm from the board edge.

  v12 OVER v11 (only the panel and the OLED test plate change; box, caps, lid, shim, button plate are v11)
    - Measured OLED: board 28.45 x 27.3 x 1.1 mm, holes 2 mm at 26.25 x 25.67 mm centres, glass 26.8 x 19.2 mm,
      2.85 mm from the board underside to the top of the glass, header on a 28.45 mm edge, pins proud of the glass.
    - The board (27.3 mm) is wider than the housing interior (27 mm), so it now sits in a pocket in the panel underside,
      entirely above the wall tops. A 2 mm plinth on the panel top carries the glass window and an open slot over the pins.
    - Held by 4 x M2 x 5 screws from the top, with M2 nuts under the board in corner reliefs.
    - Button body 3.1 mm (re-measured) and seated deeper: the pocket now cuts 1.87 mm into the 3 mm panel (1.13 mm skin),
      so the plunger stands 1.6 mm proud instead of 1.2 mm. The frame and backing plate follow automatically.
    - Button moved to the LED end (x 17.5) and the OLED to the middle (x 45) so neither clashes with the panel screws.

  v11 OVER v10
    - Button body height 3 mm (measured). The frame under the panel now ends exactly at the body underside.
    - Frame walls only on the +-x sides, each with an M2 boss. The legs leave the body on the +-y sides (MEASURE: turn the
      button so its legs point along y) and pass through two slots in a new backing plate (part btn_plate).
    - The plate screws to the bosses with 2 x M2 x 6 and clamps the body up against the panel, so a press pushes against
      the plate, not the solder joints. Only the panel changes, plus the new plate.

  v10 OVER v9
    - Plunger stands 2.73 mm above the button body (measured). The 3 mm panel would have hidden it, so the button pocket
      now cuts up into the panel underside, leaving a 1.5 mm skin. The plunger stands about 1.2 mm proud of the panel.
      Only the panel changes.

  v9 OVER v8
    - tol 0.1 -> 0.2: cuvette slot 12.1 -> 12.2 mm (the printed v3 slot needed filing). The slot stays centred on the
      beam axis and centred on its v3 position. Partitions lose 0.05 mm each; the sensor end does not move. Lid and collar follow the slot size automatically.

  v8 OVER v7
    - Board cavity behind the AS7343 cut from 32 mm to 18 mm (board, pins and 4 mm for soldered wire bends; no connector).
      Box length 89.9 -> 75.9 mm. Everything in front of the board face (x <= 57.9) is unchanged.
    - Sensor wire hole moved to x 70.5 to the rear, z 17.5 to 24.5, behind the pin tips and clear of the cap screws.
    - Nano, rails, panel screws and USB opening follow the shorter length automatically.

  v7 OVER v3
    - The v3 optical box is unchanged: LED bore and shoulder, tunnels, cuvette well, apertures, sensor wall, window,
      pegs, pockets, board cavity, cap screw holes and both caps keep v3 positions and sizes.
    - Electronics housing joined to the +y side of the box, full length, same floor (z = 0). It holds the Nano 33 on
      two rails (USB socket at the sensor end, opening in the rear wall). A screwed top panel carries the OLED and the button.
    - Both end caps are v3 caps WITHOUT wire slots. The LED cap boss keeps a short internal slot for the legs.
    - LED legs: bend out of the boss slot into a 5 mm wide, 2.5 mm deep groove in the LED end face of the box, which runs
      under the LED cap to a short internal link into the housing. Nothing of the groove is open to the outside.
    - Sensor wires: a hole through the +y wall of the sensor cavity, behind the pin tips, straight into the housing.

  v3: fit-coupon results applied (cuvette and LED at the smallest clearance), Qwiic connector height 5 mm.
  Owner: Owen, Cambridge Mobile Systems Research Lab.

  LAYOUT (light travels along +X, z = 0 is the underside of the box):

    [LED mount + cable exit] -> tunnel A -> [cuvette well, 4 mm apertures] -> tunnel B -> [AS7343 mount]
      rear cap (x < 0)                                                                    rear cap (x > L)

  LIGHT-TIGHTNESS
    - The cuvette well is a pocket cut in a full-width, full-height block. There is no gap beside the cuvette
      through which light can travel. The only openings are the two 4 mm apertures on the optical axis.
    - The well opens at the top only. A collar around it and a lid skirt that overlaps it make a stepped joint.
    - The tunnels are closed on all sides (printed with a bridged roof, so print with supports or ironing off).
    - The LED and the AS7343 are inserted from the rear and sealed by the rear caps. In v7 no wire leaves through the caps.

  ASSUMPTIONS (confirm; each one is a parameter):
    - Cuvette 12 x 12 mm outer, 10 mm path, 45 mm tall (height assumed). Window height is NOT known: beam_h = 15 mm is a placeholder (MEASURE).
    - AS7343 board is 19 mm wide (y) x 20 mm tall (z), 1.6 mm thick, pins along the bottom edge pointing out of the back.
      Front-face features (two mounting holes, Qwiic box, LEDs, chips) were read from photos, so each is +-0.5 mm. MEASURE.
      The Qwiic box is on the +y side (the left as you look at the board from the cuvette side). Turn the board around and it will not fit.
    - LED flange thickness 1.5 mm, and the 14 mm overall length includes the flange.
    - No mounting holes are used on the AS7343 board. It is held by a tight pocket and two posts on the rear cap.
    - M3 screws: 2.8 mm holes for thread-forming into PETG, 3.4 mm clearance in the caps.
*/

part = "assembly";   // assembly, box, lid, shim, led_cap, sensor_cap, panel, under_plate, btn_plate, oled_test, fit_coupon
section = false;     // assembly view: cut away the y < 0 half to see inside
$fn = 48;

// cuts away the y < 0 half of whatever it is given


// ------------------------------------------------------------ fit
tol = 0.2;        // cuvette pocket clearance. Set from the fit coupon (smallest pocket, 12.1 mm, fitted).
led_tol = 0.1;       // LED bore clearance. Set from the fit coupon (smallest bore, 10.1 mm, fitted).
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
wire_len = 4;       // v8: room behind the pin tips for soldered wires and their bend (MEASURE)
sw_d = 6;           // window through the front wall, over the sensor
foam_t = 1.0;       // foam pad on the post tips
// features on the FRONT face of the board, read from your photos (scale uncertain, +-0.5 mm: MEASURE)
hole_d = 2.4;  hole_dy = 13.9;  hole_from_top = 3.1;    // two mounting holes near the top corners
peg_d  = 2.0;  peg_l = 2.4;                             // locating pegs on the front wall go through those holes
qw_y0 = 4.8;  qw_y1 = 9.2;  qw_ztop = 2.5;  qw_zbot = 9.3;   // Qwiic connector: y range (+y side), depth below the sensor axis
qw_h  = 5.0;        // connector stands this far proud of the board (measured by owner, about 5 mm)
comp_h = 1.8;       // clearance for the small chips and solder joints below the sensor
led_y = 5.9;  led_pk = 3.6;  led_pk_d = 1.5;    // the two onboard white LEDs, either side of the sensor

// ------------------------------------------------------------ box
axis_z = 30;
H = 44;  box_w = 36;
wall_p = 3;         // partition thickness either side of the well
x_sh   = 6;         // LED flange shoulder position
tunA = 8;  tunB = 6;
tun_w = 18;  tun_h = 18;
wall_s = qw_h + 2;  // wall in front of the AS7343 board: connector pocket depth (qw_h + 0.4) plus 1.6 mm of wall
collar_w = 2.5;  collar_h = 4;
lid_wall = 2.2;

// ------------------------------------------------------------ derived
seat_z = axis_z - beam_h_max;
shim_t = beam_h_max - beam_h;
pk_l = cuv_d + tol;  pk_w = cuv_w + tol;           // pocket: l along x, w along y
tA0   = x_sh + led_len - led_fl_t + 0.3;           // end of LED bore, start of tunnel A
well_x0 = tA0 + tunA;
tol_ref = 0.1;                                      // v9: the v3 to v8 layout was set with tol = 0.1
pk_x0 = well_x0 + wall_p - (tol - tol_ref)/2;       // slot widens evenly about its v3 centre
well_x1 = well_x0 + wall_p + cuv_d + tol_ref + wall_p;   // fixed at the v3 value, so the sensor does not move
sens_x0 = well_x1 + tunB;
bd_z0 = axis_z + s_from_top - bd_h - bd_tol;       // bottom of board pocket
cav_len = bd_t + bd_tol + pin_len + wire_len;      // 18 mm (v3/v7: 32 mm)
L = sens_x0 + wall_s + cav_len;                    // box length
led_cap_holes = [[14,22],[-14,22],[14,38],[-14,38]];   // (y, z)
sen_cap_holes = [[14,15],[-14,15],[14,35],[-14,35]];
bd_x_front = sens_x0 + wall_s;
hole_z = axis_z + s_from_top - hole_from_top;
x_board_rear  = bd_x_front + bd_t;
post_len      = L - x_board_rear - foam_t;

module xcyl(d, h, x0, y, z) { translate([x0,y,z]) rotate([0,90,0]) cylinder(d=d, h=h); }

// ============================================================ v7: electronics housing parameters
hs_w    = 30;                 // added width on the +y side (interior 27 mm, outer wall 3 mm)
hs_wall = 3;  hs_floor = 3;
hy0 = box_w/2;  hy1 = box_w/2 + hs_w;           // housing spans y 18 to 48
hiy1 = hy1 - hs_wall;                           // interior y 18 to 45 (the box side wall is the shared wall)
pan_t = 5;  pan_y0 = box_w/2 - 3;               // v14: top panel z 44 to 49, one thickness, overlaps the box top by 3 mm
// LED leg groove (LED end face of the box, under the LED cap)
grv_w = 5;  grv_d = 2.5;
// sensor wire hole (cavity +y wall to the housing), behind the pin tips, clear of the cap screw holes
sh_x0 = sens_x0 + wall_s + bd_t + pin_len - 1;  sh_x1 = L - 0.5;  sh_z0 = 17.5;  sh_z1 = 24.5;
// Nano 33 BLE Sense Rev2
nano_len = 45;  nano_w = 18;  nano_t = 1.6;
nano_zb  = hs_floor + 10;     // board underside: 10 mm for the soldered pin ends and wires (MEASURE)
nano_x1  = L - hs_wall - 0.5;  nano_x0 = nano_x1 - nano_len;
hy_c     = (hy0 + hiy1)/2;    // housing centre line, y 31.5
usb_w = 12;  usb_h = 6;
// panel screws: two into the box top, two into posts on the outer wall
pan_holes_box  = [[12, box_w/2-1.5], [L-12, box_w/2-1.5]];
pan_holes_post = [[6, hiy1], [L-6, hiy1]];
// OLED (mounted under the panel, glass up through the window). Module 28.8 along x, 26.3 along y.
// v12: measured module. x runs along the 28.45 mm edge (the header edge), y across it.
oled_lx = 28.45;  oled_ly = 27.3;  oled_t = 1.1;           // board
oled_hdx = 26.25;  oled_hdy = 25.67;  oled_hole_d = 2.0;   // hole centres (measured), hole diameter
oled_glass_x = 26.8;  oled_glass_y = 19.2;  oled_glass_h = 2.85 - 1.1;   // glass above the board face: 1.75 mm
oled_glass_edge = 2.2;     // ASSUMED: gap from the glass to the board edge opposite the header, clear of the 2 mm holes (MEASURE)
oled_pin_edge = 1.3;       // ASSUMED: header pin row centre from the header edge (MEASURE)
oled_pin_slot_x = 14;  oled_pin_slot_y = 4.5;              // open slot: pins visible, room for the wiring
oled_clr = 0.2;            // pocket clearance per side
oled_pilot = 1.7;          // M2 self-tapping pilot in the pads
m2_head_h = 1.6;           // M2 pan or cheese head height under the board
oled_pocket_d = oled_t + m2_head_h + 0.3;                  // 3.0: board face ends at the base panel top
plinth_t = 0;              // v14: no plinth, the panel is one thickness
plinth_rim = 1.2;
oled_xc = 45;              // middle of the panel
oled_pad_x = 4.0;          // corner pad length along x (holes 1.1 mm from the x edges)
oled_pad_y_hdr = 3.0;      // corner pad depth on the header side
oled_hdr_side = -1;        // header edge on the box side (-y), so its wires drop 2.65 mm clear of the box wall
oled_yc = hy_c + 0.6;      // shifted 0.6 mm towards the outer wall: header wires drop 1.75 mm clear of the box wall
oled_y0 = oled_yc - oled_ly/2;  oled_y1 = oled_yc + oled_ly/2;
oled_x0 = oled_xc - oled_lx/2;
// glass and pin positions in panel coordinates (header at y0 when oled_hdr_side = -1)
glass_y1 = oled_y1 - oled_glass_edge;  glass_y0 = glass_y1 - oled_glass_y;
pin_y    = oled_y0 + oled_pin_edge;
oled_pad_y_glass = oled_glass_edge + oled_clr - 0.1;   // pad stops just short of the glass (2.3 mm)
// button (12 x 12 tactile, held in a frame under the panel, plunger through the panel)
btn_xc = 17.5;  btn_body = 12;  btn_pocket = 12.4;  btn_hole = 8;   // MEASURE plunger diameter
btn_body_h = 3.1;   // measured (v12): square body height without the plunger
btn_plunger_h = 2.73;          // measured: plunger height above the square body
btn_proud = 1.6;               // how far the plunger stands above the panel top
btn_skin = btn_plunger_h - btn_proud;   // panel thickness left over the button body (1.53 mm)
btn_frame_d = 0;                                 // v14: no frame below the panel; the plate sits flat on the panel underside
btn_body_z0 = H + pan_t - btn_skin - btn_body_h;  // body underside, 0.77 mm above the panel underside
btn_tongue_h = btn_body_z0 - H;                   // plate tongue height that reaches the body (0.77 mm)
btn_boss_dx = btn_pocket/2 + 1.5 + 2.5;          // M2 boss centres either side of the body in x (10.7 mm)
btn_plate_t = 3;  btn_plate_w = btn_pocket + 5;  btn_plate_l = 2*btn_boss_dx + 5;
btn_leg_dy = 6.25;  btn_leg_slot_w = 2.0;  btn_leg_slot_l = 10;   // MEASURE: leg rows at y +-6.25 (12.5 mm apart)
m2_pilot = 1.7;  m2_clear = 2.4;
// v15 under-plate
up_t = 3;                                 // plate thickness, top face against the panel underside (z 41 to 44)
up_x0 = hs_wall + 0.5;  up_x1 = 67.5;     // x extent inside the housing
up_y0 = hy0 + 0.2;  up_y1 = hiy1 - 0.2;   // y 18.2 to 44.8, inside the 27 mm housing
up_holes = [[6.5, hy_c], [63.5, hy_c]];   // M3 through-holes on the centre line (panel and plate)
up_post_notch = 3.6;                      // clearance round the panel posts at (6, 45) and (69.9, 45)
up_leg_slot_w = 4.0;  up_leg_slot_l = 14; // wider exits for the button legs (old plate: 2 x 10)
up_hdr_notch_x = 20;  up_hdr_notch_y = 6.5;   // roomy notch from the plate edge under the OLED header
up_sup_x = 4.0;  up_sup_y = 3.0;          // corner supports under the OLED board
btn_tongue_y = 2*(btn_leg_dy - btn_leg_slot_w/2) - 0.6;   // fits between the leg rows (9.9 mm)

// ============================================================ main box
module box_core() {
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
    // v7: slot only in the boss (legs leave the LED back and turn +y into the face groove); the plate is closed
    translate([-0.01, -2, axis_z-grv_w/2]) cube([x_sh+0.02, led_fl_d/2+3, grv_w]);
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
    for (p=sen_cap_holes) xcyl(m3_clear, 5, L-1, p[0], p[1]);
  }
}


// ============================================================ v7: housing, full box, panel
module housing_shell() {
  difference() {
    translate([0, hy0-0.01, 0]) cube([L, hs_w+0.01, H]);
    translate([hs_wall, hy0-0.02, hs_floor]) cube([L-2*hs_wall, hiy1-hy0+0.02, H]);
  }
  // panel posts on the outer wall
  for (p=pan_holes_post) translate([p[0], p[1], 0]) cylinder(d=6, h=H);
  // Nano rails under the end strips (no pins there); a 0.2 mm deep-plus-board pocket locates the board
  difference() {
    for (xr=[[nano_x0-1.5, 5], [nano_x1-3.5, 4]]) translate([xr[0], hy_c-nano_w/2-2, 0]) cube([xr[1], nano_w+4, nano_zb+nano_t]);
    translate([nano_x0-0.2, hy_c-nano_w/2-0.2, nano_zb]) cube([nano_len+0.4+5, nano_w+0.4, 5]);
  }
}

module box() {
  difference() {
    union() { box_core(); housing_shell(); }
    // LED leg groove in the LED end face (under the cap), then an internal link into the housing
    translate([-0.01, 0, axis_z-grv_w/2]) cube([grv_d+0.01, box_w/2-1, grv_w]);
    translate([grv_d-0.1, box_w/2-6, axis_z-grv_w/2]) cube([hs_wall+3-grv_d+0.1, 6+0.6+0.01, grv_w]);
    // sensor wire hole: cavity +y wall into the housing
    translate([sh_x0, bd_w/2+bd_tol-0.1, sh_z0]) cube([sh_x1-sh_x0, box_w/2-(bd_w/2+bd_tol)+0.3, sh_z1-sh_z0]);
    // USB opening, rear wall of the housing
    translate([L-hs_wall-1, hy_c-usb_w/2, nano_zb+0.5]) cube([hs_wall+2, usb_w, usb_h]);
    // panel screw holes (thread-forming)
    for (p=concat(pan_holes_box, pan_holes_post)) translate([p[0], p[1], H-10]) cylinder(d=m3_tap, h=11);
  }
}

module panel() {
  zc = H + oled_pocket_d;                  // board face (top of the pocket) = 47.0
  difference() {
    union() {
      translate([0, pan_y0, H]) cube([L, hy1-pan_y0, pan_t]);
      // plinth over the OLED, clipped to the panel outline (none in v14)
      if (plinth_t > 0) intersection() {
        translate([oled_x0-oled_clr-plinth_rim, oled_y0-oled_clr-plinth_rim, H+pan_t-0.01]) cube([oled_lx+2*(oled_clr+plinth_rim), oled_ly+2*(oled_clr+plinth_rim), plinth_t+0.01]);
        translate([0, pan_y0, H]) cube([L, hy1-pan_y0, 10]);
      }
    }
    // OLED pocket from below (board plus screw heads underneath)
    translate([oled_x0-oled_clr, oled_y0-oled_clr, H-1]) cube([oled_lx+2*oled_clr, oled_ly+2*oled_clr, oled_pocket_d+1]);
    // open through the plinth over the whole board, except four corner pads
    difference() {
      translate([oled_x0-oled_clr, oled_y0-oled_clr, zc-1]) cube([oled_lx+2*oled_clr, oled_ly+2*oled_clr, 10]);
      for (cx=[0,1]) for (cy=[0,1]) {
        pw = oled_pad_x;  ph = (cy==1) ? oled_pad_y_glass : oled_pad_y_hdr;   // cy = 1 is the glass side (y1)
        translate([cx==0 ? oled_x0-oled_clr-0.01 : oled_x0+oled_lx+oled_clr-pw+0.01,
                   cy==0 ? oled_y0-oled_clr-0.01 : oled_y1+oled_clr-ph+0.01, zc-2]) cube([pw, ph, 20]);
      }
    }
    // M2 pilot holes through the pads (screws from below)
    for (sx=[-1,1]) for (sy=[-1,1])
      translate([oled_xc+sx*oled_hdx/2, oled_yc+sy*oled_hdy/2, zc-1]) cylinder(d=oled_pilot, h=10);
    // button
    translate([btn_xc-btn_pocket/2, hy_c-btn_pocket/2, H-1]) cube([btn_pocket, btn_pocket, 1+pan_t-btn_skin]);
    // leg reliefs in the panel underside, matching the plate slots, up to just above the body underside
    for (sy=[-1,1]) translate([btn_xc-btn_leg_slot_l/2, hy_c+sy*btn_leg_dy-btn_leg_slot_w/2, H-1]) cube([btn_leg_slot_l, btn_leg_slot_w, 1+btn_tongue_h+0.3]);
    translate([btn_xc, hy_c, H-1]) cylinder(d=btn_hole, h=pan_t+2);
    for (sx=[-1,1]) translate([btn_xc+sx*btn_boss_dx, hy_c, H-btn_frame_d-0.1]) cylinder(d=m2_pilot, h=btn_frame_d+pan_t-0.8);
    // panel screws
    for (p=concat(pan_holes_box, pan_holes_post)) translate([p[0], p[1], H-1]) cylinder(d=m3_clear, h=pan_t+2);
    // v15: M3 through-holes for the under-plate
    for (p=up_holes) translate([p[0], p[1], H-1]) cylinder(d=m3_clear, h=pan_t+2);
  }
}

module btn_plate() {
  difference() {
    union() {
      translate([btn_xc-btn_plate_l/2, hy_c-btn_plate_w/2, H-btn_plate_t]) cube([btn_plate_l, btn_plate_w, btn_plate_t]);
      // tongue up into the pocket, presses the body between the leg rows
      translate([btn_xc-(btn_pocket-0.6)/2, hy_c-btn_tongue_y/2, H-0.01]) cube([btn_pocket-0.6, btn_tongue_y, btn_tongue_h+0.01]);
    }
    for (sy=[-1,1]) translate([btn_xc-btn_leg_slot_l/2, hy_c+sy*btn_leg_dy-btn_leg_slot_w/2, H-btn_frame_d-btn_plate_t-1]) cube([btn_leg_slot_l, btn_leg_slot_w, btn_plate_t+2]);
    for (sx=[-1,1]) translate([btn_xc+sx*btn_boss_dx, hy_c, H-btn_frame_d-btn_plate_t-1]) cylinder(d=m2_clear, h=btn_plate_t+2);
  }
}

// v15: shared under-plate for the OLED and the button
module under_plate() {
  sup_h = oled_pocket_d - oled_t;          // 1.9: plate top to the OLED board underside
  difference() {
    union() {
      translate([up_x0, up_y0, H-up_t]) cube([up_x1-up_x0, up_y1-up_y0, up_t]);
      // corner supports, up into the pocket to the board underside (outer ones reach the board edge)
      for (cx=[0,1]) for (cy=[0,1])
        translate([cx==0 ? oled_x0 : oled_x0+oled_lx-up_sup_x,
                   cy==0 ? oled_y0 : oled_y1-up_sup_y, H-0.01]) cube([up_sup_x, up_sup_y, sup_h+0.01]);
    }
    // clearance round the panel posts on the outer wall
    for (p=pan_holes_post) translate([p[0], p[1], H-up_t-1]) cylinder(d=6+2*0.3+2*up_post_notch-6, h=up_t+3);
    // M3 holes
    for (p=up_holes) translate([p[0], p[1], H-up_t-1]) cylinder(d=m3_clear, h=up_t+2);
    // button leg exits (wider than the old plate)
    for (sy=[-1,1]) translate([btn_xc-up_leg_slot_l/2, hy_c+sy*btn_leg_dy-up_leg_slot_w/2, H-up_t-1]) cube([up_leg_slot_l, up_leg_slot_w, up_t+2]);
    // OLED header exit: open notch from the plate edge on the header side
    translate([oled_xc-up_hdr_notch_x/2, up_y0-1, H-up_t-1]) cube([up_hdr_notch_x, up_hdr_notch_y+1, up_t+2]);
  }
}

module oled_test() {
  // the OLED area of the panel only: pocket, nut reliefs, window, pin slot, screw holes. Print top face down.
  intersection() {
    panel();
    translate([oled_x0-oled_clr-plinth_rim, max(pan_y0, oled_y0-oled_clr-plinth_rim), H-1]) cube([oled_lx+2*(oled_clr+plinth_rim), oled_ly+2*(oled_clr+plinth_rim), 10]);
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
  color("navy",0.9) translate([nano_x0, hy_c-nano_w/2, nano_zb]) cube([nano_len, nano_w, nano_t]);           // Nano
  color("orange",0.9) translate([oled_x0, oled_y0, H+oled_pocket_d-oled_t]) cube([oled_lx, oled_ly, oled_t]);   // OLED board
  color("black",0.9) translate([oled_xc-oled_glass_x/2, glass_y0, H+oled_pocket_d]) cube([oled_glass_x, oled_glass_y, oled_glass_h]);  // glass
  color("red",0.9) translate([btn_xc-btn_body/2, hy_c-btn_body/2, btn_body_z0]) cube([btn_body, btn_body, btn_body_h]); // button body
  color("#aaaaaa",0.9) btn_plate();
}
module assembly() {
  difference() {
    union() {
      color("#555555") box();
      color("#777777") translate([0,0,0]) lid();
      color("#888888") led_cap();
      color("#888888") sensor_cap();
      color("#999999", 0.6) panel();
      ghosts();
    }
    if (section) translate([-20,-60,-5]) cube([L+60,60+hy_c,H+80]);
  }
}

// ============================================================ dispatch (print orientations applied)
if      (part == "assembly")   assembly();
else if (part == "box")        box();
else if (part == "lid")        { zt = seat_z+shim_t+cuv_h+2+lid_wall; translate([0,0,zt]) rotate([180,0,0]) lid(); }
else if (part == "shim")       shim();
else if (part == "led_cap")    translate([H,0,3]) rotate([0,-90,0]) led_cap();
else if (part == "sensor_cap") translate([0,0,L+3]) rotate([0,90,0]) sensor_cap();
else if (part == "panel")      translate([0,0,H+pan_t+plinth_t]) rotate([180,0,0]) panel();       // top face on the bed
else if (part == "under_plate") translate([0,0,-(H-up_t)]) under_plate();
else if (part == "btn_plate")  translate([0,0,-(H-btn_frame_d-btn_plate_t)]) btn_plate();
else if (part == "oled_test")  translate([0,0,H+pan_t+plinth_t]) rotate([180,0,0]) oled_test();
else if (part == "fit_coupon") fit_coupon();
