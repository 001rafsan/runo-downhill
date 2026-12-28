// Goli Downhill: the menu stands over the live start house; the rider is already there and waits.
import * as THREE from 'three';
import './style.css';
import { openTown, buildTown } from './world.js'; import { openPeople, buildPeople } from './people.js'; import { openRide, buildRide } from './bike.js'; import { createPost } from './post.js'; import { createShade } from './shade.js'; import { createEyes, EYE } from './eyes.js'; import { openWay } from './way.js'; import { Ride, pilot } from './ride.js'; import { createFx } from './fx.js'; import { U, LENS } from './glsl.js'; import { sound, score } from './audio.js'; import { createUi } from './ui.js'; import { createInput } from './input.js'; import { P, best, remember, guess, isTouch } from './prefs.js'; import { T, num, clock, gap } from './words.js'; import { online } from './online.js'; import { at as file } from './path.js';
{ const q = new URLSearchParams(location.search).get('room'), old = /\/(room|join|play)\/?$/.exec(location.pathname); if (q) location.replace(import.meta.env.BASE_URL + 'classic.html?room=' + encodeURIComponent(q)); else if (old && old[1] !== 'play') location.replace(import.meta.env.BASE_URL + 'classic.html#/' + old[1]); } // rooms belong to the older mode
const R = Math.random, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), smooth = t => t * t * (3 - 2 * t), canvas = document.getElementById('c'), root = document.getElementById('ui'), STEP = 4;
let gfx = guess(); const lean = gfx === 'light'; let G = null, r, mode = 'menu', loaded = 0, wantStart = false, run = null; if (isTouch) root.classList.add('thumb');

const ui = createUi(root, { click() { sound.start(); sound.play('ui', { v: .5 }); if (mode === 'menu') sound.still(); }, waiting: () => wantStart && !G, start: again => begin(again), classic: () => { location.href = import.meta.env.BASE_URL + 'classic.html'; }, resume: () => resume(), quit: () => quit(), name: () => online.name, rename: n => online.rename(n), top: f => online.top(f), full, pref });
const input = createInput(ui, { key });
ui.hero.src = file(innerWidth * devicePixelRatio > 1400 ? 'hero.avif' : 'hero_s.avif'); ui.show('home');

function pref(k) { sound.volume({ fx: P.sound / 100, music: P.music / 100 }); if (k === 'gfx' && G) { gfx = guess(); quality(true); } if (k === 'brakes') { ui.marks(); if (G && mode !== 'pause') G.ride.two = P.brakes === 'two'; } if (G) { G.ride.help = P.help ? 1 : 0; if (k === 'wide') { lens(); if (mode === 'pause') draw(.001); } } }
sound.volume({ fx: P.sound / 100, music: P.music / 100 });
async function full() { try { if (document.fullscreenElement) await document.exitFullscreen(); else { await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); await screen.orientation?.lock?.('landscape').catch(() => {}); } } catch { /* not allowed here */ } }
function key(c, e) { if (c === 'KeyF' && !e?.ctrlKey) return void full(); const riding = ['gate', 'ride', 'down'].includes(mode); if (c === 'Escape' || c === 'KeyP') { if (riding) return pause(); if (mode === 'pause' && ui.at === 'pause') return resume(); } if (c === 'KeyR' && (riding || (mode === 'end' && ui.at === 'end'))) return begin(true); if (c === 'Enter' && (!e || e.target === document.body)) { if (ui.at === 'home') begin(); else if (ui.at === 'end') begin(true); } }

// ---- getting everything ready while the menu is already there
const says = {}, tell = (k, v) => { says[k] = v; loaded = (says.town || 0) * .70 + (says.ppl || 0) * .12 + (says.ride || 0) * .04 + (says.make || 0) * .14; ui.ready(Math.min(loaded, G ? 1 : .99)); };
const breathe = () => new Promise(q => { const c = new MessageChannel(); c.port1.onmessage = q; c.port2.postMessage(0); });
async function load() {
  try { r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false }); } catch { ui.show('gl'); return; } r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.info.autoReset = false; r.setPixelRatio(1);
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); if (mode !== 'menu') location.reload(); });
  sound.prepare(); const [tw, pp, rd] = await Promise.all([openTown(lean, v => tell('town', v)), openPeople(lean, v => tell('ppl', v)), openRide().then(q => { tell('ride', 1); return q; })]);
  await breathe(); const town = buildTown(r, tw); tell('make', .5); await breathe(); const way = openWay(town.way), people = buildPeople(r, pp, town.head.crowd, town.lights); tell('make', .7); await breathe(); const bike = buildRide(rd, town.lights), scene = new THREE.Scene(), fx = createFx(way, town.lights, lean); scene.add(town.group, people.group, fx.group);
  // how many people stand along every metre: that is how loud it gets there
  const dens = new Float32Array(Math.ceil(way.len) + 2); for (const [, , , , , s] of town.head.crowd) for (let i = Math.max(0, Math.floor(s - 26)); i < Math.min(dens.length, s + 27); i++) dens[i] += Math.exp(-(((i - s) / 10) ** 2)); let most = 0; for (const v of dens) most = Math.max(most, v); for (let i = 0; i < dens.length; i++) dens[i] = clamp(dens[i] / most * 1.6) ** .7;
  const post = createPost(r, { lean }), shade = createShade(r, lean ? 512 : 1024), eyes = createEyes(way), ride = new Ride(way, { two: P.brakes === 'two', help: P.help ? 1 : 0 });
  const g = { r, town, way, people, bike, scene, post, shade, eyes, ride, fx, dens, crowd: s => dens[clamp(Math.round(s), 0, dens.length - 1)], out: pilot(way, { skill: .62 }), t: 0, ms: 12, scale: 1, still: 0, look: 0, pitch: 0, dark: 0, darkTo: 0, sway: 0, pedal: 0, n: 0, hurt: 0, U, pilot, EYE, ...import.meta.env.DEV && { THREE, LENS } };
  g.probe = () => draw(.0001); G = g; ui.H.hill(way); quality(true); r.compile(bike.scene, eyes.cam); G.look = 1; for (const s of [70, 190, 372, 560]) { ride.reset(s); view(.016); draw(.016); await breathe(); } ride.reset(way.start); eyes.s.cut = true; post.cut(); view(.016); draw(.016); await breathe(); draw(.016); tell('make', 1); ui.ready(1); root.classList.add('live'); window.dh = g; window.dhState = () => mode; if (wantStart) begin();
}
if (new URLSearchParams(location.search).has('go')) { history.replaceState(null, '', location.pathname); wantStart = true; ui.progress(); }
load().catch(e => { console.error(e); if (!G || mode === 'menu') ui.show('fail'); });

// ---- picture size: chosen by the setting, then by what the machine really manages
function lens() { EYE.fov = 1.57 + (P.wide - 50) * .0052; G.eyes.lens(G.aspect); }
function quality(first) { if (!G) return; const high = gfx === 'high', light = gfx === 'light', dpr = Math.min(devicePixelRatio || 1, high ? 2 : light ? 1.25 : 1.5), cap = high ? 2560 * 1440 : light ? 1000 * 560 : 1600 * 900, w0 = innerWidth, h0 = innerHeight; if (first) { G.scale = 1; G.plain = G.thin = false; } let k = dpr * G.scale; k = Math.min(k, Math.sqrt(cap / (w0 * h0)) * Math.max(.6, G.scale)); const w = Math.max(320, Math.round(w0 * k / 2) * 2), h = Math.max(180, Math.round(h0 * k / 2) * 2); if (canvas.width !== w || canvas.height !== h) r.setSize(w, h, false); const aa = high && !G.plain ? 4 : 0; G.post.resize(w, h, aa); G.post.u.soft.value = aa ? 0 : 1; G.aspect = w0 / h0; G.useShade = !light; if (light) G.shade.off(); G.post.u.sharp.value = G.scale < .9 ? .22 : .10; G.few = light ? .5 : G.thin ? .75 : 1; G.near = light || G.thin ? .5 : high ? 1.3 : 1; G.reach = light ? 6 : 9; lens(); }
addEventListener('resize', () => { quality(); upright(); if (G && mode === 'pause') draw(.001); });
function upright() { const t = isTouch && innerHeight > innerWidth && mode !== 'menu' && mode !== 'end'; ui.turn(t); if (t && ['ride', 'down'].includes(mode)) pause(); }
// too slow: first the soft edges go, then distant people get simpler, only then the picture gets coarser; single hiccups do not count
function measure(ms) { if (mode !== 'ride' || document.hidden || run.t < 1.5) { G.still = 0; return; } G.ms += (Math.min(ms, 45) - G.ms) * .04; if (++G.still < 100 || P.gfx === 'high' || P.cap) return; if (G.ms > 19.5) { if (gfx === 'high' && !G.plain) G.plain = true; else if (!G.thin) G.thin = true; else if (G.scale > .56) G.scale -= .1; else return; } else if (G.ms < 11.5 && G.scale < 1 && G.still > 700) G.scale = Math.min(1, G.scale + .1); else return; G.still = 0; G.ms = 17; quality(); }

// ---- the run
function begin(again) {
  sound.start(); if (isTouch && !document.fullscreenElement) full(); if (!G) { wantStart = true; ui.progress(); return; } wantStart = false; const { ride, way, eyes, fx } = G, cold = again || mode !== 'menu';
  const set = () => { ride.two = P.brakes === 'two'; ride.help = P.help ? 1 : 0; ride.reset(way.start); ride.short = 0; ride.ev.length = 0; fx.stick.close(); fx.paper.clear(); eyes.s.tumble = 0; eyes.s.shake = 0; if (cold) { eyes.s.cut = true; G.post.cut(); G.look = 0; } run = { t: 0, on: false, done: false, splits: [], line: [0], top: 0, falls: 0, air: 0, gate: 0, was: best[P.brakes], w: 0, hint: 0 }; G.gate = cold ? .75 : 0; G.said = 9; G.darkTo = 0; mode = 'gate'; ui.H.update({ t: 0, delta: null, v: 0, s: ride.s, ghost: null }); };
  ui.show(null); ui.play(true); ui.H.count(-1); ui.H.keys(true); ui.rank(0); ui.H.msg(''); input.active = true; sound.hush(false); sound.still(.10); score.set(true); keep(true); online.begin(); if (cold) { mode = 'wait'; G.darkTo = 1; G.then = set; } else set(); upright();
}
function pause() { if (!['gate', 'ride', 'down'].includes(mode)) return; G.back = mode; mode = 'pause'; input.active = false; ui.play(false); ui.show('pause'); score.set(false); sound.still(.03); keep(false); }
function resume() { if (mode !== 'pause') return; ui.show(null); ui.play(true); input.active = true; score.set(true); keep(true); mode = G.back; G.post.cut(); G.ease = .35; upright(); }
function quit() { input.active = false; score.set(false); keep(false); ui.play(false); ui.H.count(-1); ui.show('home'); mode = 'wait'; G.darkTo = 1; G.then = () => { G.ride.reset(G.way.start); G.fx.stick.close(); G.fx.paper.clear(); G.eyes.s.tumble = 0; G.eyes.s.cut = true; G.post.cut(); G.look = 1; G.darkTo = 0; mode = 'menu'; run = null; sound.still(); ui.turn(false); }; }
online.onRank = n => ui.rank(n); online.open();
document.addEventListener('visibilitychange', () => { if (document.hidden) { pause(); sound.hush(true); } else sound.hush(false); });
let wake = null; async function keep(on) { try { if (on && !wake) wake = await navigator.wakeLock?.request('screen'); else if (!on && wake) { const w = wake; wake = null; await w.release(); } } catch { wake = null; } }

// where the best run was at this moment, and when it was here
const bestAt = s => { const l = run.was?.line, i = (s - S0()) / STEP; if (!l || i < 0 || i >= l.length - 1) return null; return l[i | 0] + (l[(i | 0) + 1] - l[i | 0]) * (i % 1); }, S0 = () => G.fx.stick.s - .9, bestWhere = t => { const l = run.was?.line; if (!l) return null; while (run.w < l.length - 2 && l[run.w + 1] < t) run.w++; const a = l[run.w], b = l[run.w + 1]; return S0() + STEP * (run.w + clamp((t - a) / Math.max(.01, b - a))); };
function tally(s0, s1, dt) {
  const { way, fx, ride } = G, part = q => clamp((q - s0) / Math.max(1e-5, s1 - s0)), z = S0(); if (run.done) return;
  if (!run.on) { if (s1 >= z) { run.on = true; run.t = dt * (1 - part(z)); sound.play('gate', { v: .55 }); } return; }
  const t0 = run.t; run.t += dt; while (z + STEP * run.line.length <= s1) run.line.push(t0 + dt * part(z + STEP * run.line.length));
  const g = way.gates[run.gate]; if (g !== undefined && s1 >= g) { const t = t0 + dt * part(g); run.splits.push(t); const w = run.was?.splits?.[run.gate]; run.gate++; const d = w === undefined || !P.live ? null : t - w; ui.H.msg(clock(t), d === null ? `${T('split')} ${num(run.gate)}` : gap(d), 2100, d === null ? '' : d < 0 ? 'up' : 'down'); sound.play(d === null || d < 0 ? 'good' : 'bad', { v: .45 }); }
  if (s1 >= way.finish - 15 && !run.paper) { run.paper = true; fx.paper.fire(way, ride.s); sound.play('pop', { v: .7, pan: -.5 }); sound.play('pop', { v: .7, pan: .5, when: .12 }); }
  if (s1 >= way.finish) { run.t = t0 + dt * part(way.finish); finish(); }
}
function finish() {
  const { t } = run; run.done = true; const old = run.was, res = { t, brakes: P.brakes, splits: run.splits.map(v => +v.toFixed(3)), line: [...run.line, t], top: +run.top.toFixed(2), falls: run.falls, air: +run.air.toFixed(2) }, { rec } = remember(res); online.finish({ time: +t.toFixed(3), brakes: P.brakes, top: res.top, falls: run.falls, splits: res.splits });
  run.res = { ...res, old: old?.t, was: old?.splits, rec: rec && !!old }; ui.H.update({ t, delta: null, v: G.ride.v, s: G.way.finish, ghost: null }); ui.H.msg(clock(t), old && P.live ? gap(t - old.t) : T('finish'), 2600, old && P.live ? t < old.t ? 'up' : 'down' : 'hot'); for (let i = 0; i < 4; i++) sound.play('cheer', { v: .55, pan: i % 2 ? .5 : -.5, when: i * .22 }); sound.play('cow', { v: .35, pan: .6 }); sound.play('horn', { v: .22, pan: -.7, when: .5 }); sound.play('win', { v: .5, when: .25 }); score.set(false); input.active = false; mode = 'out'; run.after = 0;
}
// what happened in this step becomes light, sound and words
function events() {
  const { ride: q, eyes, way, fx } = G; for (const e of q.ev.splice(0)) switch (e.k) {
    case 'crash': { mode = 'down'; run.falls++; G.down = 0; eyes.s.tumble = 1e-3; eyes.s.side = q.d ? Math.sign(q.d) : R() < .5 ? 1 : -1; eyes.s.shake = 1.6; sound.play('crash', { v: .9 }); sound.play('cheer', { v: G.crowd(q.s) * .3, rate: .7, when: .12 }); ui.H.msg(T('f' + e.why), '', 1500, 'bad'); const a = way.at(q.s + .7, q.d, .3); for (let i = 0; i < 9; i++) fx.puff(a.x, a.y, a.z, (R() - .5) * 3, R() * 1.4, (R() - .5) * 3, .7 + R() * .7); if (isTouch) navigator.vibrate?.([40, 30, 70]); break; }
    case 'thud': sound.play('thud', { v: clamp(e.v * .22, .1, .9), pan: -e.side * .5 }); eyes.s.shake = Math.max(eyes.s.shake, e.v * .22); if (isTouch) navigator.vibrate?.(20); break; case 'scrape': sound.play('scrape', { v: .3, pan: -e.side * .6 }); break;
    case 'land': { sound.play('land', { v: clamp(e.v * .075, .12, .95) }); eyes.s.shake = Math.max(eyes.s.shake, e.v * .11); run.air = Math.max(run.air, e.t); if (e.t > .5) { sound.play('cheer', { v: .25 + G.crowd(q.s) * .5, pan: (R() - .5) }); const a = way.at(q.s + .8, q.d, .08); for (let i = 0; i < 6; i++) fx.puff(a.x + (R() - .5) * .6, a.y, a.z + (R() - .5) * .6, (R() - .5) * 2.4, R() * .5, (R() - .5) * 2.4, .4 + R() * .4); } if (e.t > .95) ui.H.msg(`${num(e.t.toFixed(1))} ${T('sec')}`, T('airt'), 1300, 'hot'); if (isTouch && e.v > 4) navigator.vibrate?.(26); break; }
    case 'hop': sound.play('hop', { v: .5 }); break; case 'lift': if (q.v > 8) sound.play('whoosh', { v: .4 }); break; case 'step': sound.play('rock', { v: clamp(e.v * .055, .1, .62), pan: (R() - .5) * .3 }); eyes.s.shake = Math.max(eyes.s.shake, .16 + e.v * .014); break;
  }
}

// ---- one moment
function view(dt) { const still = mode === 'menu' || mode === 'gate' || (mode === 'wait' && G.ride.v < .1), panel = ui.at && ui.at !== 'pause'; const to = panel && innerWidth > innerHeight ? 1 : 0; if (mode !== 'wait') G.look += (to - G.look) * Math.min(1, dt * (to ? 2.2 : 3.4)); const k = smooth(clamp(G.look)); G.at = G.eyes.tick(G.ride, dt, { t: G.t, still, calm: !P.shake, look: k * .62, pitch: k * .05 - clamp(G.aspect - 1.78, 0, .5) * .22 }); G.eyes.lens(G.aspect); }
function draw(dt) {
  const { ride: q, eyes, town, people, bike, scene, post, shade, at } = G; U.uTime.value = G.t; const hype = mode === 'out' || mode === 'end' ? 1 : mode === 'menu' ? .02 : .8;
  town.look(U.uEye.value, eyes.fwd, eyes.half, q.s, G.reach); people.tick(U.uEye.value, eyes.fwd, eyes.half, q.s, hype, G.few, G.near, town.known); const air = q.air ? 1 : 0; G.up = (G.up || 0) + (air - (G.up || 0)) * Math.min(1, dt * 7);
  bike.light(at.x, at.y, at.z, q.s, q.d, at.h, G.way.half(q.s), G.up); const st = Math.sin(G.sway) * G.pedal, br = Math.sin(G.t * 1.5); bike.pose(eyes.root, { dive: q.dive, turn: clamp(q.sx * .10 + (q.v < 6 ? q.w * .22 : 0), -.35, .35) + st * .035, front: q.front, rear: q.rear, spin: q.spin, v: q.v, bx: q.lean * -.05 + st * .05, by: -clamp(q.dive - .3) * .07 + G.up * .02 + (q.v < .1 ? br * .004 : 0), bz: G.up * .03, wide: clamp(q.dive) * .35 });
  r.info.reset(); if (G.useShade) shade.draw(bike.dark, at.x, q.y, at.z); post.draw(scene, eyes.cam, dt, () => r.render(bike.scene, eyes.cam));
}
function stepRide(dt) {
  const { ride: q, way } = G, w = input.read(dt), s0 = q.s; if (q.s < way.start + 6.5) { w.up = 1; w.b = w.f = 0; } q.step(dt, w); run.top = Math.max(run.top, q.v); G.w = w; tally(s0, q.s, dt); events();
  if (mode !== 'ride') return; const d = run.on && P.live ? bestAt(q.s) : null; ui.H.update({ t: run.t, delta: d === null ? null : run.t - d, v: q.v, s: q.s, ghost: run.on && P.live ? bestWhere(run.t) : null }); if (!run.hint && q.s > way.ramp - 44 && q.s < way.ramp && !best[P.brakes]) { run.hint = 1; ui.H.msg(T('jumpgo'), '', 1900, 'hot'); }
}
let lastT = 0, acc = 0, shout = 1, breath = 3; function frame(now) {
  requestAnimationFrame(frame); if (G?.stop) return; if (!G || document.hidden || mode === 'pause') { lastT = now; return; } const raw = now - lastT; if ((mode === 'menu' || mode === 'end') && raw < 31) return; if (P.cap) { acc += now - (G.seen || now); G.seen = now; if (acc < 1000 / P.cap - 1.5) return; acc %= 1000 / P.cap; } lastT = now; let dt = Math.min(.05, raw / 1000); if (G.ease > 0) { G.ease -= dt; dt *= .4; } G.t += dt; G.n++;
  const { ride: q, way, fx, eyes } = G; G.w = null;
  if (mode === 'wait') { if (G.dark >= .99) { G.then?.(); G.then = null; } }
  else if (mode === 'gate') { G.gate += dt; const k = G.gate < 1.5 ? 4 : G.gate < 2.25 ? 3 : G.gate < 3 ? 2 : G.gate < 3.75 ? 1 : 0; if (k !== G.said) { G.said = k; if (k === 4) { if (G.gate < 1) ui.H.msg(T('ready'), '', 1100); sound.play('breath', { v: .22 }); } else { ui.H.count(k); sound.play(k ? 'beep' : 'goB', { v: k ? .4 : .5 }); } if (!k) { mode = 'ride'; q.live = true; setTimeout(() => ui.H.count(-1), 750); setTimeout(() => ui.H.keys(false), 6500); sound.play('clip', { v: .4 }); sound.play('cheer', { v: .25, when: .3 }); } } input.read(dt); }
  else if (mode === 'ride') stepRide(dt);
  else if (mode === 'down') { G.down += dt; if (run.on) run.t += dt; q.v *= Math.exp(-dt * 5); if (q.s < way.lip - 1 || q.s > way.touch) q.s = Math.min(q.s + q.v * dt, way.len - 2); ui.H.update({ t: run.t, delta: null, v: q.v, s: q.s, ghost: run.on && P.live ? bestWhere(run.t) : null }); if (G.down > 1.0) G.darkTo = 1; if (G.down > 1.0 && G.dark >= .99) { q.again(); input.clear(); eyes.s.tumble = 0; eyes.s.shake = 0; eyes.s.cut = true; G.post.cut(); G.darkTo = 0; mode = 'ride'; } }
  else if (mode === 'out') { run.after += dt; const w = G.out(q), end = way.len - 9, most = Math.sqrt(Math.max(0, 2 * 1.9 * (end - q.s))); w.up = q.v < 2.6 && end - q.s > 3 ? 1 : 0; w.b = q.v > Math.min(most, 9.5) ? .55 : 0; w.hop = false; if (q.s < end - .1) q.step(dt, w); else q.v = 0; for (const e of q.ev.splice(0)) if (e.k === 'crash') { q.down = 0; q.v = 2; } G.w = w; if (run.after > 2.7 && !ui.at) { ui.play(false); ui.show('end', run.res); } if (run.after > 3 && (q.v < .15 || q.s >= end - .1)) { q.v = 0; mode = 'end'; keep(false); } }
  G.dark += clamp(G.darkTo - G.dark, -dt * 3.2, dt * 4.5); if (G.darkSeen !== G.dark) { G.darkSeen = G.dark; ui.dark(G.dark); }
  // legs: standing up on the pedals out of the gate and whenever it is slow
  const push = G.w && G.w.up && !q.air && q.v > .15 && q.v < 9.5 && mode !== 'menu' ? 1 : 0; G.pedal += (push - G.pedal) * Math.min(1, dt * 5); G.sway += dt * (3.2 + q.v * .75); fx.stick.tick(dt, q.s + .9, q.v); const skid = Math.max(q.lock > .75 ? 1 : 0, q.slip); if (skid > .5 && !q.air && G.n % 4 === 0) { const a = way.at(q.s + .75, q.d, .05); fx.puff(a.x, a.y, a.z, (R() - .5), .3, (R() - .5), .3); }
  measure(raw); view(dt); draw(dt);
  // what one hears
  if (['ride', 'down', 'out'].includes(mode)) { const p = G.crowd(q.s + 4); sound.ride({ on: mode !== 'down', v: q.v, air: q.air > 0, floor: way.floorAt(q.s), brake: Math.max(q.front, q.rear), skid, pedal: push || (G.w?.up && q.v < 11), people: p }); score.heat(clamp((q.v - 5) / 12)); if ((shout -= dt) < 0) { shout = .35 + R() * 1.3; if (p > .22 && R() < p + .2) sound.play(R() < .62 ? 'cheer' : R() < .7 ? 'cow' : R() < .5 ? 'whistle' : 'horn', { v: (.12 + R() * .3) * p, pan: R() * 1.6 - .8, wob: .25 }); } if ((breath -= dt) < 0) { breath = 2 + R() * 1.4; if (!q.air) sound.play('breath', { v: .12 + clamp(q.v / 40) * .3 }); } } else if (mode === 'end' && G.n % 20 === 0) sound.still(.18);
}
requestAnimationFrame(frame);

// ---- the page as an app: works without a net after the first visit; a newer push is taken between runs
if ('serviceWorker' in navigator && import.meta.env.PROD) navigator.serviceWorker.register(import.meta.env.BASE_URL + 'sw.js').then(() => navigator.serviceWorker.ready).then(r => { const tell = () => G ? r.active?.postMessage({ cache: performance.getEntriesByType('resource').map(e => e.name) }) : setTimeout(tell, 2000); tell(); }).catch(() => {});
if (import.meta.env.PROD) { const look = async () => { if (mode !== 'menu' || document.hidden || wantStart || ui.at !== 'home') return; try { const v = await (await fetch(import.meta.env.BASE_URL + 'version.json', { cache: 'no-store' })).json(); if (v.b && v.b !== __BUILD__ && mode === 'menu') { if (sessionStorage.getItem('runo-seen') === v.b) return; sessionStorage.setItem('runo-seen', v.b); location.reload(); } } catch { /* offline */ } }; setTimeout(look, 4000); setInterval(look, 60_000); }
