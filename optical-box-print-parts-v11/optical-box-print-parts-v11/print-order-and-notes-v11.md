# optical box v11: print order, assembly, assumptions and risks

v10 with a screwed button backing plate. v3 to v10 files are untouched.

v11 change: the button body is 3 mm tall (measured). It is now clamped up against the panel by 05-btn-plate, a 3 mm plate held by 2 x M2 x 6 self-tapping screws into two bosses beside the body. The frame walls are only on the two sides without legs, so turn the button so its legs point across the box (towards the box and the outer wall). The legs pass through two 2 x 10 mm slots in the plate, 12.5 mm apart (MEASURE your leg spacing). Solder the wires after the plate is on. Pressing the button now pushes against the plate, not the solder joints. Reprint the panel and print the plate. The box, caps and lid are unchanged from v10.

v10 change: 

v11 change: the plunger stands 2.73 mm above the button body. The button pocket now cuts 1.47 mm up into the 3 mm panel, leaving a 1.53 mm skin, so the plunger stands about 1.2 mm above the panel top. Only 04-panel changes. If you have printed the v9 box, reprint only the panel.

v9 change: 

v11 change: tol 0.1 to 0.2, so the cuvette slot is 12.2 x 12.2 mm instead of 12.1 x 12.1 mm. The slot widens evenly about its v3 centre (x 35.85, y 0), so the LED, apertures and sensor positions are identical to v8. The partitions either side of the slot are 0.05 mm thinner each. The lid follows the slot size automatically. Reprint the lid as well as the box.

The v11 history below keeps the v8 text.

v11 change: the cavity behind the AS7343 is 18 mm (board 1.6, clearance 0.4, pins 12, wire bend 4) instead of 32 mm. Box length 89.9 to 75.9 mm, footprint 75.9 x 66 mm. Everything in front of the board face is unchanged. Sensor wire hole now x 70.5 to 75.4, z 17.5 to 24.5.

## What is identical to v3

All optical and mounting numbers in front of the sensor board face match v3: axis 30, LED shoulder x 6, tunnels, cuvette pocket x 29.8, sensor window x 50.9, board face x 57.9, cap screw holes, cap posts. I checked this by comparing the computed values from both files. Compared with the v3 body, v11 removes material in only four places: the LED leg groove and its link, the sensor wire hole, and two panel screw holes. All four are at y 5 or more, outside the optical path.

## What is new

- Housing on the +y side, full length, 30 mm wide. Overall size is 75.9 x 66 x 44 mm, plus the cuvette collar. The top panel adds 3 mm.
- Top panel (z 44 to 47) with OLED window and button hole, held by 4 x M3. It overlaps the box top by 3 mm on the inner edge.
- Both caps are v3 caps with no wire slots. The LED cap boss has a 5 mm slot for the legs.
- LED legs run in a 5 mm wide, 2.5 mm deep groove in the LED end face, under the cap, into the housing.
- Sensor wires go through a 4.9 x 7 mm hole in the cavity side wall (x 70.5 to 75.4, z 17.5 to 24.5) into the housing. Solder the wires with short, flat bends: there is 4 mm behind the pin tips.
- Nano sits on two rails 10 mm above the floor, with the USB opening in the housing's rear wall.

## Print order

1. 07-oled-test: check the OLED window, bosses and screw holes against your module.
2. 01-box, upright as v3. The housing is open on top, so it needs no extra supports.
3. 02-led-cap, 03-sensor-cap, 05-lid, 06-shim as v3.
4. 04-panel, printed top face down.

Screws: 8 x M3 x 10 for the caps (as v3), 4 x M3 x 8 for the panel, 4 x M2 x 4 self-tapping for the OLED.

## Assembly

1. LED: push it in from the LED end as in v3. Bend the legs 90 degrees towards the housing so they sit in the groove. Sleeve or tape one leg so the two cannot touch. Fit the LED cap.
2. AS7343: seat it on the pegs as in v3. Solder the wires to the pin tips and route them through the side hole. Fit the sensor cap.
3. Nano: lay it in the rail pockets with USB to the rear. Solder the wires.
4. OLED and button: fit them to the panel (OLED glass up into the window, button into the frame). Wire them, then screw the panel down.

## Assumptions (MEASURE, all parameters)

- OLED holes 2.5 mm from each edge. Glass window 25 x 18.6 mm, centred, with glass 1.6 mm above the PCB. The module's 28.8 mm side runs along the box.
- Button plunger fits an 8 mm hole (diameter still to measure; height 2.73 mm measured). The body is clamped by the backing plate (v11).
- The Nano needs 10 mm under the board for pin ends and wires.
- Beam height 15 mm, unchanged from v3 and still a placeholder.

## Risks

- The groove links the space behind the LED flange to the housing. Light from the OLED or the USB opening could reach the back of the LED but not the beam (the flange and LED body block it). Check with a dark reading.
- The sensor hole opens the cavity behind the board to the housing. This only affects the back of the board, but turn the OLED off during readings.
- Housing interior is 27 mm wide for a 26.3 mm module, so the clearance is 0.35 mm per side.
- D7 driving the LED directly plus the OLED on 3V3 exceed the Nano's 25 mA limit. Use a transistor for the LED.
- Nothing has been printed.
