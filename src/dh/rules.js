// Medals, and what a true run can look like. The server uses this file as well.
export const PAR = [43, 48, 55], SPLITS = 3;
export const medal = t => t < PAR[0] ? 'gold' : t < PAR[1] ? 'silver' : t < PAR[2] ? 'bronze' : '';
const n = (v, a, b) => typeof v === 'number' && Number.isFinite(v) && v >= a && v <= b;
// nobody gets down in less than 36 seconds or faster than 95 km/h; the parts of the course take their time as well
export const honest = r => !!r && n(r.time, 36, 600) && ['one', 'two'].includes(r.brakes) && n(r.top, 8, 26.5) && n(r.falls, 0, 60) && Number.isInteger(r.falls) && Array.isArray(r.splits) && r.splits.length === SPLITS && r.splits.every((v, i) => n(v, [9.5, 18, 27][i], r.time - [22, 12, 6][i]) && (!i || v > r.splits[i - 1] + 5)) && r.time > r.splits[2] + 6;
