// The way down through the city as numbers: a line of half-metre points with a heading, a height, a width, a floor and
// what stands on either side; and the ramps on it. No graphics here.
const { PI, sin, cos, abs, min, max, floor, hypot, sqrt } = Math; export const clamp = (x, a = 0, b = 1) => min(b, max(a, x)), mix = (a, b, t) => a + (b - a) * t, soft = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const DS = .5;
// metres, degrees to the left, fall per 100 m, half width, floor, left side, right side
// floors: w planks, c concrete, p red pavers, s steps, a asphalt, k cobbles
// sides: o orange plaster, r orange parapet with a white grille, t tall stone, h low stone and a hedge, H houses, b banners and people, B banners before houses, g rail over the hill, l balusters
const PLAN = [
  [9, 0, 0, 1.75, 'w', 'x', 'x'], [15, 0, 15, 1.7, 'w', 'r', 'o'], [20, 30, 13, 1.7, 'w', 'r', 'o'], [14, 6, 10, 1.65, 'c', 'o', 'r'], [16, -42, 9, 1.65, 'c', 'o', 'r'],
  [18, -16, 9, 1.7, 'p', 't', 'h'], [30, 36, 10, 1.7, 'p', 't', 'h'], [26, -32, 10, 1.7, 'p', 'h', 't'], [24, 10, 9, 1.9, 'c', 'h', 't'], [28, -14, 8, 2.1, 'c', 'g', 't'],
  [26, 6, 7, 2.5, 'c', 'H', 'g'], [46, 0, 7, 2.9, 'a', 'b', 'b'], [34, 58, 7, 2.9, 'a', 'B', 'b'], [18, 16, 7, 2.6, 'a', 'B', 'b'],
  [12, 24, 8, 1.9, 'p', 'H', 't'], [24, -48, 9, 1.8, 'p', 'H', 't'], [26, -26, 10, 1.75, 'p', 't', 't'], [30, 28, 10, 1.75, 'p', 'h', 't'],
  [20, 12, 8, 1.9, 'p', 't', 'H'], [16, 0, 4, 2.2, 'p', 'l', 'l'], [30, 0, 7, 2.6, 'c', 'H', 'H'],
  [14, 10, 12, 1.8, 'p', 'H', 'H'], [30, 46, 17, 1.75, 's', 'H', 'H'], [24, -54, 14, 1.75, 's', 'h', 'H'], [22, -30, 10, 1.8, 'c', 't', 'H'], [30, 30, 17, 1.7, 's', 'H', 'H'], [16, 30, 9, 2.0, 'k', 'H', 'H'],
  [24, -62, 7, 2.6, 'a', 'l', 'H'], [16, -8, 6, 3.4, 'a', 'l', 'B'], [90, 0, 4.5, 3.7, 'a', 'B', 'B'], [64, 0, 1.2, 4.4, 'a', 'H', 'H'],
];
// ramps: metre, length of the way up, height, and how far the ground then falls away at once
export const RAMPS = [{ at: 238, len: 8, up: .95, drop: 0, w: 1.5 }, { at: 473, len: 8, up: .85, drop: 2.6, w: 1.5 }, { at: 664, len: 7, up: .7, drop: 0, w: 1.7 }];
export function makePath() {
  const turn = [], fall = [], W = [], F = [], SL = [], SR = [], marks = []; let m0 = 0; for (const [m, t, s, w, f, l, r] of PLAN) { const n = Math.round(m / DS); marks.push([m0, m, f, l, r]); m0 += m; for (let i = 0; i < n; i++) { turn.push(t * PI / 180 / n); fall.push(s / 100 * DS); W.push(w); F.push(f); SL.push(l); SR.push(r); } } const N = turn.length;
  const blur = (a, r, k = 3) => { for (; k--;) { const c = [0]; for (let i = 0; i < N; i++) c.push(c[i] + a[i]); for (let i = 0; i < N; i++) { const p = max(0, i - r), q = min(N, i + r + 1); a[i] = (c[q] - c[p]) / (q - p); } } return a; }; blur(turn, 6); blur(fall, 12); blur(W, 5);
  const X = new Float32Array(N), Y = new Float32Array(N), Z = new Float32Array(N), H = new Float32Array(N), K = new Float32Array(N); let x = 0, z = 0, y = 78, h = 0; const drops = RAMPS.map(r => [Math.round((r.at + r.len) / DS), r.drop]);
  for (let i = 0; i < N; i++) { X[i] = x; Y[i] = y; Z[i] = z; H[i] = h; K[i] = turn[i] / DS; h += turn[i]; x += sin(h) * DS; z += cos(h) * DS; y -= fall[i]; for (const [k, d] of drops) if (i === k) y -= d; }
  const lerp = (a, f) => { f = clamp(f, 0, N - 1.001); const i = floor(f); return a[i] + (a[i + 1] - a[i]) * (f - i); }, L = N * DS;
  // the height a wheel finds: s in metres, d from the middle; over a ledge there is no halfway
  const lift = (s, d) => { for (const r of RAMPS) { const q = s - r.at; if (q > 0 && q < r.len && abs(d) < r.w) { const t = q / r.len; return r.up * t * t * (1.6 - .6 * t); } } return 0; };
  const base = s => { const f = clamp(s / DS, 0, N - 1.001), i = floor(f); return Y[i] - Y[i + 1] > .8 ? Y[i] : Y[i] + (Y[i + 1] - Y[i]) * (f - i); }, ground = (s, d) => base(s) + lift(s, d);
  const at = (s, d = 0, up = 0) => { const f = s / DS, a = lerp(H, f), o = f < 0 ? s : f > N - 1 ? s - (N - 1) * DS : 0; return { x: lerp(X, f) + cos(a) * d + sin(a) * o, y: base(s) + up, z: lerp(Z, f) - sin(a) * d + cos(a) * o, h: a }; };
  return { N, L, X, Y, Z, H, K, W, F, SL, SR, marks, lerp, at, base, ground, lift, half: s => lerp(W, s / DS), bend: s => lerp(K, s / DS), floor: s => F[clamp(floor(s / DS), 0, N - 1)], start: 4.2, goal: L - 76, gates: [.27, .52, .77].map(k => k * (L - 76)) };
}
