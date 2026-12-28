// What the player chose, and what they have done; kept on this device only.
const KEY = 'runo-downhill-goli', hasDom = typeof window !== 'undefined', touch = hasDom && (matchMedia('(pointer: coarse)').matches || /android|iphone|ipad/i.test(navigator.userAgent));
export const DEF = { brakes: 'one', help: true, sound: 80, music: 35, gfx: 'auto', cap: 0, shake: true, wide: 50, steer: 50, live: true, name: '' };
let s = {}; try { s = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { /* first visit or private window */ }
export const P = { ...DEF, ...s.set }, past = Array.isArray(s.past) ? s.past : [], best = { one: null, two: null, ...s.best }, isTouch = touch;
export const save = () => { try { localStorage.setItem(KEY, JSON.stringify({ set: P, past: past.slice(0, 40), best })); } catch { /* not remembered */ } };
export const reset = () => { const n = P.name; Object.assign(P, DEF, { name: n }); save(); };
// r: { t, brakes, splits, line, top, falls, air }; the best run keeps its times along the way
export const remember = r => { const { line, ...row } = r; past.unshift({ ...row, at: Date.now() }); past.length = Math.min(40, past.length); const old = best[r.brakes], rec = !old || r.t < old.t; if (rec) best[r.brakes] = { t: r.t, splits: r.splits, line: line.map(v => +v.toFixed(2)) }; save(); return { rec, old: old?.t }; };
const small = () => { try { const g = document.createElement('canvas').getContext('webgl2'), e = g.getExtension('WEBGL_debug_renderer_info'), n = e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''; g.getExtension('WEBGL_lose_context')?.loseContext(); return /intel|uhd|iris|radeon\(tm\) graphics|vega \d+ graphics|apple (m\d|gpu)$|swiftshader|llvmpipe|basic render/i.test(n) && !/arc\(tm\) [ab]\d/i.test(n); } catch { return true; } };
// how strong the machine looks before anything was measured
let weak; export const guess = () => { if (P.gfx !== 'auto') return P.gfx; const m = navigator.deviceMemory || 8, c = navigator.hardwareConcurrency || 4; if (touch) return m <= 3 || c <= 4 ? 'light' : 'mid'; weak ??= small(); return m <= 2 || c <= 2 || weak ? 'mid' : 'high'; };
