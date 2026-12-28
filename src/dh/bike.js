// The bicycle and the rider's own arms. Bar, fork, wheel, levers, hands and sleeves each move by a matrix of their own.
import * as THREE from 'three';
import { U, HEAD, LENS } from './glsl.js';
import { at } from './path.js';
const S = THREE, V = (x = 0, y = 0, z = 0) => new S.Vector3(x, y, z), clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const SLOT = { 0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 10: 6, 11: 7, 20: 9, 21: 10 }; // hands 6 and 9, forearms 7 and 10, upper arms 8 and 11

export async function openRide() {
  const r = await fetch(at('ride.bin')); if (!r.ok) throw new Error('ride ' + r.status); const raw = new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  const hl = raw[0] | raw[1] << 8 | raw[2] << 16, h = JSON.parse(new TextDecoder().decode(raw.subarray(4, 4 + hl))); let p = 4 + hl;
  const wide = (n, w, T) => { const o = new T(n * w); for (let c = 0; c < w; c++) { let s = 0; for (let i = 0; i < n; i++) { const z = raw[p + i] | raw[p + n + i] << 8 | raw[p + 2 * n + i] << 16; s += z >>> 1 ^ -(z & 1); o[i * w + c] = s; } p += 3 * n; } return o; };
  const bytes = (n, w, T, k = w) => { const o = new Uint8Array(n * k); for (let c = 0; c < w; c++) { let s = 0; for (let i = 0; i < n; i++) o[i * k + c] = s = s + raw[p + i] & 255; p += n; } return new T(o.buffer); };
  const pos = wide(h.v, 3, Int16Array), idx = wide(h.i, 1, Uint32Array), nor = bytes(h.v, 3, Int8Array, 4), col = bytes(h.v, 8, Uint8Array); return { h, pos, idx, nor, col };
}

const MOVE = `uniform mat4 uPart[12]; in vec3 aPos; in vec4 aNor; in vec4 aCol; in vec4 aRm;
int slot(){ int p=int(aCol.a*255.+.5); return p<6?p:p==10?6:p==11?7:p==20?9:10; }
void place(out vec3 P,out vec3 N,out int k){ k=slot(); vec4 v=vec4(aPos/16384.,1.); P=(uPart[k]*v).xyz; N=mat3(uPart[k])*aNor.xyz; if(k==7||k==10){ float t=aRm.b*2.,b=smoothstep(.78,1.22,t); if(b>0.){ P=mix(P,(uPart[k+1]*v).xyz,b); N=mix(N,mat3(uPart[k+1])*aNor.xyz,b); } } N=normalize(N); }
`;
const VS = `precision highp float; precision highp int; ${LENS} ${MOVE} out vec3 vP,vN,vC,vL; out vec4 vR; flat out int vK;
void main(){ int k; place(vP,vN,k); vK=k; vC=aCol.rgb*aCol.rgb; vC=mix(vC,vC*aCol.rgb,.2); vR=aRm; vL=aPos/16384.; gl_Position=lens(vP); }`;
const FS = HEAD + `uniform sampler2D uRib; uniform vec3 uBox[6]; uniform vec4 uAt,uDir; uniform float uRows,uHalf,uSpin,uAir; in vec3 vP,vN,vC,vL; in vec4 vR; flat in int vK; layout(location=0) out vec4 o;
float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 E=vP-uEye; float L=length(E); vec3 V=-E/L,N=normalize(vN); if(!gl_FrontFacing) N=-N; float ro=vR.r,me=vR.g,ao=vR.a; vec3 al=vC;
 bool cloth=vK>=6; float up=vP.y-uAt.y;
 if(cloth){ // knitted glove, woven sleeve
  vec2 w=vK==6||vK==9?vec2(vL.x+vL.y*.3,vL.z)*560.:vec2(vR.b*330.,atan(vN.y,vN.x)*46.); float fa=smoothstep(.9,.25,max(fwidth(w.x),fwidth(w.y))); float k=sin(w.x*3.1416)*sin(w.y*3.1416); al*=1.+k*.13*fa; al*=.93+.14*texture(uNoise,vL.xz*5.+vL.y*3.).r; }
 else if(vK==3){ al*=.8+.5*texture(uNoise,vL.yz*3.).r; }
 else { float d=texture(uNoise,vL.xz*2.3+vL.y).g; ro=clamp(ro+(d-.5)*.16,.06,1.); al*=.94+.12*d; float dust=smoothstep(.45,.95,texture(uNoise,vL.xy*6.+vL.z*4.).b)*(.05+.05*sat(N.y)); al=mix(al,vec3(.30,.26,.20),dust*(1.-me)); ro=mix(ro,.8,dust*2.); }
 // the sun through the leaves: found where this point's own ray meets the light measured over the road
 vec3 R0=vP-uSun*((up-.95)/uSun.y)-uAt.xyz; float fs=dot(R0.xz,uDir.xy),fd=dot(R0.xz,uDir.zw); vec2 q=vec2((uAt.w+fd)/(2.*(uHalf+.1))+.5,uRows+fs*5.); vec2 sz=vec2(textureSize(uRib,0)); float sv=texture(uRib,vec2((q.x*15.+.5)/16.,(q.y+.5)/sz.y)).r; if(uAir>0.) sv=mix(sv,1.,uAir); sv=smoothstep(.0,.92,sv)*shaded(vP);
 vec3 n2=N*N,am=n2.x*(N.x>0.?uBox[0]:uBox[1])+n2.y*(N.y>0.?uBox[2]:uBox[3])+n2.z*(N.z>0.?uBox[4]:uBox[5]); vec3 mean=(uBox[0]+uBox[1]+uBox[4]+uBox[5])*.25;
 float nl=dot(N,uSun),nv=sat(dot(N,V)); vec3 sun=uSunCol*sv,f0=mix(vec3(.045),al,me),df=al*(1.-me); ao=mix(ao*ao,ao,.4); vec3 c=df*(am*ao+sun*(cloth?sat(nl*.86+.14)*mix(1.,ao,.3):sat(nl))); if(cloth) c+=df*(am+sun*.35)*pow(1.-nv,3.)*.45*ao+df*df*sun*sat(-nl)*.10;
 vec3 h=normalize(uSun+V); float a=max(ro*ro,.012),nh=sat(dot(N,h)); vec3 F=f0+(1.-f0)*pow(1.-sat(dot(h,V)),5.); if(!cloth) c+=sun*sat(nl)*F*min(ggx(nh,a)*.25/max(.08,nl*.5+nv*.5),14.);
 if(!cloth){ vec3 R=reflect(-V,N); vec3 e=mix(R.y>0.?mix(mean,uBox[2],R.y):mix(mean,uBox[3]*.8,-R.y),skyAt(R,ro*7.),smoothstep(-.02,.45,R.y)*sat(lum(uBox[2])*.7)*(1.-ro*.5)); vec3 fr=f0+(max(vec3(1.-ro),f0)-f0)*pow(1.-nv,5.); c+=e*fr*mix(ao,1.,.2); }
 o=vec4(max(c,0.),vK==3?-1.-uSpin:-1.); }`;
const DV = `precision highp float; precision highp int; uniform mat4 projectionMatrix,viewMatrix; ${MOVE} void main(){ vec3 P,N; int k; place(P,N,k); gl_Position=projectionMatrix*viewMatrix*vec4(P,1.); }`, DF = `precision highp float; out vec4 o; void main(){ o=vec4(1.); }`;
const PV = `precision highp float; uniform mat4 projectionMatrix,viewMatrix,modelMatrix; in vec3 position; void main(){ gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }`;

// a turn that carries one pair of directions onto another
function basis(a, b, M) { const x = a.clone().normalize(), z = x.clone().cross(b).normalize(), y = z.clone().cross(x); return M.makeBasis(x, y, z); }

export function buildRide(o, lights) {
  const { h } = o, P3 = a => V(...a), top = P3(h.top), dir = P3(h.dir), axle = P3(h.axle), part = Array.from({ length: 12 }, () => new S.Matrix4()), g = new S.BufferGeometry();
  g.setAttribute('aPos', new S.BufferAttribute(o.pos, 3)); g.setAttribute('aNor', new S.BufferAttribute(o.nor, 4, true)); const cb = new S.InterleavedBuffer(o.col, 8); g.setAttribute('aCol', new S.InterleavedBufferAttribute(cb, 4, 0, true)); g.setAttribute('aRm', new S.InterleavedBufferAttribute(cb, 4, 4, true)); g.setIndex(new S.BufferAttribute(o.idx, 1));
  const u = { ...U, uPart: { value: part }, uRib: { value: lights.rib }, uBox: { value: lights.box }, uAt: { value: new S.Vector4() }, uDir: { value: new S.Vector4() }, uRows: { value: 0 }, uHalf: { value: 2 }, uSpin: { value: 0 }, uAir: { value: 0 } };
  const m = new S.Mesh(g, new S.RawShaderMaterial({ glslVersion: S.GLSL3, vertexShader: VS, fragmentShader: FS, uniforms: u, side: S.DoubleSide })); m.frustumCulled = false; const scene = new S.Scene(); scene.add(m); scene.matrixWorldAutoUpdate = false;
  // what throws the shadow: the same bicycle and arms, and a plain figure for the rest of the rider
  const dark = new S.Scene(), dm = new S.Mesh(g, new S.RawShaderMaterial({ glslVersion: S.GLSL3, vertexShader: DV, fragmentShader: DF, uniforms: { uPart: u.uPart }, side: S.DoubleSide })); dm.frustumCulled = false; dark.add(dm);
  const pm = new S.RawShaderMaterial({ glslVersion: S.GLSL3, vertexShader: PV, fragmentShader: DF, side: S.DoubleSide }), body = new S.Group(), torso = new S.Group(), legs = new S.Group(); body.add(torso, legs); body.matrixAutoUpdate = false; dark.add(body);
  const cap = (a, b, r0, r1 = r0) => { const L = a.distanceTo(b), q = new S.Mesh(new S.CylinderGeometry(r1, r0, L, 12, 1), pm); q.position.copy(a).lerp(b, .5); q.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); const s = new S.Mesh(new S.SphereGeometry(r1, 12, 8), pm); s.position.copy(b); const t = new S.Mesh(new S.SphereGeometry(r0, 12, 8), pm); t.position.copy(a); return [q, s, t]; };
  const hip = V(0, .98, .58); torso.position.copy(hip); const T = (...a) => torso.add(...cap(...a)); T(V(0, 0, 0), V(0, .36, -.34), .17, .19); T(V(-.17, .42, -.36), V(.17, .42, -.36), .085); const head = new S.Mesh(new S.SphereGeometry(.142, 16, 12), pm); head.scale.set(.92, 1, 1.14); head.position.set(0, .60, -.50); torso.add(head); const peak = new S.Mesh(new S.BoxGeometry(.17, .02, .12), pm); peak.position.set(0, .66, -.68); torso.add(peak);
  for (const s of [-1, 1]) { const knee = V(s * .17, .66, s > 0 ? .10 : .34), foot = V(s * .13, .34, s > 0 ? .16 : .60); legs.add(...cap(V(s * .10, .96, .56), knee, .085, .062), ...cap(knee, foot, .058, .042), ...cap(foot, foot.clone().add(V(0, -.03, -.20)), .045, .035)); }
  const ring = (z, y, r) => { const q = new S.Mesh(new S.TorusGeometry(r - .03, .032, 8, 40), pm); q.rotation.y = Math.PI / 2; q.position.set(0, y, z); return q; }; legs.add(ring(axle.z + 1.22, h.R, h.R), ...cap(V(0, .92, .04), V(0, .36, .42), .034), ...cap(V(0, .86, .05), V(0, .74, .60), .026), ...cap(V(0, .74, .62), V(0, .36, .42), .022), ...cap(V(0, .36, .42), V(0, h.R, axle.z + 1.22), .024));
  for (const q of [m, dm]) { q.matrixAutoUpdate = false; }
  const root = new S.Matrix4(), steer = new S.Matrix4(), M = new S.Matrix4(), A = new S.Matrix4(), B = new S.Matrix4(), Q = new S.Quaternion(), upAx = dir.clone().negate(), rest = h.limb.map(l => { const [w, e, s] = l.map(P3), H = V(0, -1, .2), M1 = basis(e.clone().sub(w), s.clone().sub(e), new S.Matrix4()).invert(), M2 = basis(s.clone().sub(e), w.clone().sub(e), new S.Matrix4()).invert(); void H; return { w, e, s, l1: w.distanceTo(e), l2: e.distanceTo(s), M1, M2, side: Math.sign(w.x) }; });
  const about = (p, q, out) => out.makeTranslation(p.x, p.y, p.z).multiply(A.makeRotationFromQuaternion(q)).multiply(B.makeTranslation(-p.x, -p.y, -p.z)), levP = [-1, 1].map(s => V(s * .244, 1.106, -.058)), w = V(), e = V(), s = V(), d = V(), n = V(), pole = V();
  const st = { turn: 0 };
  return { scene, dark, u, mesh: m, part, tris: h.i / 3, R: h.R,
    // root: where the ground is under the steering axis, looking along the ride. dive 0..1, turn in radians, brakes 0..1, lean of the body
    pose(rootM, k) {
      root.copy(rootM); const c = clamp(k.dive, 0, 1) * .115; st.turn = k.turn; part[0].copy(root); Q.setFromAxisAngle(upAx, k.turn); about(top, Q, steer); part[1].multiplyMatrices(root, steer);
      part[2].copy(part[1]).multiply(M.makeTranslation(upAx.x * c, upAx.y * c, upAx.z * c)); part[3].copy(part[2]).multiply(M.makeTranslation(axle.x, axle.y, axle.z)).multiply(A.makeRotationX(-k.spin)).multiply(B.makeTranslation(-axle.x, -axle.y, -axle.z));
      for (const i of [0, 1]) { Q.setFromAxisAngle(V(0, 1, 0), (i ? 1 : -1) * -.13 * (i ? k.rear : k.front)); about(levP[i], Q, M); part[4 + i].multiplyMatrices(part[1], M); }
      for (const i of [0, 1]) { const R = rest[i], hand = part[6 + i * 3]; hand.copy(part[1]); // the hands stay on the grips; the elbows give way
        w.copy(R.w).applyMatrix4(steer); s.copy(R.s); s.x += k.bx; s.y += k.by; s.z += k.bz; d.copy(s).sub(w); const D = clamp(d.length(), .08, (R.l1 + R.l2) * .995); d.normalize(); if (D < s.distanceTo(w)) s.copy(w).addScaledVector(d, D);
        pole.set(R.side * (1.0 + k.wide), -.55, -.12 + .25); const a = (R.l1 * R.l1 - R.l2 * R.l2 + D * D) / (2 * D), r = Math.sqrt(Math.max(1e-5, R.l1 * R.l1 - a * a)); n.copy(pole).addScaledVector(d, -pole.dot(d)).normalize(); e.copy(w).addScaledVector(d, a).addScaledVector(n, r);
        basis(e.clone().sub(w), s.clone().sub(e), M).multiply(R.M1); part[7 + i * 3].multiplyMatrices(root, A.makeTranslation(w.x, w.y, w.z).multiply(M).multiply(B.makeTranslation(-R.w.x, -R.w.y, -R.w.z))); basis(s.clone().sub(e), w.clone().sub(e), M).multiply(R.M2); part[8 + i * 3].multiplyMatrices(root, A.makeTranslation(e.x, e.y, e.z).multiply(M).multiply(B.makeTranslation(-R.e.x, -R.e.y, -R.e.z))); }
      body.matrix.copy(root); torso.position.set(hip.x + k.bx * .8, hip.y + k.by, hip.z + k.bz); torso.rotation.z = -k.bx * .5; body.updateMatrixWorld(true);
      u.uSpin.value = clamp(k.v / 9, 0, 1) * .6;
    },
    // where on the road we are, for the light: p on the road, s and d along and across, h the direction of the road
    light(x, y, z, sAt, dAt, hd, half, air) { lights.at(sAt, dAt); u.uAt.value.set(x, y, z, dAt); u.uDir.value.set(Math.sin(hd), Math.cos(hd), Math.cos(hd), -Math.sin(hd)); u.uRows.value = sAt * 5; u.uHalf.value = half; u.uAir.value = air; } };
}
