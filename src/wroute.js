// The three descents as numbers: a closed centre line that falls from a hill to the water, the land around it, stairs, two
// broken ramps and where the towns stand. Only the part from 0 to `fin` is ridden; the rest climbs back unseen. No drawing.
const { PI, sin, cos, abs, min, max, hypot, floor, sqrt, atan2 } = Math;
export const clamp = (x, a, b) => (x < a ? a : x > b ? b : x), mix = (a, b, t) => a + (b - a) * t, step = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, wrap = a => atan2(sin(a), cos(a));
const hash = (x, y) => { const s = sin(x * 127.1 + y * 311.7) * 43758.5453; return s - floor(s); };
export const noise = (x, y) => { const i = floor(x), j = floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return mix(mix(hash(i, j), hash(i + 1, j), a), mix(hash(i, j + 1), hash(i + 1, j + 1), a), b); };
export const fbm = (x, y, n = 4) => { let s = 0, a = .5; for (let k = 0; k < n; k++) { s += a * noise(x, y); x = x * 2.03 + 17; y = y * 2.03 + 9; a *= .5; } return s; };

// stairs: [where, how many metres]; gaps: [where, how high the lip, metres of air, height of the landing]
const BENDS = (r, a, b, c, d) => t => r + a * sin(2 * t + b) + 30 * sin(5 * t + c) + 17 * sin(9 * t + d) + 9.5 * sin(15 * t + b) + 3.2 * sin(24 * t + c);
const DEF = {
  // from a village above the lake through two old towns down to the harbour; the water is on the left, inside
  sera: { name: 'SCALA TRAMONTO', half: 2.75, wall: [7.2, 7.2], sea: 0, end: 5, fall: .064, R: BENDS(415, 34, .4, 2, 1), fin: .66, stairs: [[.052, 30], [.118, 36], [.178, 24], [.385, 40], [.452, 30], [.548, 34]], gaps: [[.268, 2.4, 6.4, 1.5], [.612, 2.7, 7.4, 1.6]], flat: [[.083, 18], [.482, 20]], at: { town: [.012, .225], cypress: [.235, .335], town2: [.345, .585], vines: [.592, .70], tunnel: [.80, .84] } },
  // a mountain village, a stair under red gates, blossom, a second village by the river
  japan: { name: 'TOGE LANTERN', half: 2.75, wall: [7.2, 7.2], sea: 0, end: 7, fall: .066, R: BENDS(405, 38, 1.6, .7, 2.6), fin: .66, stairs: [[.058, 34], [.128, 26], [.205, 44], [.236, 30], [.425, 34], [.505, 40]], gaps: [[.300, 2.4, 6.4, 1.5], [.575, 2.8, 7.6, 1.6]], flat: [[.095, 16], [.460, 20]], at: { town: [.012, .165], gates: [.192, .262], blossom: [.27, .375], town2: [.385, .555], blossom2: [.562, .70], tunnel: [.80, .84] } },
  // a red path over a green hill in the monsoon, steps cut in the earth, a bridge above the river
  jungle: { name: 'MEGH PAHAR', half: 2.5, wall: [3.7, 3.7], sea: -7.5, end: 5, fall: .078, R: BENDS(385, 30, 2.4, 1.2, .3), fin: .66, stairs: [[.080, 22], [.205, 26], [.330, 24], [.500, 28]], gaps: [[.148, 2.3, 6.2, 1.4], [.430, 2.7, 7.2, 1.5]], flat: [[.265, 16]], at: { bridge: [.560, .588], fall: .574 } },
};
export function makeRoute(key) {
  const D = DEF[key], ds = 2, P = []; for (let i = 0; i < 4000; i++) { const t = -i / 4000 * PI * 2, r = D.R(t); P.push([r * cos(t), r * sin(t)]); }
  let L = 0; const cum = [0]; for (let i = 1; i <= P.length; i++) { const a = P[i - 1], b = P[i % P.length]; L += hypot(b[0] - a[0], b[1] - a[1]); cum.push(L); }
  const N = floor(L / ds), st = L / N, X = new Float32Array(N), Z = new Float32Array(N), TX = new Float32Array(N), TZ = new Float32Array(N), K = new Float32Array(N), Y = new Float32Array(N); let j = 0;
  for (let i = 0; i < N; i++) { const s = i * st; while (cum[j + 1] < s) j++; const f = (s - cum[j]) / (cum[j + 1] - cum[j]), a = P[j], b = P[(j + 1) % P.length]; X[i] = mix(a[0], b[0], f); Z[i] = mix(a[1], b[1], f); }
  const w = i => ((i % N) + N) % N; for (let i = 0; i < N; i++) { const a = w(i - 1), b = w(i + 1), l = hypot(X[b] - X[a], Z[b] - Z[a]); TX[i] = (X[b] - X[a]) / l; TZ[i] = (Z[b] - Z[a]) / l; }
  // curvature: positive bends to the right (heading falls)
  for (let i = 0; i < N; i++) { const a = w(i - 3), b = w(i + 3); K[i] = -wrap(atan2(TX[b], TZ[b]) - atan2(TX[a], TZ[a])) / (6 * st); }
  const at = {}; for (const [k, v] of Object.entries(D.at)) at[k] = Array.isArray(v) ? v.map(x => floor(x * N)) : floor(v * N);
  // the fall: steeper on the stairs, almost flat on the squares; the land follows B, the riding surface follows Y = B + UP
  const fin = floor(D.fin * N), cells = ([u, m]) => [floor(u * N), floor(u * N) + Math.round(m / st)], stairs = D.stairs.map(cells), flat = D.flat.map(cells), B = new Float32Array(N), UP = new Float32Array(N), S0 = new Float32Array(N), on = (l, i) => l.some(([a, b]) => i >= a && i < b);
  for (let i = 0; i < N; i++) S0[i] = i < 6 ? .02 : i >= fin ? .012 : on(stairs, i) ? .245 : on(flat, i) ? .012 : at.bridge && i > at.bridge[0] - 3 && i < at.bridge[1] + 3 ? .012 : D.fall * (.62 + .76 * noise(i * .031, 3));
  { let y = 0; const end = fin + 22, top = N - 14; for (let i = 0; i < end; i++) { B[i] = y; y -= (S0[w(i - 1)] + S0[i] * 2 + S0[w(i + 1)]) / 4 * st; } for (let i = 0; i < end; i++) B[i] += D.end - y; for (let i = end; i < N; i++) B[i] = mix(D.end, B[0], step(end, top, i)); }
  const gaps = D.gaps.map(([u, up, len, land]) => { const a = floor(u * N), n = 8, m = Math.max(2, Math.round(len / st)), g = [a, a + m]; for (let i = 0; i <= n; i++) UP[a - n + i] = up * (i / n) ** 1.5; for (let i = 1; i < m; i++) UP[a + i] = 0; for (let i = 0; i <= 11; i++) UP[a + m + i] = land * (1 - step(1, 11, i)); return Object.assign(g, { from: a - n, to: a + m + 11, up, land }); });
  for (let i = 0; i < N; i++) Y[i] = B[i] + UP[i]; const gapAt = i => gaps.find(g => i >= g[0] && i < g[1]);
  const lerp = (A, k) => { const i = floor(k), f = k - i; return mix(A[w(i)], A[w(i + 1)], f); };
  // a coarse map from place to nearest point of the line
  const C = 40, R0 = 1500, G = Math.ceil(R0 * 2 / C), cell = new Map(), key_ = (a, b) => a * 1000 + b; for (let i = 0; i < N; i += 4) { const k = key_(floor((X[i] + R0) / C), floor((Z[i] + R0) / C)); if (!cell.has(k)) cell.set(k, []); cell.get(k).push(i); } void G;
  const T = { key, name: D.name, D, N, ds: st, L: N * st, X, Z, TX, TZ, K, Y, w, lerp, at, gap: null, gaps, stairs, flat, fin, B, UP, hill: true, half: D.half, sea: D.sea,
    pose(k, d = 0) { const i = floor(k), f = k - i, a = w(i), b = w(i + 1), tx = mix(TX[a], TX[b], f), tz = mix(TZ[a], TZ[b], f), l = hypot(tx, tz) || 1; return { x: mix(X[a], X[b], f) - tz / l * d, z: mix(Z[a], Z[b], f) + tx / l * d, y: mix(Y[a], Y[b], f), h: atan2(tx, tz), tx: tx / l, tz: tz / l }; },
    locate(x, z, i) { for (let k = 0; k < 40; k++) { const a = w(i), s = (x - X[a]) * TX[a] + (z - Z[a]) * TZ[a]; const m = Math.round(s / st); if (!m) { return { i: s < 0 ? w(a - 1) : a, f: s < 0 ? 1 + s / st : s / st, d: -(x - X[a]) * TZ[a] + (z - Z[a]) * TX[a] }; } i = w(a + clamp(m, -30, 30)); } const a = w(i); return { i: a, f: 0, d: -(x - X[a]) * TZ[a] + (z - Z[a]) * TX[a] }; },
    near(x, z) { let best = 1e9, bi = 0; const cx = floor((x + R0) / C), cz = floor((z + R0) / C); for (let r = 0; r < 40; r++) { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) { if (max(abs(a), abs(b)) !== r) continue; const l = cell.get(key_(cx + a, cz + b)); if (l) for (const i of l) { const q = (x - X[i]) ** 2 + (z - Z[i]) ** 2; if (q < best) { best = q; bi = i; } } } if (best < 1e9 && sqrt(best) < (r - .5) * C) break; } const o = this.locate(x, z, bi); return o; },
    inside: (i, r) => r && ((r[0] <= r[1] && i >= r[0] && i <= r[1]) || false),
    slopeAt(i, f = 0) { return gapAt(i) ? 0 : (Y[w(i + 1)] - Y[w(i)]) / st; void f; },
    ground(k) { const i = floor(k), g = gapAt(i); return g ? lerp(B, k) - .5 : lerp(Y, k); }, gapAt, stair: i => stairs.find(([a, b]) => i >= a && i < b),
    // the towns were drawn for a wide road: this brings everything that stands beside it up to a narrow lane
    sq: key === 'jungle' ? d => d : d => { const a = abs(d), q = a <= 7.2 ? a * .4167 : a < 11 ? 3 + (a - 7.2) * .6 : a - 5.72; return d < 0 ? -q : q; },
  };
  T.foot = true; // people walk here: no barriers along the street
  T.vol = { x: 0, z: 0, r: 0 };
  T.shore = () => 0;
  T.height = (x, z, o = T.near(x, z)) => {
    const a = abs(o.d), y = lerp(B, o.i + o.f), n = fbm(x * .02, z * .02), nn = fbm(x * .11 + 5, z * .11, 3), g = tun(o.i), r = hypot(x, z);
    if (key === 'jungle') { const e = max(0, a - 4.6), up = o.d < 0; let h = y - .55 + (nn - .4) * min(1.8, e * .3) + (up ? e * (.16 + .52 * n) : -e * (.06 + .34 * n)); h = up ? min(h, y + 34) : max(h, -9 + n * 3); const c = (at.bridge[0] + at.bridge[1]) / 2, m = abs(o.i + o.f - c) * st, k = step(34, 15, m); return a < 200 ? mix(h, -9.5 + n * 2 + max(0, m - 16) * .5, k * step(200, 60, a)) : h; }
    const up = (key === 'japan') === (o.d < 0), fl = flatAt(o.i), e = max(0, a - 6 - 9 * fl); let h = y - .55 + (nn - .45) * min(3.2, e * .2);
    if (up) { h += e * (.14 + .44 * n) * step(0, 26, e); if (key === 'japan') h = mix(h, 205 - r * .22 + n * 60, step(34, 300, a)); else { h = min(h, y + 70 + n * 60); h += step(60, 330, a) * max(0, fbm(x * .006 + 3, z * .006, 4) - .30) * 420; } }
    else h = mix(h, key === 'sera' ? -9 + n * 4 : -6 + n * 10 + step(200, 420, a) * n * 60, step(8 + 9 * fl, key === 'sera' ? 205 : 235, a));
    return g > 0 ? mix(h, y + 14 + n * 12 + (up ? a * .25 : -max(0, a - 9) * .5), g) : h;
  };
  // how much of a stretch one is in: 0 outside, 1 inside, soft at the ends
  T.in = (k, i, soft = 12) => { const r = at[k]; return r ? step(r[0] - soft, r[0] + soft, i) * step(r[1] + soft, r[1] - soft, i) : 0; };
  const flatAt = i => max(T.in('town', i), T.in('town2', i));
  const tun = i => { const r = at.tunnel; return r ? step(r[0] - 1, r[0] + 3, i) * step(r[1] + 1, r[1] - 3, i) : 0; }; T.tun = tun; T.lavaAt = () => 0;
  // how far from the middle one can ride
  T.wall = i => { const b = at.bridge; return b ? mix(D.wall[0], 3.5, step(b[0] - 9, b[0] - 1, i) * step(b[1] + 9, b[1] + 1, i)) : T.UP[w(i)] > .05 ? 2.75 : 3.0; };
  return T;
}
