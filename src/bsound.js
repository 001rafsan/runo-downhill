// The sound of the descent, all made on the spot: wind that rises with speed, tyres on stone, the ticking hub, brakes,
// steps that rattle the bicycle, boxes, birds, people at the finish, and a drum that follows the pace.
import { kit, silent } from './skit.js';
const R = Math.random;
export function rideSound(sfx) {
  const K = kit(sfx, .9); if (!K) return silent(); const { hiss, tone, loop, hall, now } = K, wind = loop('bandpass', 420, .5, .8), roll = loop('bandpass', 240, .6, .5), grit = loop('highpass', 2600, .4, 1), brake = loop('bandpass', 1900, 9, 1), skid = loop('bandpass', 760, 1.6, .8), rain = loop('highpass', 2700, .5, 1.2); let click = 0, bird = 1, at = 0, beat = 0, cheer = 0;
  return {
    // s: { v, air, rough (0..1), wet, pedal, brake (0..1), skid, rain, on, music }
    tick(dt, s) { const t = now(), v = s.on ? s.v : 0, g = s.air ? 0 : 1; wind.g.setTargetAtTime(.012 + min(.34, (v / 20) ** 2 * .34), t, .12); wind.f.setTargetAtTime(300 + v * 46 + (s.air ? 160 : 0), t, .12); roll.g.setTargetAtTime(g * min(.30, v * .020) * (.55 + s.rough), t, .04); roll.f.setTargetAtTime(150 + v * 16, t, .08); grit.g.setTargetAtTime(g * min(.05, v * .0034) * (.5 + s.wet), t, .05); brake.g.setTargetAtTime(g * s.brake * min(.05, v * .006), t, .04); brake.f.setTargetAtTime(1500 + v * 40, t, .06); skid.g.setTargetAtTime(g * s.skid * .30, t, .03); rain.g.setTargetAtTime(.07 * s.rain, t, .4);
      if (s.on && !s.pedal && v > 1.5) { click -= dt * v * 2.1; if (click < 0) { click += 1; hiss(.035, .012, 4600, 3); } }
      if (!s.rain && (bird -= dt) < 0) { bird = 2.5 + R() * 5; const f = 2300 + R() * 1700; for (let i = 0; i < 2 + R() * 4; i++) tone(f, f * (.7 + R() * .7), .011, .09, 'sine', i * .12, hall); }
      if ((cheer -= dt) > 0) hiss(.05 * Math.min(1, cheer), .16, 900 + R() * 900, 1.2, 'bandpass', 0, 0, hall);
      if (!s.music) return; at -= dt; if (at < 0) { const lv = v < 7 ? 0 : v < 11 ? 1 : v < 15 ? 2 : 3, p = ['x...x...', 'x..x..x.', 'x.xx..x.', 'x.xxx.xx'][lv], k = beat++ % 8; at += Math.max(.115, .205 - v * .0052); if (at < 0) at = 0; if (p[k] === 'x') tone(k % 8 ? 104 : 78, k % 8 ? 62 : 44, k ? .14 : .26, .2, 'sine'); if (k % 4 === 2 && lv) hiss(.03, .035, 5400, 1.5); if (lv > 1 && beat % 16 === 1) { const n = [147, 175, 131, 165][(beat >> 4) % 4]; for (const m of [1, 1.5, 2]) tone(n * m, n * m, .020, 1.5, 'sawtooth', 0, hall); } } },
    step(v) { hiss(.10 + v * .012, .05, 520 + R() * 300, .9); tone(120 + R() * 40, 62, .10 + v * .010, .05, 'sine'); if (R() < .3) tone(2100 + R() * 900, 1900, .010, .05, 'square'); },
    hop() { hiss(.12, .14, 700, .7, 'bandpass', 0, 1500); }, land(p) { hiss(.16 + .30 * p, .14, 420, .7); tone(130, 46, .22 + .45 * p, .14, 'sine'); tone(1700, 1500, .014, .07, 'square'); }, thud() { hiss(.5, .16, 620, .7); tone(150, 60, .4, .14, 'sine'); }, scrape() { hiss(.16, .10, 2200, 1.2); }, crash() { hiss(.8, .32, 520, .6); tone(130, 34, .8, .4, 'sine'); for (let i = 0; i < 5; i++) tone(900 + R() * 2600, 700 + R() * 900, .045, .22, 'square', .04 + i * .09, hall); }, bell() { for (const d of [0, .11]) { tone(2349, 2349, .085, .7, 'sine', d, hall); tone(3520, 3520, .035, .5, 'sine', d); } }, birds() { for (let i = 0; i < 12; i++) hiss(.05, .05, 1100 + R() * 700, 1, 'bandpass', i * .055 + R() * .03); },
    count(go) { tone(go ? 880 : 440, go ? 880 : 440, .16, go ? .6 : .2, 'triangle', 0, hall); }, split(ok) { (ok ? [659, 988] : [523, 440]).forEach((f, i) => tone(f, f, .11, .35, 'triangle', i * .09, hall)); }, win() { [392, 523, 659, 784, 1047].forEach((f, i) => tone(f, f, .12, .8, 'triangle', i * .1, hall)); cheer = 3.5; }, cheer(s) { cheer = Math.max(cheer, s); }, pass() { hiss(.16, .4, 900, .7, 'bandpass', 0, 380); }, mute(v) { K.mute(v); }, stop() { K.stop(); },
  };
}
const { min } = Math;
