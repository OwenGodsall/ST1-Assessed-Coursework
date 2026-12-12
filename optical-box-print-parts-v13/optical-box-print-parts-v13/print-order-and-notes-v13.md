# optical box v13: panel reprint for the real OLED and button

Only three parts are new: 04-panel, 05-btn-plate and 08-oled-test. The box, caps, lid, shim and fit coupon are copied unchanged from v11, so you do not need to reprint them.

## Print order

1. **08-oled-test** (about 15 minutes, top face down). Check the board fits the pocket, the four holes line up, the glass sits in the window and the pins show through the slot.
2. **04-panel** (top face down), once the test plate fits.
3. **05-btn-plate**.

## OLED mounting (v13)

- The board (28.45 x 27.3 mm) sits in a 3 mm pocket in the panel underside, entirely above the wall tops.
- The top is open over the whole board outline. Only four corner pads remain, one at each screw hole. The glass, pins and wiring are all exposed; there is no strip across the header.
- Screws: 4 x M2 x 4 self-tapping, from BELOW, through the board holes into 1.7 mm pilots in the pads. No nuts. Screw heads from the top would have overlapped the glass.
- The pads on the glass side are 2.3 mm deep and leave about 0.4 mm of plastic beside each screw. Drive those two screws gently.
- Layout: the OLED is in the middle (x 45), the button at the LED end (x 17.5).

## Button

- Body height is 3.1 mm (re-measured). The pocket now cuts 1.87 mm into the panel underside, leaving a 1.13 mm skin. The plunger stands 1.6 mm proud, up from 1.2 mm.
- The frame and backing plate follow automatically. Fit the button with its legs pointing across the box, then fit the plate and solder.

## Assumptions to check on the test plate

- **Glass position:** I assumed the glass sits 2.2 mm from the board edge opposite the header and is centred along the 28.45 mm edge. You did not give its offset. If the glass sits off-centre, measure from the board edges and I will move the window.
- **Glass side pads:** they stop just short of the glass, assuming it starts 2.2 mm from the board edge. If they cover the glass, tell me where the glass starts.
- **Holes:** 26.25 mm centres along the 28.45 mm edge, 25.67 mm across. If the screws do not line up, check which spacing runs along which edge.
- **Skin thickness:** 1.13 mm over the button is thin. Print the panel with at least 3 top layers and 100% infill around the button.
