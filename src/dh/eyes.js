// The camera under the peak of the helmet: a very wide lens, close over the bar, leaning and shaking with the ride.
import * as THREE from 'three';
import { U } from './glsl.js';
import { ROUGH } from './ride.js';
const { PI, sin, cos, abs, min, max, tan, atan, atan2, exp, sqrt, random } = Math, clamp = (v, a = 0, b = 1) => min(b, max(a, v)), wr = a => atan2(sin(a), cos(a));
export const EYE = { y: 1.57, z: .13, down: .50, fov: 1.57, c: .60 };
export function createEyes(way) {
  const cam = new THREE.Camera(); cam.matrixAutoUpdate = true; const root = new THREE.Matrix4(), E = new THREE.Euler(0, 0, 0, 'YXZ'), Q = new THREE.Quaternion(), T = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1), p = new THREE.Vector3(), fwd = new THREE.Vector3();
  const s = { cut: true, h: 0, pit: 0, bp: 0, roll: 0, y: 0, fov: EYE.fov, shake: 0, jx: 0, jy: 0, jr: 0, half: 1.2, bob: 0, tumble: 0, side: 1, look: 0, lookP: 0, dip: 0 };
  return { cam, root, s, fwd, get half() { return s.half; },
    lens(aspect, fov = s.fov) { let ky = 1 / tan(EYE.c * fov / 2), kx = ky / aspect; const most = 1 / tan(EYE.c * 1.27); if (kx < most) { kx = most; ky = kx * aspect; } U.uLens.value.set(kx, ky, EYE.c, 1.5); s.half = min(PI, atan(sqrt(1 / kx ** 2 + 1 / ky ** 2)) / EYE.c); return s.half; },
    // r: the ride. o: { calm, still (standing in the start house), t }
    tick(r, dt, o) {
      const at = way.at(r.s, r.d), h = at.h + r.a, k = s.cut ? 1 : min(1, dt * 12), calm = o.calm ? .35 : 1, slope = r.air ? clamp(atan2(r.vy, max(5, r.v)) * .75, -.55, .35) : atan2(r.slope(), 1);
      s.bp = s.cut ? slope : s.bp + (slope - s.bp) * min(1, dt * (r.air ? 5 : 13)); s.y = s.cut ? r.y : s.y + (r.y - s.y) * min(1, dt * 30); s.roll = s.cut ? r.lean : s.roll + (r.lean - s.roll) * min(1, dt * 14);
      const f = way.floorAt(r.s), rough = r.air ? 0 : min(1, r.v / 12) * ROUGH[f] * calm; s.jx += ((random() - .5) * rough * .010 - s.jx) * min(1, dt * 60); s.jy += ((random() - .5) * rough * .020 - s.jy) * min(1, dt * 60); s.jr += ((random() - .5) * rough * .012 - s.jr) * min(1, dt * 40);
      // the bicycle: where the road is, turned, tipped and leaned
      const nose = max(0, r.nose - .16) * .5, drop = clamp(r.dive) * .06; E.set(s.bp - nose, h + PI, s.roll * .92 + s.jr); Q.setFromEuler(E); T.set(at.x, s.y - drop * .3 + s.jy * .4, at.z); root.compose(T, Q, one);
      // the head: it stays more upright than the bicycle and looks where the way goes
      s.bob = o.still ? sin(o.t * 1.5) * .004 : 0; const crouch = clamp((r.v - 4) / 12) * .10 * (r.front > .4 ? .3 : 1); s.dip += (r.dive * .05 - s.dip) * min(1, dt * 18); p.set(0, EYE.y - crouch + s.bob - s.dip, EYE.z + (r.front > .3 ? .05 : 0)); E.set(s.bp * .85, h + PI, s.roll * .80); Q.setFromEuler(E); p.applyQuaternion(Q).add(T);
      const lead = clamp(way.bend(r.s + 3 + r.v * .35) * 3.0, -.20, .20) + r.w * .05; s.look += (((o.look || 0) + (o.still ? sin(o.t * .31) * .05 + sin(o.t * .17 + 1) * .04 : lead)) - s.look) * k; s.h = s.cut ? h : s.h + wr(h - s.h) * min(1, dt * 16);
      s.pit += ((-EYE.down + s.bp * .72 + (r.air ? -.05 : 0) + (o.still ? sin(o.t * .23) * .02 : 0) + (o.pitch || 0)) - s.pit) * k; s.shake *= exp(-dt * 6.5); const sh = s.shake * .032 * calm; let roll = s.roll * .62 + s.jr;
      if (s.tumble > 0) { s.tumble += dt; const q = clamp(s.tumble / .7); roll += s.side * q * q * 1.35; p.y = max(at.y + .34, p.y - q * q * .95); } p.x += s.jx; p.y += s.jy;
      E.set(s.pit + (random() - .5) * sh, s.h + s.look + PI + (random() - .5) * sh, roll + (random() - .5) * sh * .8); cam.quaternion.setFromEuler(E); cam.position.copy(p); cam.updateMatrixWorld(true); U.uEye.value.copy(p); U.uView.value.copy(cam.matrixWorld).invert(); fwd.set(0, 0, -1).applyQuaternion(cam.quaternion); s.cut = false;
      const fv = EYE.fov + clamp((r.v - 6) / 12) * .10; s.fov += (fv - s.fov) * min(1, dt * 3); return at;
    } };
}
