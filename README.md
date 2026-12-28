# RUNO · গলি ডাউনহিল (Goli Downhill)

Urban downhill through the rider's own eyes. A start house at the top of a seaside town, plywood ramps between plaster
walls, brick alleys, a leap over a whole street full of people, steps, and the finish by the sea. In the browser, on phones
(landscape) and computers.

Play: https://001rafsan.github.io/runo-downhill/

**How it plays**

- One run, about 45 seconds. Three splits on the way, medals for 55, 48 and 43 seconds.
- Your best run rides along: the gap in time is always on the screen, and its place on the hill as well.
- One brake for beginners, or two real ones: the front brake is stronger, but it can throw you over the bar.
- Bunny hop, manual line choice, falls with a run-up to the next ramp. Too slow for the gap means a fall.
- Bengali and English, a leaderboard whose times the server checks.
- Keyboard, touch (slide the left thumb to steer), or a gamepad. The picture adjusts itself to slower machines.

**How it is made**

- `src/dh/`: `way.js` (the course as numbers), `ride.js` (riding, flight and falls; no graphics, tested in Node), `world.js`
  (the town, sky and sea), `people.js` (the crowd), `bike.js` (bicycle, arms and hands), `eyes.js` (the very wide lens under
  the helmet's peak), `shade.js` (the rider's shadow), `post.js` (motion blur, exposure, film), `fx.js`, `audio.js` (every
  sound is made in the browser), `ui.js`, `input.js`, `main.js`.
- `art/shore/`: the Blender and Python scripts that lay the course, build the town and the bicycle and work out the light.
- `server/`: rooms for the older game and the checked leaderboard, one Cloudflare Worker with a Durable Object.

**The older game** (three hills and the board game with online rooms) is still here: open `classic.html` or choose it in the menu.

```
npm install
npm run dev
npm test
npm run deploy
```

People: Microsoft Rocketbox Avatars (MIT). Surfaces, plants, sky: Poly Haven (CC0). Fonts: SIL OFL. Full texts: `public/licences.txt`.
