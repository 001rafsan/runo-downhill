# RUNO Downhill (ডাউনহিল)

A bicycle ride seen with the rider's own eyes: down steep lanes, steps and ramps, against the clock. It opens straight from
the menu. There is also a small board game on the RUNO table for online rooms.

**The three hills**

- **Old Town Descent**: 730 m from a wooden start ramp through walled lanes, house rows, steps and a street full of people to
  the finish arch above the sea. You ride alone against the clock: wide lens, both gloved hands on the bar, three ramps.
- **Lantern Hill** (with three other riders): wooden houses, a stair under red gates, cherry trees, a village full of lanterns by night.
- **Monsoon Trail** (with three other riders): red mud, rain, steps cut in the earth and an iron bridge over the river.

**How it plays**

- The hill gives the speed. Left and right steer, up pedals, down brakes, Space hops, H rings the bell, P or Esc pauses. A gamepad works too.
  On a phone the stick steers, the pedals turn by themselves and there are buttons for the brakes and the hop.
- One brake (easy): both wheels, never locked. Two brakes: down is the rear one, Shift the front one. Hold the rear too long and it
  slides; pull the front too hard and you go over the bars.
- In the old town R starts again at once and C holds the camera steady; the five best times stay on your device.
- On the two hills the broken ramps need about 36 km/h. Baskets, boxes and pots break and slow you; carts, barrels, rocks and logs throw you off.
- Gold, silver and bronze go by time. Your best time and its three splits are kept on your device for each hill.

The old town is in `src/x*.js`: the route as numbers (`xpath.js`), the city (`xcity.js`, `xpaint.js`), the bicycle and hands
(`xbike.js`), the riding and camera (`xride.js`); its picture machine is `vgfx.js`. The surfaces, leaves and sky in `src/photo` are
from Poly Haven (CC0). For the two hills the rules and riders are in `src/bgame.js`, the bicycle, stairs, ramps and things on the way in `src/bset.js`, the sounds in
`src/bsound.js`, the routes in `src/wroute.js`; the worlds are made in code (`src/w*.js`).

**The board game (online rooms)**: 2, 3 or 4 riders on a three-lane track with a monster behind. Each turn: stay or step one lane, then
move 1, 2 or 3 rows. Logs, vines and streams need a die roll, rocks block, fruit saves you from one stumble. First home wins.

Play: https://001rafsan.github.io/runo-downhill/

```
npm install
npm run dev
npm test
npm run deploy
```

The title font is Knewave (SIL Open Font License, `public/fonts/title-LICENSE.txt`).
