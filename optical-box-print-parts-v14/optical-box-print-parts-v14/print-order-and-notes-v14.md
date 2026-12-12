# optical box v14: single-thickness panel

Only three parts are new: 04-panel, 05-btn-plate and 08-oled-test. The box, caps, lid, shim and fit coupon are copied unchanged from v11, so you do not need to reprint them.

## Print order

1. **08-oled-test** (about 15 minutes, top face down). Check the board fits the pocket, the four holes line up, the glass sits in the window and the pins show through the slot.
2. **04-panel** (top face down), once the test plate fits.
3. **05-btn-plate**.

## v14 changes

- **Panel:** one flat 5 mm plate (z 44 to 49), with no raised plinth. The four OLED corner pads are now part of the full-thickness panel, so nothing hangs off a thin rim.
- **OLED:** the board sits in a 3 mm pocket from below. The area above it is open apart from the four pads. Fix it with 4 x M2 x 4 self-tapping screws from below, through the board holes into the pads.
- **Button:** the body now sits entirely inside the panel, 0.77 mm above its underside. The plunger still stands 1.6 mm proud. The frame walls and bosses under the panel are gone. Leg reliefs are cut into the underside.
- **Button plate:** screws flat to the panel underside with 2 x M2 x 6 self-tapping. A 0.77 mm raised tongue (11.8 x 9.9 mm) reaches up into the pocket between the leg rows and presses the body. The tongue faces up, towards the panel.
- **Panel screws into the box:** use 4 x M3 x 12, because the panel is 2 mm thicker.
- **Print:** 04-panel top face down. 05-btn-plate tongue up.

## Assumptions to check on the test plate

- **Glass position:** I assumed the glass sits 2.2 mm from the board edge opposite the header and is centred along the 28.45 mm edge. You did not give its offset. If the glass sits off-centre, measure from the board edges and I will move the window.
- **Glass side pads:** they stop just short of the glass, assuming it starts 2.2 mm from the board edge. If they cover the glass, tell me where the glass starts.
- **Holes:** 26.25 mm centres along the 28.45 mm edge, 25.67 mm across. If the screws do not line up, check which spacing runs along which edge.
- **Skin thickness:** 1.13 mm over the button is thin. Print the panel with at least 3 top layers and 100% infill around the button.
