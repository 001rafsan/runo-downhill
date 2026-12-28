// The list of the best times, kept by the RUNO server. Without it the game simply plays on.
import { connect, send, on, net } from '../net.js'; import { P, save } from './prefs.js';
const CH = ['cat', 'gecko', 'shark', 'panda', 'bunny', 'dragon', 'monster']; let waits = [], best = null, sentR = null;
if (!P.name) { try { P.name = JSON.parse(localStorage.getItem('runo-downhill') || '{}').name || ''; if (P.name === 'তুমি') P.name = ''; } catch { /* none */ } if (!P.name) P.name = 'আরোহী ' + String(100 + Math.floor(Math.random() * 900)).replace(/\d/g, d => '০১২৩৪৫৬৭৮৯'[d]); save(); }
export const online = {
  get name() { return P.name; }, leader: null, onLeader: null, onRank: null,
  open() { connect(() => ({ name: P.name, char: CH[P.name.length % CH.length] })); on('dhTop', m => { best = m; online.leader = m.list[0] || null; online.onLeader?.(); const w = waits; waits = []; w.forEach(f => f(m)); }); on('dhRank', m => { online.onRank?.(m.rank); send({ t: 'dhTop' }); }); on('me', () => { send({ t: 'dhTop' }); if (sentR) { send(sentR); sentR = null; } }); },
  top(f) { if (send({ t: 'dhTop' })) { waits.push(f); setTimeout(() => { if (waits.includes(f)) { waits = waits.filter(x => x !== f); f(best); } }, 5000); } else f(best); },
  rename(n) { n = n.trim().slice(0, 14); if (!n) return; P.name = n; save(); send({ t: 'profile', name: n, char: net.me?.char || 'cat' }); },
  begin() { send({ t: 'dhGo' }); }, finish(r) { const m = { t: 'dhEnd', ...r }; if (!send(m)) sentR = m; },
};
