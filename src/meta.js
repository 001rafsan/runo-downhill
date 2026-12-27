// What the menu, the rules page and the cards of RUNO Downhill say and look like
const BIG = { D: 'DROP', S: 'STAIRS', J: 'JUMP', B: 'BRAKE' }, SUB = { D: 'ঢাল', S: 'সিঁড়ি', J: 'লাফ', B: 'ব্রেক' };
// the three hills; action.js knows which place runs each one
export const WORLDS = [
  { n: 5, label: 'সূর্যাস্তের শহর', ride: 'সিঁড়ি থেকে ঘাট', title: 'SCALA', en: 'Old Harbour', chip: 'পাথরের গলি, সিঁড়ি আর নিচে সোনালি হ্রদ', light: ['#ff9a3a', '#7a4ad0'], facts: [['পথ', '১.৯ কিমি, ১৫৮ মিটার নিচে'], ['সিঁড়ি', '৬ সারি, ২টা ভাঙা পথ'], ['আলো', 'বিকেল থেকে সন্ধ্যা']] },
  { n: 6, label: 'লণ্ঠন পাহাড়', ride: 'লাল তোরণের সিঁড়ি', title: 'TOGE', en: 'Lantern Hill', chip: 'চেরি ফুল, লাল তোরণ আর লণ্ঠনের গ্রাম', light: ['#ff7aa8', '#3f8fd0'], facts: [['পথ', '১.৮ কিমি, ১৬০ মিটার নিচে'], ['সিঁড়ি', '৬ সারি, ২টা ভাঙা পথ'], ['আলো', 'দুপুর থেকে রাত']] },
  { n: 7, label: 'মেঘ-পাহাড়', ride: 'বৃষ্টির লাল মাটি', title: 'MEGH', en: 'Monsoon Trail', chip: 'ঝুম বৃষ্টি, কাদা আর নদীর লোহার সেতু', light: ['#1f8a5a', '#c98a1a'], facts: [['পথ', '১.৮ কিমি, ১৫৪ মিটার নিচে'], ['সিঁড়ি', '৪ সারি, ২টা ভাঙা পথ'], ['মাটি', 'ভেজা, পিছল']] },
];
const look = level => Object.fromEntries(WORLDS.map(w => [w.n, { ...w, facts: [...w.facts, ['ব্রেক', level]] }]));
export default {
  // the menu's mood (vibe.js)
  vibe: { name: 'downhill', motif: 'birds', start: 'নামা শুরু', order: WORLDS.map(w => w.n), vars: { hot: '#ff5f2e', ink: '#2a0d02', r: '8px', skew: '-7deg', track: '-.01em' }, keys: [['← →', 'ঘোরাও'], ['↑', 'প্যাডেল'], ['↓', 'ব্রেক'], ['Shift', 'সামনের ব্রেক'], ['Space', 'লাফ'], ['P', 'বিরতি']] },
  key: 'downhill', tag: 'DOWNHILL', top: 'STAIRS · GAPS · SPEED', piece: 'সাইকেল',
  showcase: [['r', 'D'], ['y', 'S'], ['b', 'J'], ['g', 'B'], ['o', 'D'], ['p', 'S'], ['r', 'J'], ['b', 'B'], ['y', 'D'], ['x', 'back']],
  toss: [['r', 'D'], ['y', 'S'], ['b', 'J'], ['g', 'B'], ['o', 'S'], ['p', 'J'], ['r', 'B'], ['b', 'D']],
  face(g, c, v, K) { K.card(c, BIG[v] || v, v, SUB[v] || ''); },
  labels: Object.fromEntries(WORLDS.map(w => [w.n, w.label])), foe: Object.fromEntries(WORLDS.map(w => [w.n, [3]])), modes: Object.fromEntries(WORLDS.map(w => [w.n, w.ride])),
  look: { classic: look('সহজ, এক বোতামে'), quick: look('সামনে-পেছনে আলাদা') },
  variants: {
    classic: { name: 'সহজ ব্রেক', cards: 'এক বোতামে দুই ব্রেক।', last: ['প্রথম', 'তিনজনের আগে ঘাটে পৌঁছাও।'], word: 'DOWNHILL' },
    quick: { name: 'দুই ব্রেক', cards: 'সামনের আর পেছনের ব্রেক আলাদা।', last: ['প্রথম', 'তিনজনের আগে ঘাটে পৌঁছাও।'], word: 'DOWNHILL' },
  },
  rules: `<li>তিনটা পাহাড়: <b>সূর্যাস্তের শহর</b>, <b>লণ্ঠন পাহাড়</b>, <b>মেঘ-পাহাড়</b>। সাইকেলে চড়ে নিজের চোখে দেখে নিচে নামো। সঙ্গে আরও তিনজন।</li>
<li><b>কম্পিউটারে</b>: ← → (বা A D) ঘোরাও, ↑ / W প্যাডেল, ↓ / S ব্রেক, <b>Space</b> লাফ, H ঘণ্টা, P বিরতি।</li>
<li><b>ফোনে</b>: বাঁয়ের স্টিকে ঘোরাও, ডানে ব্রেক আর লাফ। প্যাডেল নিজে চলে।</li>
<li><b>গলি আর সিঁড়ি</b>: ঢালে গতি নিজেই বাড়ে। বাঁকের আগে ব্রেক করো। সিঁড়িতে চাকা কম ধরে।</li>
<li><b>দুটো ভাঙা পথ</b>: ঘণ্টায় অন্তত ৩৬ কিমি গতি নিয়ে সোজা উঠে যাও, উড়ে ওপারে নামবে। কম হলে নিচে পড়বে।</li>
<li><b>পথের জিনিস</b>: ঝুড়ি, বাক্স আর টব ভেঙে যায়, শুধু গতি কমে। ঠেলাগাড়ি, পিপে, স্কুটার, পাথর আর গুঁড়িতে সোজা লাগলে আছাড়।</li>
<li>আছাড় খেলে একটু পেছন থেকে আবার শুরু। সময়টা চলতেই থাকে।</li>
<li>সময় দেখে <b>সোনা, রুপা, ব্রোঞ্জ</b>। প্রতিটা পাহাড়ে তোমার সেরা সময় জমা থাকে, আর তিনটা গেটে আগের সেরার সঙ্গে তফাত দেখায়।</li>
<li class="rm">সহজ ব্রেক: এক বোতামেই দুই চাকা ধরে, চাকা আটকায় না।</li><li class="rc">দুই ব্রেক: ↓ পেছনের, Shift সামনের। পেছনেরটা চেপে রাখলে চাকা পিছলায়, সামনেরটা বেশি চাপলে উল্টে পড়বে।</li>`,
};
