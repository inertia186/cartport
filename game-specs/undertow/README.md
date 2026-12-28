# Undertow

West Pier Salvage Co. gives you a tugboat and 90 seconds to bring home
nine loads. The bay changes after each group of three. By the last haul
the lighthouse is sweeping the water and there's a second buoy in the way.

## First tow

Press **Z** to cast off. Steer right toward the fridge. When the yellow
ring appears, tap **Z** again and steer left. Keep going until the fridge
itself crosses the yellow line at the west dock.

- **Arrows** apply thrust. Coast into a turn to let the load swing wide.
- **Z** hooks the nearest marked load within 16 pixels if the line is clear.
  Tap again to cut loose. The load keeps its momentum.
- **X** brakes the tug and reels in the cable while held. Use it to take a
  tight turn or to bring the cargo the last few pixels into the berth.

A red cable is caught on a buoy, rock, or island. Backtrack to clear the
line or cut loose and approach from the other side.

## Scoring

A fridge pays $50, a crate $100, and a wreck $150. Heavier loads pull
harder on the tug. Deliver all nine for $900 plus $5 per whole second left.
If time expires, keep the value of what you landed. Press Z for another
shift. The best score lasts until you close or reload the cart.

## Local play

Run `make run CART=undertow` at the repository root or select Undertow in
Cartport. The [source cartridge](../../pico8/undertow/undertow.p8) contains
the graphics and label. Refresh both exports with
`make export-html export-png CART=undertow`.

See [native checks](HILLS.md) for the route and recovery tests.
