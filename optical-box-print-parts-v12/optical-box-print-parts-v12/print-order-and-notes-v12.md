# optical box v12: panel reprint for the real OLED and button

Only three parts are new: 04-panel, 05-btn-plate and 08-oled-test. The box, caps, lid, shim and fit coupon are copied unchanged from v11, so you do not need to reprint them.

## Print order

1. **08-oled-test** (about 15 minutes, top face down). Check the board fits the pocket, the four holes line up, the glass sits in the window and the pins show through the slot.
2. **04-panel** (top face down), once the test plate fits.
3. **05-btn-plate**.

## OLED mounting

- The board (28.45 x 27.3 mm) is wider than the housing interior (27 mm). It now sits in a 3 mm pocket in the underside of the panel, entirely above the wall tops.
- A 2 mm raised plinth on top holds the glass window (26.8 x 19.2 mm plus 0.2 mm per side). The glass top sits 0.25 mm below the plinth top.
- The header edge faces the box side. The pins are visible through a 14 x 4.5 mm slot, which also gives room for the wiring. The wires on the back drop into the housing about 1.75 mm clear of the box wall.
- Screws: 4 x M2 x 5 from the top, with M2 nuts under the board. Each corner has a 4.6 mm relief for the nut. Use the 2 mm end of your 2 x 3 mm holes.
- Layout change: the OLED is now in the middle (x 45) and the button at the LED end (x 17.5), so neither clashes with the panel screws.

## Button

- Body height is 3.1 mm (re-measured). The pocket now cuts 1.87 mm into the panel underside, leaving a 1.13 mm skin. The plunger stands 1.6 mm proud, up from 1.2 mm.
- The frame and backing plate follow automatically. Fit the button with its legs pointing across the box, then fit the plate and solder.

## Assumptions to check on the test plate

- **Glass position:** I assumed the glass sits 2.2 mm from the board edge opposite the header and is centred along the 28.45 mm edge. You did not give its offset. If the glass sits off-centre, measure from the board edges and I will move the window.
- **Pin row:** assumed 1.3 mm from the header edge, with 4 pins centred.
- **Holes:** 26.25 mm centres along the 28.45 mm edge, 25.67 mm across. If the screws do not line up, check which spacing runs along which edge.
- **Skin thickness:** 1.13 mm over the button is thin. Print the panel with at least 3 top layers and 100% infill around the button.
