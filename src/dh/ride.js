// The riding itself: gravity, grip, brakes, lean, flight and falls. Pure numbers, so that it can be tested without a screen.
const { sin, cos, abs, min, max, exp, sign, atan2, ceil } = Math, clamp = (v, a = 0, b = 1) => min(b, max(a, v));
export const GRIP = { h: 9.5, w: 10.2, c: 10.8, p: 9.6, s: 8.6, a: 11.2 }, ROUGH = { h: .05, w: .22, c: .12, p: .36, s: 1, a: .08 };
export const G = 9.8, FLY = 12.4, WALL = 5.4, HARD = 12.8; // the hill pulls; in the air a little harder; how fast into a wall, how hard onto the ground before you fall
// how much the way itself turns the bar (and how much more with help on); what a wall costs: by the blow, by the second
export const AID = [.18, .17, .2, .8, .7], RUB = [1.2, 9];
export class Ride {
  constructor(way, { two = false, help = 1 } = {}) { this.W = way; this.two = two; this.help = help; this.ev = []; this.live = false; this.short = 0; this.reset(way.start); }
  reset(s, v = 0) { Object.assign(this, { s, d: 0, v, a: 0, w: 0, y: this.W.ground(s, 0), vy: 0, air: 0, sx: 0, lean: 0, nose: 0, lock: 0, dive: .2, dv: 0, front: 0, rear: 0, slip: 0, spin: this.spin || 0, scr: 0, rock: 0, down: 0, low: 0, tick: this.tick || 0 }); }
  slope() { const { W, s, d } = this, e = .35; if (this.air || (s + e > W.lip && s - e < W.touch)) return (W.road(s) - W.road(s - .7)) / .7; return (W.ground(s + e, d) - W.ground(s - e, d)) / (2 * e); }
  say(k, o) { this.ev.push({ k, ...o }); }
  // back on the bicycle after a fall: with a run-up; whoever fell short of the gap twice goes on from the other side
  again() { const { W, short } = this; const s = short > 1 && this.s > W.ramp - 1 && this.s < W.foot ? W.foot + 2 : W.safe(this.s); if (s > W.lip) this.short = 0; this.reset(s, 6); this.live = true; this.ev.length = 0; }
  fall(why) { if (this.down) return; if (why === 'gap') this.short++; this.down = 1; this.live = false; this.say('crash', { why, v: this.v }); }
  // q: x -1..1 (left is plus), up pedal, b brake (rear), f front brake, hop
  step(dt, q) { const n = ceil(dt * 120 - 1e-6); for (let i = 0; i < n; i++) { this.move(dt / n, q); q.hop = false; } }
  move(dt, q) {
    const r = this, W = r.W, f = W.floorAt(r.s), v = r.v, g0 = W.ground(r.s, r.d), grip = GRIP[f] * (r.air ? .2 : 1); this.tick += dt; let a = 0; const sl = r.air ? 0 : clamp(r.slope(), -.5, .5);
    // brakes: one for both wheels, or two that can slide and throw
    let fr, re; if (r.two) { re = q.b; fr = q.f; } else fr = re = max(q.b, q.f); r.front += (fr - r.front) * min(1, dt * 12); r.rear += (re - r.rear) * min(1, dt * 12); const mu = grip / 10;
    if (!r.air) {
      a = -G * sl - .0021 * v * v - (f === 's' ? .26 : .10); if (q.up && v < 11) a += 3.1 * (1 - v / 11.5);
      if (r.two) { r.lock = clamp(r.lock + (re > .7 && v > 4 ? dt * 1.5 : -dt * 3)); a -= min(1, v) * (r.rear * (r.lock > .75 ? 2.5 : 3.6) + r.front * 5.6) * mu; r.nose = max(0, r.nose + (fr > .8 && v > 6 ? dt * (.60 + v * .032 - sl * 1.4) : -dt * 2.6)); if (r.nose > 1) return r.fall('nose'); }
      else { a -= min(1, v) * r.front * 8.0 * mu; r.nose = r.front * .16; r.lock = 0; }
    } else { a = -.0015 * v * v; r.nose *= exp(-dt * 3); }
    r.v = max(0, v + a * dt);
    // the fork: a spring with a weight on it
    const load = r.air ? .02 : .24 + r.front * .32 + (f === 's' ? .14 : 0) + abs(r.w * v) * .012; r.dv += ((load - r.dive) * 210 - r.dv * 17) * dt; r.dive = clamp(r.dive + r.dv * dt, 0, 1);
    // turning: the bicycle leans first, then it turns; the way itself helps the hands a little
    r.sx += clamp(q.x - r.sx, -dt * 6.2, dt * 6.2); const lim = grip * (r.lock > .75 ? .55 : 1) / max(3.4, v), k = W.bend(r.s + v * .12); let want = r.sx * min(2.0, lim) * (r.air ? .35 : 1);
    if (!r.air) want += k * v * (r.sx * k < 0 ? AID[2] : AID[0] + AID[1] * r.help) + (abs(r.sx) < .1 ? -r.a * (AID[3] + AID[4] * r.help) : 0); want = clamp(want, -lim, lim); r.w += (want - r.w) * min(1, dt * (r.air ? 2 : 8.5)); r.lean += (clamp(atan2(r.w * v, G) * 1.05, -.86, .86) - r.lean) * min(1, dt * 7);
    r.slip = abs(want) >= lim * .98 && v > 6 && !r.air ? min(1, r.slip + dt * 4) : r.slip * exp(-dt * 6);
    const b = W.bend(r.s), vs = v * cos(r.a) / max(.4, 1 - b * r.d); r.a += (r.w - b * vs) * dt; r.a = clamp(r.a, -1.2, 1.2); if (r.lock > .75) r.d += sin(r.tick * 7) * dt * .25; r.s += vs * dt; r.d += v * sin(r.a) * dt;
    // walls, bales and barriers
    const e = W.half(r.s) - .46; if (abs(r.d) > e) { const sd = sign(r.d), into = v * sin(r.a) * sd; r.d = sd * e; if (into > WALL) return r.fall('wall'); if (into > 0) { r.v = max(min(r.v, 1.4), r.v - into * RUB[0] - dt * RUB[1]); r.a = -sd * min(.10, into * .03); r.w *= .3; if (into > .8) r.say('thud', { v: into, side: sd }); else if ((r.scr -= dt) < 0) { r.scr = .12; r.say('scrape', { side: sd }); } } }
    // up and down
    const g1 = W.ground(r.s, r.d);
    if (r.air) {
      const y0 = r.y; r.vy -= FLY * dt; r.y += r.vy * dt; r.air += dt; r.low = min(r.low, r.y);
      if (g1 < -900 ? r.y < W.road(W.touch) - 1.1 : r.y <= g1) {
        if (g1 < -900 || (r.s > W.touch - .1 && r.s < W.touch + 1.2 && g1 - y0 > .5)) { r.v = min(r.v, 3); return r.fall('gap'); } // fell short of the other side
        const hit = r.slope0() * r.v - r.vy; r.y = g1; const t = r.air; r.air = 0; if (hit > HARD) return r.fall('hard'); r.dv += hit * 1.55; r.say('land', { v: hit, t }); r.vy = 0;
      }
    } else {
      const rise = g1 < -900 ? -99 : (g1 - g0) / max(dt, 1e-4), fall = r.vy - G * dt;
      if (q.hop && v > 1 && g1 > -900) { r.vy = max(rise, -1) + 2.7; r.y = g1 + .01; r.air = dt; r.say('hop'); }
      else if (r.y + fall * dt > g1 + .03 && v > 3.5) { r.air = dt; r.vy = fall; r.y += fall * dt; r.say('lift'); }
      else if (g1 < -900) { r.air = dt; r.vy = min(0, fall); }
      else { r.y = g1; r.vy = clamp(rise, -9, 6); }
    }
    // standing still on the way up to the lip: a foot goes down, that jump is lost
    r.idle = r.s > W.ramp && r.s < W.lip && r.v < 1.6 ? (r.idle || 0) + dt : 0; if (r.idle > 2.5) return r.fall('gap');
    r.spin += r.v * dt / .362; if (f === 's' && !r.air && (r.rock -= r.v * dt) < 0) { r.rock += 1.42; r.dv += .7 + r.v * .10; r.say('step', { v: r.v }); }
  }
  slope0() { const { W, s, d } = this; return s < W.touch + .4 ? (W.road(s + .7) - W.road(s)) / .7 : (W.ground(s + .35, d) - W.ground(s - .35, d)) / .7; }
}
// A rider that needs no hands: looks ahead, keeps the best speed for the bend, and goes for the ramps.
export function pilot(way, o = {}) {
  const skill = o.skill ?? .86, look = [], N = way.x.length; for (let i = 0; i < N; i++) { const s = i * way.ds, g = GRIP[way.floorAt(s)] * skill, k = max(.004, abs(way.bend(s))); look.push(min(o.top ?? 30, Math.sqrt(g / k))); }
  if (o.jump) for (let i = 0; i < N; i++) { const s = i * way.ds; if (s > way.ramp - 6 && s < way.lip) look[i] = min(look[i], o.jump); }
  for (let i = N - 2; i >= 0; i--) look[i] = min(look[i], Math.sqrt(look[i + 1] ** 2 + 2 * way.ds * 5.2 * skill));
  return r => { const s = r.s, v = r.v, c = way.bend(s + v * .55), e = way.half(s) - .7; let line = clamp(c * 26, -.62, .62) * e; for (const [a, l] of way.kick) if (s > a - 26 && s < a + l) line = 0; if (s > way.ramp - 26 && s < way.foot) line = 0; const x = clamp((line - r.d) * .55 - r.a * 3.4 + (way.bend(s + v * .16) * v - r.w) * .35, -1, 1), t = look[clamp(Math.round((s + v * .10) / way.ds), 0, N - 1)]; return { x, up: 1, b: v > t + .4 ? clamp((v - t) * .7, .2, 1) : 0, f: 0, hop: false }; };
}
