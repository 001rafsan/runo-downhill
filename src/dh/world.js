// The town on the hill: one packed mesh, one material, light that was worked out beforehand; sky and sea behind it.
import * as THREE from 'three';
import { U, HEAD, LENS, RAY } from './glsl.js';
import { at } from './path.js';
const S = THREE;
export const picture = (url, tries = 3) => new Promise((ok, bad) => { const im = new Image(); im.decoding = 'async'; im.onload = () => im.decode().then(() => ok(im), () => ok(im)); im.onerror = () => tries > 1 ? setTimeout(() => picture(url, tries - 1).then(ok, bad), 700) : bad(new Error('picture ' + url)); im.src = url; });
const LAYERS = 24;

export async function openTown(lean, tell = () => {}) {
  const t = lean ? '_s' : ''; let seen = 0; const need = ['la' + t, 'lb' + t, 'sky' + t, 't/signs' + t, 't/leafc' + t, 't/leafn' + t]; for (let i = 0; i < LAYERS; i++) for (const k of 'dn') need.push(`t/${i}${k}${t}`); const total = need.length + 16, step = () => tell(++seen / total);
  const data = new Promise((ok, bad) => { const w = new Worker(new URL('./unpack.worker.js', import.meta.url), { type: 'module' }); let last = 0; w.onmessage = e => { const m = e.data; if (m.got) { const k = Math.min(15, Math.floor(m.got / 420000)); while (last < k) { last++; step(); } return; } w.terminate(); while (last++ < 16) step(); m.error ? bad(new Error(m.error)) : ok(m); }; w.onerror = () => { w.terminate(); bad(new Error('worker')); }; w.postMessage({ url: new URL(at('world.bin'), location.href).href }); });
  const pics = {}; let k = 0; const lane = async () => { while (k < need.length) { const n = need[k++]; pics[n] = await picture(at(n + '.avif')); step(); } };
  const [d, known] = await Promise.all([data, fetch(at('seen.json')).then(r => r.ok ? r.json() : null).catch(() => null), ...Array.from({ length: 8 }, lane)]); return { ...d, pics, t, lean, known: new URLSearchParams(location.search).has('all') ? null : known };
}

export const plain = (gl, im, srgb, o = {}) => { const x = new S.Texture(im); x.colorSpace = srgb ? S.SRGBColorSpace : S.NoColorSpace; Object.assign(x, { generateMipmaps: false, minFilter: S.LinearFilter, magFilter: S.LinearFilter }, o); x.needsUpdate = true; gl.initTexture(x); return x; };
// a stack of pictures, filled by hand: they go straight from the decoder to the card. cut: the picture holds cut x cut of them
export function stack(r, pics, srgb, aniso, cut = 1) {
  const gl = r.getContext(), s = pics[0].naturalWidth / cut, n = pics.length * cut * cut, x = new S.DataArrayTexture(null, s, s, n); x.format = S.RGBAFormat; x.type = S.UnsignedByteType; x.colorSpace = srgb ? S.SRGBColorSpace : S.NoColorSpace; x.wrapS = x.wrapT = S.RepeatWrapping; x.generateMipmaps = false;
  const id = gl.createTexture(), lv = Math.floor(Math.log2(s)) + 1; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, id); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, lv, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, s, s, n); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
  if (cut === 1) pics.forEach((im, i) => gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, s, s, 1, gl.RGBA, gl.UNSIGNED_BYTE, im));
  else { const c = document.createElement('canvas'); c.width = c.height = s; const g = c.getContext('2d', { willReadFrequently: true }); pics.forEach((im, k) => { for (let i = 0; i < cut * cut; i++) { g.clearRect(0, 0, s, s); g.drawImage(im, -(i % cut) * s, -Math.floor(i / cut) * s); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, k * cut * cut + i, s, s, 1, gl.RGBA, gl.UNSIGNED_BYTE, c); } }); }
  gl.generateMipmap(gl.TEXTURE_2D_ARRAY); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MAG_FILTER, gl.LINEAR); if (cut > 1) { gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); x.wrapS = x.wrapT = S.ClampToEdgeWrapping; }
  const e = r.extensions.get('EXT_texture_filter_anisotropic'); if (e) gl.texParameterf(gl.TEXTURE_2D_ARRAY, e.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(aniso, r.capabilities.getMaxAnisotropy())); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
  const p = r.properties.get(x); p.__webglTexture = id; p.__webglInit = true; p.__version = x.version; r.resetState(); return x;
}
export function noiseTexture() {
  const n = 256, d = new Uint8Array(n * n * 4), g = (s, o) => { const v = new Float32Array(s * s).map((_, i) => { const k = Math.sin((i + 1) * 12.9898 + o * 78.233) * 43758.5453; return k - Math.floor(k); }); return (x, y) => { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), w = b * b * (3 - 2 * b), q = (p, r) => v[(p % s + s) % s + ((r % s + s) % s) * s]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - w) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * w; }; };
  for (let c = 0; c < 4; c++) { const L = [4, 8, 16, 32, 64].map((s, i) => [g(s << (c > 1 ? 1 : 0), c * 9 + i), (s << (c > 1 ? 1 : 0)) / n, .5 ** (i + 1)]); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let v = 0; for (const [f, k, a] of L) v += f(x * k, y * k) * a; d[(y * n + x) * 4 + c] = Math.max(0, Math.min(255, (v - .16) * 385)); } }
  const x = new S.DataTexture(d, n, n); x.wrapS = x.wrapT = S.RepeatWrapping; x.minFilter = S.LinearMipmapLinearFilter; x.magFilter = S.LinearFilter; x.generateMipmaps = true; x.needsUpdate = true; return x;
}

const VS = `precision highp float; precision highp int; in vec4 aPos; in vec4 aNor; in vec2 aUv; in vec4 aTin; in vec4 aL0; uniform vec4 uOrg; uniform vec3 uEye; uniform vec2 uFat; ${LENS}
out vec3 vP,vN,vT; out vec2 vUv,vLm; out vec4 vA; out vec3 vK; flat out int vM;
void main(){ int m=int(aPos.w+.5); bool map=m>=128; m&=127; bool lift=m>=64; m&=63; vM=m; vP=uOrg.xyz+aPos.xyz/uOrg.w; vN=aNor.xyz; vT=aTin.rgb*1.9921875; vUv=aUv/(m>=23&&m<=25?32768.:1024.); vec4 b=floor(aL0*255.+.5); vLm=vec2(b.x+b.y*256.,b.z+b.w*256.)/65535.; vA=aL0; vK=vec3(aNor.w*(m==25?127.:1.),aTin.a*6.,map?1.:0.);
 if(m>=28){ float d=length(vP-uEye); vP+=normalize(aNor.xyz+1e-4)*max(0.,d*uFat.x-(m==28?.004:.007)); }
 gl_Position=lens(vP); if(lift) gl_Position.z-=.0012; }`;
const FS = HEAD + `
uniform sampler2DArray uD,uR,uLc,uLn; uniform sampler2D uLa,uLb,uSigns; uniform vec4 uMat[30]; uniform float uFull;
in vec3 vP,vN,vT; in vec2 vUv,vLm; in vec4 vA; in vec3 vK; flat in int vM; layout(location=0) out vec4 o;
vec3 bumped(vec3 N,vec2 b){ vec2 dx=dFdx(vUv),dy=dFdy(vUv); vec3 p1=dFdx(vP),p2=dFdy(vP),a=cross(p2,N),c=cross(N,p1),T=a*dx.x+c*dy.x,B=a*dx.y+c*dy.y; float s=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); return normalize(N*sqrt(max(1.-dot(b,b),.05))+(T*b.x+B*b.y)*s); }
void main(){
  vec3 E=vP-uEye; float L=length(E); vec3 V=-E/L,N=normalize(vN),n=N,al,am; float ro=.8,sv,f0=.04,thru=0.,env=1.;
#ifdef LEAF
  float ly=floor(vK.x+.5); vec4 q=texture(uLn,vec3(vUv,ly)); float w=fwidth(q.b); if((q.b-.42)/max(w,.02)+.5<.5) discard; al=texture(uLc,vec3(vUv,ly)).rgb*vT; al*=mix(vec3(.74,.80,.60),vec3(1.26,1.14,.86),texture(uNoise,vP.xz*.19+vP.y*.13).r)*mix(.86,1.12,texture(uNoise,vP.zy*.83+vP.x*.5).g); vec2 b=q.rg*2.-1.; vec3 R=normalize(cross(vec3(0,1,0),V)),W=cross(V,R); n=normalize(N*.75+(R*b.x+W*b.y)*.75); ro=.52; thru=1.; am=vA.rgb*vA.rgb*TOP; sv=vA.a;
#else
  vec4 M=uMat[vM]; vec4 z=texture(uNoise,vP.xz*.037+vP.y*vec2(.047,.023)),z2=texture(uNoise,vec2(vP.x+vP.z,vP.y+vP.z*.31)*.17); float H=vK.y,wall=smoothstep(.6,.35,abs(N.y));
  if(vM<=23){
    al=texture(uD,vec3(vUv,M.x)).rgb*vT; vec3 q=texture(uR,vec3(vUv,M.x)).rgb; ro=q.b*M.z; vec2 b=(q.rg*2.-1.)*M.y;
    if(M.w==1.&&wall>0.){ // painted plaster: flakes that show the bare coat, runs of rain, a dirty foot
      vec2 wp=vec2(dot(vP.xz,vec2(N.z,-N.x)),vP.y); vec4 k=texture(uNoise,wp*.13+N.xz*.7),k2=texture(uNoise,wp*.55); float e=k.r*.62+k2.g*.38+(vK.x-.5)*.16+.10*smoothstep(1.2,.0,H),m=smoothstep(.700,.712,e),rim=smoothstep(.672,.700,e)-m;
      if(m>.01){ vec3 c=texture(uD,vec3(wp/2.4,12.)).rgb; vec3 q2=texture(uR,vec3(wp/2.4,12.)).rgb; al=mix(al,c*mix(vec3(1.1,1.08,1.04),vT*.6+.3,.35),m*.85); b=mix(b,(q2.rg*2.-1.)*1.2,m); ro=mix(ro,q2.b,m); }
      al*=1.-.34*rim; float run=texture(uNoise,vec2(wp.x*.62,wp.y*.034)).r*.7+k.b*.4; al*=mix(vec3(1.),vec3(.60,.54,.48),smoothstep(.56,.95,run)*.75); al*=mix(vec3(.50,.46,.42),vec3(1.),smoothstep(-.05,.75,H+(k2.r-.5)*.9)); al*=.84+.32*k.a; }
    else if(M.w==2.){ // rough stone: moss in the damp places, darker near the ground
      float ms=smoothstep(.52,.80,z.r*.55+z2.g*.35+.16*smoothstep(1.2,.0,H)); al=mix(al,al*vec3(.62,.78,.40),ms*.62); al*=mix(.66,1.,smoothstep(.0,.7,H+z2.r*.4)); al*=.82+.36*z.b; }
    else if(M.w==3.){ // ground: broad stains, dust, a worn line where wheels go
      vec4 g=texture(uNoise,vP.xz*.021),g2=texture(uNoise,vP.xz*.19); al*=.80+.40*g.r; al*=mix(1.,.72,smoothstep(.60,.80,g2.r*.55+g.g*.45)*.55); al=mix(al,al*vec3(1.10,1.04,.92),g.b*.5); if(vM==0){ vec2 cp=vP.xz*.33+g.rg*.6; float cr=abs(texture(uNoise,cp*.5).a-.5); al*=mix(.62,1.,smoothstep(.002,.016,cr+.012*g2.b)); } }
    else if(M.w==4.){ al*=.78+.44*z.b; if(vP.y<.02) discard; }
    else al*=.88+.24*z2.b;
    n=bumped(N,b); if(vM==23){ f0=mix(.05,.04,ro); }
  } else if(vM==24){ al=texture(uSigns,vUv).rgb*vT; ro=.58; n=normalize(N+(z2.rgb-.5)*.10); al*=.90+.14*z.b; }
  else { al=(vM==27?vec3(.018,.018,.02):vM==29?vec3(.03):vec3(.5))*vT; ro=vM==26?.42:.62; if(vM==26||vM==28){ f0=mix(.04,.30,uFull); al*=.80; } al*=.80+.35*z2.b; }
  if(vK.z>.5){ am=texture(uLa,vLm).rgb; am*=am*TOP; sv=texture(uLb,vLm).r; } else { am=vA.rgb*vA.rgb*TOP; sv=vA.a; }
#endif
  sv*=shaded(vP);
  float nl=dot(n,uSun),nv=sat(dot(n,V)); vec3 sun=uSunCol*sv,col;
#ifdef LEAF
  col=al*(am*(.85+.3*n.y)+sun*(sat(nl*.7+.3)*.75))+al*al*vec3(1.6,1.9,.5)*sun*sat(-nl*.5+.5)*.55*thru; f0=.03;
#else
  float g=dot(n,N); col=al*(am*(1.+.5*(n.y-N.y))*(.3+.7*g)+sun*sat(nl));
#endif
  // shine: the sun itself, and the sky where the place can see it
  ro=clamp(ro,.05,1.); vec3 h=normalize(uSun+V); float a=max(ro*ro,.02); col+=sun*sat(nl)*min(ggx(sat(dot(n,h)),a)*(f0+(1.-f0)*pow(1.-sat(dot(h,V)),5.))*.25/max(.1,nl*.5+nv*.5)*3.1416,8.)*.32;
#ifndef LEAF
  if(uFull>.5&&(ro<.6||vM==23)){ vec3 R=reflect(-V,n); float fr=f0+(max(1.-ro,f0)-f0)*pow(1.-nv,5.),occ=sat(lum(am)*.75); vec3 e; if(vM==23&&ro<.3){ float t=texture(uNoise,vP.xz*.11+R.xz*.35).r,sk=smoothstep(.02,.32,R.y+(t-.5)*.35); e=mix(vec3(.30,.26,.21)*(.5+t),skyAt(vec3(R.x,max(R.y,.05),R.z),1.5),sk); fr=max(fr,.10); occ=max(occ,.45); } else e=mix(am*.7,skyAt(R,2.+ro*5.),smoothstep(-.1,.4,R.y)); col+=e*fr*occ; }
#endif
  vec4 f=air(-V,L); o=vec4(mix(col,f.rgb,f.a),L);
}`;
// sky and sea in one: the last thing drawn, wherever nothing else is
const SKYV = `precision highp float; in vec3 position; out vec2 v; void main(){ v=position.xy; gl_Position=vec4(position.xy,1.,1.); }`;
const SKYF = HEAD + `uniform mat4 uView; uniform vec4 uLens; ${RAY} in vec2 v; layout(location=0) out vec4 o;
void main(){ vec3 d=transpose(mat3(uView))*ray(v); float s=sat(dot(d,uSun)),L=6000.; vec3 c;
 if(d.y>-.0006||uEye.y<.5){ c=skyAt(d,0.); c=mix(c,vec3(.80,.90,1.02)*1.55,exp(-max(d.y,0.)*13.)*.55); c+=vec3(1.,.93,.82)*(smoothstep(.99985,.99996,s)*60.+pow(s,900.)*4.+pow(s,60.)*.35); }
 else { float t=uEye.y/-d.y; vec2 p=uEye.xz+d.xz*t; L=min(t,6000.); float k=1./(1.+t*.004); vec2 q1=mat2(.80,.60,-.60,.80)*p,q2=mat2(.37,.929,-.929,.37)*p,q3=mat2(-.55,.835,-.835,-.55)*p; vec2 w=(texture(uNoise,q1*vec2(.0083,.021)+uTime*.004).rg-.5)+(texture(uNoise,q2*vec2(.039,.067)-uTime*.007).ba-.5)*.7+(texture(uNoise,q3*vec2(.17,.23)+uTime*.02).rg-.5)*.35*k; vec3 n=normalize(vec3(w.x*.34*k+w.x*.05,1.,w.y*.34*k+w.y*.05)); vec3 R=reflect(d,n); R.y=abs(R.y)+.02; float fr=.02+.98*pow(1.-sat(dot(n,-d)),5.); fr=min(fr,.62); vec3 deep=mix(vec3(.016,.115,.175),vec3(.035,.235,.255),smoothstep(.2,.8,texture(uNoise,q3*.0017).r*.6+texture(uNoise,q1*.0043).b*.4))*2.6; c=mix(deep,skyAt(R,3.),fr); float g=ggx(sat(dot(n,normalize(uSun-d))),.10); c+=uSunCol*g*.06*fr*3.; c+=vec3(.6)*smoothstep(.80,.95,texture(uNoise,q2*vec2(.027,.058)+uTime*.003).r)*k*.22; float f=1.-exp(-t*.00085); c=mix(c,vec3(.76,.88,1.0)*1.62,f*.88); }
 o=vec4(c,L); }`;

export function buildTown(r, tw) {
  const { head, out, pics, t, lean } = tw, attr = { aPos: new S.BufferAttribute(out.pos, 4), aNor: new S.BufferAttribute(out.nor, 4, true), aUv: new S.BufferAttribute(out.uv, 2), aTin: new S.BufferAttribute(out.tin, 4, true), aL0: new S.BufferAttribute(out.l0, 4, true) }, index = new S.BufferAttribute(out.idx, 1);
  // layer, bumps, roughness, kind: 0 plain, 1 painted plaster, 2 stone, 3 ground, 4 wild slope
  const KIND = { asphalt: 3, slab: 3, paver: 3, cobble: 3, curb: 3, slate: 2, rubble: 2, block: 2, plaster: 1, stain: 1, peel: 1, trim: 0, wild: 4, grass: 4 }, M = head.mat.map((n, i) => new S.Vector4(Math.min(i, 23), n === 'slate' || n === 'rubble' ? 1.25 : n === 'win' ? 0 : 1, n === 'ply' ? .85 : 1, KIND[n] || 0)); while (M.length < 30) M.push(new S.Vector4());
  const D = [], R = []; for (let i = 0; i < LAYERS; i++) { D.push(pics[`t/${i}d${t}`]); R.push(pics[`t/${i}n${t}`]); }
  U.uNoise.value = noiseTexture(); U.uSun.value.fromArray(head.sun); U.uSky.value = plain(r, pics['sky' + t], false, { wrapS: S.RepeatWrapping, generateMipmaps: true, minFilter: S.LinearMipmapLinearFilter });
  const u = { ...U, uD: { value: stack(r, D, true, lean ? 3 : 8) }, uR: { value: stack(r, R, false, lean ? 1 : 4) }, uLc: { value: stack(r, [pics['t/leafc' + t]], true, 1, 4) }, uLn: { value: stack(r, [pics['t/leafn' + t]], false, 1, 4) }, uLa: { value: plain(r, pics['la' + t]) }, uLb: { value: plain(r, pics['lb' + t]) }, uSigns: { value: plain(r, pics['t/signs' + t], true, { generateMipmaps: true, minFilter: S.LinearMipmapLinearFilter, anisotropy: lean ? 2 : 8 }) }, uMat: { value: M }, uFull: { value: lean ? 0 : 1 }, uFat: { value: new S.Vector2(.0009, 0) } };
  for (const k in pics) delete pics[k];
  const group = new S.Group(), fs = FS.replace(/TOP/g, head.top.toFixed(1)), mk = (def, side) => new S.RawShaderMaterial({ glslVersion: S.GLSL3, vertexShader: VS, fragmentShader: fs, uniforms: u, side, defines: def ? { [def]: 1 } : {} }), solid = mk('', S.FrontSide), leaf = mk('LEAF', S.DoubleSide), chunks = [];
  // every piece has its own zero point and scale
  const org = new S.Vector4(); u.uOrg = { value: org }; solid.uniforms.uOrg = leaf.uniforms.uOrg = u.uOrg;
  for (const s of head.sec) {
    const box = new S.Box3(new S.Vector3(...s.lo), new S.Vector3(...s.hi)), ball = box.getBoundingSphere(new S.Sphere()), own = new S.Vector4(...s.o, s.k), c = { n: s.n, box, ball, near: s.n[0] === 'c', i: s.n[0] === 'c' ? +s.n.slice(1) : -1, m: [] };
    for (const [k, mat] of [[0, solid], [1, leaf], [2, solid]]) { const a = s.i[k], n = s.i[k + 1] - a; if (!n) continue; const q = new S.BufferGeometry(); for (const e in attr) q.setAttribute(e, attr[e]); q.setIndex(index); q.setDrawRange(a, n); q.boundingSphere = ball; const m = new S.Mesh(q, mat); m.frustumCulled = false; m.matrixAutoUpdate = false; m.name = s.n; m.onBeforeRender = () => { org.copy(own); mat.uniformsNeedUpdate = true; }; m.userData.k = k; group.add(m); c.m.push(m); }
    chunks.push(c);
  }
  const tri = new S.BufferGeometry(); tri.setAttribute('position', new S.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const sky = new S.Mesh(tri, new S.RawShaderMaterial({ glslVersion: S.GLSL3, vertexShader: SKYV, fragmentShader: SKYF, uniforms: { ...U }, depthWrite: false, depthFunc: S.LessEqualDepth })); sky.frustumCulled = false; sky.renderOrder = 9; group.add(sky);
  // only what the lens can see, nearest first; pieces of the way far ahead hide behind the houses
  const v = new S.Vector3(), known = sight(tw.known, head.sec.reduce((a, s) => a + [0, 1, 2].filter(k => s.i[k + 1] > s.i[k]).length, 0)); let seen = 0; { let i = 0; for (const c of chunks) for (const m of c.m) m.userData.id = i++; }
  function look(eye, fwd, half, s, reach = 9) { seen = 0; known?.at(s); const at = Math.floor(s / 25); for (const c of chunks) { v.copy(c.ball.center).sub(eye); const d = v.length(), R = c.ball.radius; let on = d < R || v.dot(fwd) > d * Math.cos(Math.min(Math.PI, half + Math.asin(R / d))); if (c.near && Math.abs(c.i - at) > reach) on = false; for (const m of c.m) { m.visible = on && !(m.userData.k === 2 && d > 160) && (!known || known.has(m.userData.id)); m.renderOrder = m.userData.k === 1 ? 5 + Math.min(d, 900) / 1000 : Math.min(d, 2000) / 1000; } if (on) seen++; } return seen; }
  return { group, u, head, sky, chunks, look, known, lights: lights(head, out), way: head.way, get seen() { return seen; } };
}

// what was measured beforehand (art/shore/seen.mjs): which pieces and which people can be seen from this stretch of the way
function sight(k, n) {
  if (!k || k.town !== n) return null; const raw = Uint8Array.from(atob(k.bits), c => c.charCodeAt(0)), W = raw.length / k.rows, now = new Uint8Array(W), bin = new Map(k.bins.map((b, i) => [b, n + i])); let was = -1;
  return { at(s) { const i = Math.max(0, Math.min(k.rows - 1, Math.floor(s / k.step))); if (i === was) return; was = i; for (let b = 0; b < W; b++) { let v = 0; for (let j = Math.max(0, i - 1); j <= Math.min(k.rows - 1, i + 2); j++) v |= raw[j * W + b]; now[b] = v; } }, has: i => (now[i >> 3] >> (i & 7) & 1) === 1, folk(s) { const i = bin.get(Math.max(0, Math.floor(s / 5))); return i === undefined || (now[i >> 3] >> (i & 7) & 1) === 1; } };
}

// what light the rider gets: six sides of soft light along the way, and the sun flickering over the road
function lights(h, o) {
  const n = h.road[0], top = h.top / 65025, box = Array.from({ length: 6 }, () => new S.Vector3()), W = h.way.w, ds = h.way.ds, [N, K] = h.rib, step = 2, rows = Math.ceil(N / step), d = new Uint8Array(rows * K); for (let i = 0; i < rows; i++) for (let k = 0; k < K; k++) d[i * K + k] = (o.rib[Math.min(N - 1, i * step) * K + k] + o.rib[Math.min(N - 1, i * step + 1) * K + k]) >> 1;
  const rib = new S.DataTexture(d, K, rows, S.RedFormat, S.UnsignedByteType); rib.minFilter = rib.magFilter = S.LinearFilter; rib.unpackAlignment = 1; rib.needsUpdate = true;
  // the sides come as x, -x, north, south, up, down of the drawing; here: x, -x, y, -y, z, -z
  const side = [0, 1, 4, 5, 3, 2];
  return { rib, len: rows * .1 * step, box, half: s => W[Math.max(0, Math.min(W.length - 1, Math.round(s / ds)))],
    at(s, dd) { const x = Math.max(0, Math.min(n - 1.001, s)), i = x | 0, a = x - i, e = Math.max(-1, Math.min(1, dd / (.55 * this.half(s)))) + 1, j = Math.min(1, e | 0), b = e - j; for (let k = 0; k < 6; k++) { let r = 0, g = 0, c = 0; for (let q = 0; q < 4; q++) { const w = (q & 1 ? a : 1 - a) * (q & 2 ? b : 1 - b), m = (((i + (q & 1)) * 3 + j + (q >> 1)) * 6 + side[k]) * 3; r += o.road[m] ** 2 * w; g += o.road[m + 1] ** 2 * w; c += o.road[m + 2] ** 2 * w; } box[k].set(r, g, c).multiplyScalar(top); } return box; },
    person: i => ({ c: side.map(k => { const m = (i * 6 + k) * 3; return [o.pe[m] ** 2 * top, o.pe[m + 1] ** 2 * top, o.pe[m + 2] ** 2 * top]; }), s: [0, 1, 2].map(k => o.ps[i * 3 + k] / 255) }) };
}
