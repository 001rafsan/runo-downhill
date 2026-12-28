// Keys, thumbs and gamepad, all turned into the same few wishes.
import { P, isTouch } from './prefs.js';
export function createInput(ui, on) {
  const K = {}, once = {}, T = { x: 0, b: 0, f: 0 }; let active = false, was = []; const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  addEventListener('keydown', e => { if (e.target.closest?.('input,select')) return; const c = e.code; if (!active) { on.key(c, e); return; } if (e.ctrlKey || e.metaKey || e.altKey) { if (e.ctrlKey && /^Key[WASD]$/.test(c)) e.preventDefault(); else return; } if (/^(Space|Tab|Slash|Arrow)/.test(c)) e.preventDefault(); if (e.repeat) return; K[c] = true; if (c === 'Space') once.hop = performance.now(); on.key(c, e); });
  addEventListener('keyup', e => { K[e.code] = false; }); addEventListener('blur', () => { for (const k in K) K[k] = false; }); addEventListener('contextmenu', e => { if (!e.target.closest?.('input')) e.preventDefault(); });
  // ---- the left thumb slides a small handlebar, the right one has the buttons
  if (isTouch) {
    const bar = ui.bar, zone = ui.zone; let id = null, x0 = 0; const reach = () => clamp(innerWidth * .085, 46, 92), put = () => { bar.style.setProperty('--x', T.x.toFixed(3)); };
    zone.addEventListener('touchstart', e => { e.preventDefault(); if (id !== null) return; const t = e.changedTouches[0]; id = t.identifier; x0 = t.clientX; bar.classList.add('on'); bar.style.left = clamp(t.clientX, 90, innerWidth * .5) + 'px'; T.x = 0; put(); }, { passive: false });
    zone.addEventListener('touchmove', e => { e.preventDefault(); for (const t of e.changedTouches) if (t.identifier === id) { const r = reach(); let d = (t.clientX - x0) / r; if (d > 1.15) { x0 = t.clientX - r * 1.15; d = 1.15; } if (d < -1.15) { x0 = t.clientX + r * 1.15; d = -1.15; } T.x = clamp(d, -1, 1); put(); } }, { passive: false });
    const end = e => { for (const t of e.changedTouches) if (t.identifier === id) { id = null; T.x = 0; bar.classList.remove('on'); bar.style.left = ''; put(); } }; zone.addEventListener('touchend', end); zone.addEventListener('touchcancel', end);
    for (const k in ui.tb) { const b = ui.tb[k]; b.addEventListener('touchstart', e => { e.preventDefault(); b.classList.add('on'); if (k === 'brake') T.b = 1; else if (k === 'front') T.f = 1; else if (k === 'hop') once.hop = performance.now(); else on.key('Escape', e); }, { passive: false }); const up = () => { b.classList.remove('on'); if (k === 'brake') T.b = 0; if (k === 'front') T.f = 0; }; b.addEventListener('touchend', up); b.addEventListener('touchcancel', up); }
  }
  const clear = () => { for (const k in K) K[k] = false; for (const k in once) delete once[k]; T.x = T.b = T.f = 0; };
  let hand = 0; return { clear, get active() { return active; }, set active(v) { active = v; clear(); hand = 0; },
    // the wishes of this moment: x to the left is plus; a key turns the bar step by step, a thumb at once
    read(dt) {
      const d = (...k) => k.some(q => K[q]) ? 1 : 0, sp = .6 + P.steer / 50 * .8; let want = d('ArrowLeft', 'KeyA') - d('ArrowRight', 'KeyD'); hand += clamp(want - hand, -dt * 7 * sp, dt * 7 * sp); if (want && Math.sign(want) !== Math.sign(hand)) hand += want * dt * 9; let x = hand; if (T.x) x = -Math.sign(T.x) * Math.abs(T.x) ** 1.25 * Math.min(1.15, .72 + P.steer / 180);
      const q = { x, up: isTouch ? (T.b || T.f ? 0 : 1) : d('ArrowUp', 'KeyW'), b: Math.max(d('ArrowDown', 'KeyS'), T.b), f: Math.max(d('ShiftLeft', 'ShiftRight'), T.f), hop: !!once.hop && performance.now() - once.hop < 170 }; if (once.hop) { if (q.hop || performance.now() - once.hop > 170) delete once.hop; }
      const g = navigator.getGamepads && [...navigator.getGamepads()].find(p => p?.connected); if (g) { const a = g.axes[0] || 0; if (Math.abs(a) > .1) q.x = -Math.sign(a) * ((Math.abs(a) - .1) / .9) ** 1.35; const b = i => g.buttons[i]?.value || 0; q.b = Math.max(q.b, b(6)); q.f = Math.max(q.f, b(4)); q.up = Math.max(q.up, b(7)); const B = g.buttons.map(p => p.pressed); if (B[0] && !was[0]) q.hop = true; if (B[9] && !was[9]) on.key('Escape'); if (B[3] && !was[3]) on.key('KeyR'); was = B; } return q; },
  };
}
