// Shader text shared by the town, the crowd, the bicycle and the paper scraps.
// The lens is bent while the points are placed, not afterwards: the middle of the picture stays sharp however wide the view is.
import { Vector2, Vector3, Vector4, Color, Matrix4, DepthTexture, LessEqualCompare, FloatType } from 'three';
const blank = new DepthTexture(1, 1, FloatType); blank.compareFunction = LessEqualCompare; blank.needsUpdate = true; // stands in for the shadow picture until the real one exists
export const U = {
  uTime: { value: 0 }, uSun: { value: new Vector3(0, 1, 0) }, uSunCol: { value: new Color(6.37, 5.92, 5.22) }, uEye: { value: new Vector3() }, uView: { value: new Matrix4() },
  uLens: { value: new Vector4(1, 1, .6, 1.5) }, uClip: { value: new Vector2(.06, 2600) }, uSky: { value: null }, uNoise: { value: null },
  uShade: { value: blank }, uShadeM: { value: new Matrix4() }, uShadeOn: { value: 0 }, uShadeAt: { value: new Vector4() },
};
export const LENS = `uniform mat4 uView; uniform vec4 uLens; uniform vec2 uClip;
// what lies behind one's back has no place in the picture: a face with such a corner is left out as a whole
vec4 lens(vec3 P){ vec3 p=(uView*vec4(P,1.)).xyz; float q=length(p.xy),d=length(p),an=atan(q,-p.z),r=tan(min(an*uLens.z,uLens.w)); if(an*uLens.z>uLens.w-.02&&d>1.2) return vec4(0./0.*vec3(1.),1.); vec2 n=(q>1e-7?p.xy/q:vec2(0.))*r*uLens.xy; return vec4(n*d,(d*(uClip.y+uClip.x)-2.*uClip.x*uClip.y)/(uClip.y-uClip.x),d); }
`;
// from a point of the picture (-1..1) back to a direction, seen from the camera
export const RAY = `vec3 ray(vec2 n){ vec2 e=n/uLens.xy; float r=length(e),t=atan(r)/uLens.z; return vec3(r>1e-7?e/r*sin(t):vec2(0.),-cos(t)); }
`;
export const HEAD = `precision highp float; precision highp int; precision highp sampler2DArray;
uniform float uTime,uShadeOn; uniform vec3 uSun,uSunCol,uEye; uniform vec4 uShadeAt; uniform sampler2D uSky,uNoise; uniform highp sampler2DShadow uShade; uniform mat4 uShadeM;
#define sat(x) clamp(x,0.,1.)
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 skyAt(vec3 d,float lod){ vec2 uv=vec2(atan(d.z,d.x)/6.28318530718+.5,asin(clamp(d.y,.004,1.))/1.57079632679); vec3 c=textureLod(uSky,uv,lod).rgb; return c*c*vec3(14.6,15.2,16.2); }
// sea air: thin near by, pale blue in the distance
vec4 air(vec3 d,float L){ float s=sat(dot(d,uSun)); return vec4(vec3(.62,.76,.92)*1.25+vec3(1.,.86,.66)*(pow(s,8.)*1.2),1.-exp(-max(L-14.,0.)*.00092)); }
float ggx(float nh,float a){ float a2=a*a,d=nh*nh*(a2-1.)+1.; return a2/(3.1416*d*d); }
float shaded(vec3 P){ if(uShadeOn<.5||dot(P-uShadeAt.xyz,P-uShadeAt.xyz)>uShadeAt.w) return 1.; vec4 q=uShadeM*vec4(P,1.); vec3 c=q.xyz*.5+.5; if(any(lessThan(c,vec3(.004)))||any(greaterThan(c,vec3(.996)))) return 1.; const float e=1./1024.; c.z-=.0016; float r=0.; r+=texture(uShade,c+vec3(e*.7,e*.3,0)); r+=texture(uShade,c+vec3(-e*.7,-e*.3,0)); r+=texture(uShade,c+vec3(-e*.3,e*.7,0)); r+=texture(uShade,c+vec3(e*.3,-e*.7,0)); r+=texture(uShade,c+vec3(e*1.7,-e*1.5,0)); r+=texture(uShade,c+vec3(-e*1.6,e*1.8,0)); return r/6.; }
`;
