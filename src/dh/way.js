// The course as numbers: where the road runs, how high it lies, what it is made of. No picture is needed for any of this.
const { sin, cos, min, max, floor, abs } = Math, clamp = (v, a = 0, b = 1) => min(b, max(a, v));
export const lift = t => t * t * (1.5 - .5 * t); // the bend of the small ramp
export function openWay(w) {
  const n = w.x.length - 1, ds = w.ds, lerp = (a, s) => { const f = clamp(s / ds, 0, n - 1e-4), i = f | 0; return a[i] + (a[min(i + 1, a.length - 1)] - a[i]) * (f - i); };
  // the direction may pass a full turn; it is laid out without jumps
  const half = s => lerp(w.w, s), head = s => lerp(w.h, s), bend = s => lerp(w.k, s), floorAt = s => w.f[clamp(floor(s / ds), 0, w.f.length - 1)];
  const road = s => lerp(w.y, s);
  // height of what carries the wheel; nothing at all over the street under the jump
  const ground = (s, d = 0) => { if (s > w.lip && s < w.touch) return -1e3; let z = road(s) + .03; for (const [a, l, h, q] of w.kick) if (s > a && s < a + l && abs(d) < q + .06) z += h * lift((s - a) / l); return z; };
  const at = (s, d = 0, up = 0) => { const h = head(s), o = s < 0 ? s : s > w.len ? s - w.len : 0; return { x: lerp(w.x, s) + cos(h) * d + sin(h) * o, y: road(s) + up, z: lerp(w.z, s) - sin(h) * d + cos(h) * o, h }; };
  // places to come back to after a fall: never in the air, never without a run-up
  const safe = s => { let q = max(w.start, s - 6); if (q > w.ramp - 34 && q < w.touch + 1) q = s >= w.touch - 1 ? w.foot + 2 : w.ramp - 36; for (const [a, l] of w.kick) if (q > a - 14 && q < a + l + 2) q = s > a + l ? a + l + 4 : a - 22; return q; };
  return { ...w, lerp, half, head, bend, floorAt, road, ground, at, safe, gates: [w.mark.fair1[0], w.mark.deep1[0], w.mark.pads1[0]] };
}
