// The helmet camera's film: it opens and closes to the light, smears what rushes past, glows, and has a little grain.
import * as THREE from 'three';
import { U, RAY } from './glsl.js';
const V = `precision highp float; in vec3 position; out vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`, P = `precision highp float; in vec2 v; layout(location=0) out vec4 o; uniform sampler2D t; uniform vec2 px; `;
const DOWN = P + `uniform float first; vec4 s(float x,float y){ vec4 c=texture(t,v+px*vec2(x,y)); if(first>.5){ c.rgb=min(max(c.rgb,0.),vec3(40.)); } return c; }
void main(){ vec4 a=s(-1.,-1.)+s(1.,-1.)+s(-1.,1.)+s(1.,1.); vec4 b=s(-2.,-2.)+s(2.,-2.)+s(-2.,2.)+s(2.,2.),c=s(-2.,0.)+s(2.,0.)+s(0.,-2.)+s(0.,2.),d=s(0.,0.); vec4 r=a*.125+b*.03125+c*.0625+d*.125; if(first>.5){ float l=max(r.r,max(r.g,r.b)); r.rgb*=smoothstep(1.2,5.,l); } o=max(r,0.); }`;
const UP = P + `uniform sampler2D base; uniform float k; void main(){ vec4 r=texture(t,v)*4.; r+=(texture(t,v+px*vec2(-1,0))+texture(t,v+px*vec2(1,0))+texture(t,v+px*vec2(0,-1))+texture(t,v+px*vec2(0,1)))*2.; r+=texture(t,v+px*vec2(-1,-1))+texture(t,v+px*vec2(1,-1))+texture(t,v+px*vec2(-1,1))+texture(t,v+px*vec2(1,1)); o=texture(base,v)+r/16.*k; }`;
// how bright the view is, worked out on the card in a single point and remembered from picture to picture
const EYE = P + `uniform sampler2D was; uniform float dt,cut; void main(){ float s=0.,w=0.; for(int y=0;y<9;y++) for(int x=0;x<14;x++){ vec2 p=(vec2(x,y)+.5)/vec2(14.,9.); vec4 c=texture(t,p); if(c.a<0.) continue; float l=dot(min(max(c.rgb,0.),vec3(9.)),vec3(.2126,.7152,.0722)),k=c.a>3000.?.22:1.; k*=mix(.55,1.,smoothstep(.75,.2,abs(p.x-.5))); s+=log(l+.012)*k; w+=k; } float g=exp(s/max(w,.01)),want=clamp(.34/pow(g,.60),.15,.80),old=texture(was,vec2(.5)).r; float q=1.-exp(-dt*(want<old?5.5:3.2)); o=vec4(cut>.5||!(old>0.)?want:exp(mix(log(old),log(want),q)),g,0.,1.); }`;
const LAST = P + `uniform sampler2D glow,eye; uniform mat4 was,now; uniform vec4 uLens; uniform vec3 uEye; uniform vec2 wheel; uniform float time,shut,grain,bloom,fade,hurt,sharp,soft,gain,asp; ${RAY}
vec2 back(vec3 p){ float q=length(p.xy),r=tan(min(atan(q,-p.z)*uLens.z,uLens.w)); return (q>1e-6?p.xy/q:vec2(0.))*r*uLens.xy; }
vec3 sq(vec3 c){ return c/(1.+max(c.r,max(c.g,c.b))); } vec3 un(vec3 c){ return c/max(1.-max(c.r,max(c.g,c.b)),1e-3); } vec3 at(vec2 p){ return sq(max(texture(t,p).rgb,0.)); }
vec3 smoothed(vec3 c){ const vec3 W=vec3(.299,.587,.114); vec3 m=sq(c); float nw=dot(at(v-px),W),ne=dot(at(v+px*vec2(1.,-1.)),W),sw=dot(at(v+px*vec2(-1.,1.)),W),se=dot(at(v+px),W),l=dot(m,W),lo=min(l,min(min(nw,ne),min(sw,se))),hi=max(l,max(max(nw,ne),max(sw,se))); if(hi-lo<max(.016,hi*.09)) return c; vec2 d=vec2((sw+se)-(nw+ne),(nw+sw)-(ne+se)); float r=max((nw+ne+sw+se)*.03125,.0078),k=1./(min(abs(d.x),abs(d.y))+r); d=clamp(d*k,-6.,6.)*px; vec3 A=.5*(at(v+d*(1./3.-.5))+at(v+d*(2./3.-.5))),B=A*.5+.25*(at(v-d*.5)+at(v+d*.5)); float b=dot(B,W); return un(b<lo||b>hi?A:B); }
vec3 film(vec3 x){ x=mat3(.8425,.0423,.0424,.0784,.8785,.0784,.0792,.0792,.8791)*x; x=clamp((log2(max(x,1e-6))+12.47393)/16.5,0.,1.); vec3 x2=x*x,x4=x2*x2; x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232; x=pow(max(x,0.),vec3(1.34)); float m=dot(x,vec3(.2126,.7152,.0722)); x=m+(x-m)*1.12; return mat3(1.1969,-.0529,-.053,-.098,1.1519,-.098,-.099,-.099,1.1511)*x; }
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec2 c=v-.5; float r2=dot(c*vec2(1.,.8),c*vec2(1.,.8)); vec4 a0=texture(t,v); vec3 a=max(a0.rgb,0.); if(soft>.5) a=smoothed(a);
 // where this point was a moment ago
 vec2 mv=vec2(0.); float me=a0.a; if(me>0.){ vec3 d=ray(v*2.-1.)*min(me,6000.); vec3 w=(now*vec4(d,1.)).xyz; vec3 q=(was*vec4(w,1.)).xyz; mv=(v*2.-1.-back(q))*.5; } else mv=wheel*(-1.-me);
 mv*=shut; float ml=length(mv*vec2(asp,1.)); if(ml>.10) mv*=.10/ml;
 if(ml>.0012){ float j=h(gl_FragCoord.xy+fract(time)*97.)-.5,w=1.; const int N=TAPS; for(int i=0;i<N;i++){ float k=(float(i)+.5+j)/float(N)-.5; vec4 q=texture(t,clamp(v+mv*k,vec2(.001),vec2(.999))); float g=me>0.?(q.a>0.?1.:0.):(q.a<0.?1.:0.); a+=min(max(q.rgb,0.),vec3(30.))*g; w+=g; } a/=w; }
 else if(sharp>0.){ vec3 b=texture(t,v+px*vec2(1,0)).rgb+texture(t,v-px*vec2(1,0)).rgb+texture(t,v+px*vec2(0,1)).rgb+texture(t,v-px*vec2(0,1)).rgb; vec3 w=max(a,0.)*4.-b; a=max(a+clamp(w*sharp,-a*.3,a*.3),0.); }
 a+=texture(glow,v).rgb*bloom; a*=texture(eye,vec2(.5)).r*gain; a*=1.-r2*.62;
 a=film(a); float l=dot(a,vec3(.2126,.7152,.0722)); a=mix(vec3(l),a,.90); a=mix(a*vec3(.97,1.,1.04),a*vec3(1.,1.,1.01),smoothstep(.1,.6,l));
 a=mix(a,vec3(l*.7+.16,l*.16,l*.13),hurt*smoothstep(.03,.34,r2)*.85); a*=fade; a+=(h(gl_FragCoord.xy+fract(time)*511.)-.5)*grain*(1.15-l); o=vec4(a,1.); }`;

export function createPost(r, { lean }) {
  const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const cam = new THREE.Camera(), sc = new THREE.Scene(), q = new THREE.Mesh(tri); q.frustumCulled = false; sc.add(q);
  const M = (f, u, defines = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: V, fragmentShader: f, defines, uniforms: { t: { value: null }, px: { value: new THREE.Vector2() }, uLens: U.uLens, uEye: U.uEye, ...Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])) }, depthTest: false, depthWrite: false });
  const down = M(DOWN, { first: 0 }), up = M(UP, { base: null, k: 1 }), eye = M(EYE, { was: null, dt: .016, cut: 1 }), last = M(LAST, { glow: null, eye: null, was: new THREE.Matrix4(), now: new THREE.Matrix4(), wheel: new THREE.Vector2(), time: 0, shut: .5, grain: .035, bloom: .05, fade: 1, hurt: 0, sharp: .10, soft: 0, gain: 1, asp: 1.78 }, { TAPS: lean ? 6 : 10 });
  const T = (w, h, s = 0, z = false, f = THREE.LinearFilter) => new THREE.WebGLRenderTarget(Math.max(1, w), Math.max(1, h), { type: THREE.HalfFloatType, format: THREE.RGBAFormat, samples: s, depthBuffer: z, stencilBuffer: false, generateMipmaps: false, minFilter: f, magFilter: f });
  let W = 0, H = 0, main, D = [], X = [], A = T(1, 1, 0, false, THREE.NearestFilter), B = T(1, 1, 0, false, THREE.NearestFilter), cut = 1; const free = () => { main?.dispose(); for (const x of [...D, ...X]) x?.dispose(); D = []; X = []; }, before = new THREE.Matrix4();
  const run = (m, src, to) => { m.uniforms.t.value = src.texture; m.uniforms.px.value.set(1 / src.width, 1 / src.height); q.material = m; r.setRenderTarget(to); r.render(sc, cam); };
  return {
    u: last.uniforms, get size() { return [W, H]; }, get target() { return main; }, cut() { cut = 1; }, jump() { before.copy(U.uView.value); },
    resize(w, h, s) { if (main && w === W && h === H && main.samples === s) return; free(); W = w; H = h; main = T(w, h, s, true); let a = w >> 1, b = h >> 1; const n = lean ? 4 : 6; for (let i = 0; i < n && Math.min(a, b) > 6; i++, a >>= 1, b >>= 1) { D.push(T(a, b)); X.push(i < n - 1 ? T(a, b) : null); } last.uniforms.asp.value = w / h; },
    draw(scene, camera, dt, over, to = null) {
      // the bicycle comes first, in the nearest slice of depth: nothing behind it is worked out at all
      const gl = r.getContext(); r.setRenderTarget(main); r.clear(); r.autoClear = false; if (over) { gl.depthRange(0, .02); over(); } gl.depthRange(.02, 1); r.render(scene, camera); gl.depthRange(0, 1); r.autoClear = true;
      down.uniforms.first.value = 1; run(down, main, D[0]); down.uniforms.first.value = 0; for (let i = 1; i < D.length; i++) run(down, D[i - 1], D[i]);
      let g = D[D.length - 1]; for (let i = D.length - 2; i >= 0; i--) { up.uniforms.base.value = D[i].texture; up.uniforms.k.value = .9; run(up, g, X[i]); g = X[i]; }
      const e = eye.uniforms; e.was.value = A.texture; e.dt.value = dt; e.cut.value = cut; run(eye, main, B); [A, B] = [B, A];
      const u = last.uniforms; if (cut) before.copy(U.uView.value); cut = 0; u.was.value.copy(before); u.now.value.copy(U.uView.value).invert(); u.glow.value = g.texture; u.eye.value = A.texture; u.time.value += dt; run(last, main, to); before.copy(U.uView.value);
    }, free,
  };
}
