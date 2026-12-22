// 9002, the hen and the cobra who never asked: a flat illustrated film. Everything is one SVG, redrawn from the time t.
// Our own drawings: a caramel hen with a blue scarf, a banded golden cobra, a teal desert night.
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k;
const seg = (t, a, b) => clamp((t - a) / (b - a)), ease = k => k * k * (3 - 2 * k), eout = k => 1 - (1 - k) ** 3;
const back = k => { const c = 1.70158; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2; };
const pulse = (t, a, b, f = .2) => seg(t, a, a + f) * (1 - seg(t, b - f, b));
const f = n => (+n).toFixed(1), O = '#1b1430', S = `stroke="${O}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"`;
const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const DEFS = `<defs>
<linearGradient id="skyN" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1a3c"/><stop offset=".55" stop-color="#1f4a78"/><stop offset=".86" stop-color="#3f7f9a"/><stop offset="1" stop-color="#e9a66f"/></linearGradient>
<linearGradient id="skyD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d6fb0"/><stop offset=".6" stop-color="#f3b27a"/><stop offset="1" stop-color="#ffd9a0"/></linearGradient>
<linearGradient id="skyM" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7cc4ea"/><stop offset="1" stop-color="#d9f1fb"/></linearGradient>
<linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f9fb0"/><stop offset="1" stop-color="#1b6f8c"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".9"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient>
<radialGradient id="green"><stop offset="0" stop-color="#9dff9a" stop-opacity=".8"/><stop offset="1" stop-color="#9dff9a" stop-opacity="0"/></radialGradient>
<radialGradient id="vig"><stop offset=".45" stop-color="#050a1c" stop-opacity="0"/><stop offset="1" stop-color="#050a1c" stop-opacity=".75"/></radialGradient>
</defs>`;

// ------------------------------------------------------------------ the hen (drawn facing right, feet at 0,0)
function hen(x, y, s, o = {}) {
  const { flip = 1, look = [0, 0], blink = 0, sad = 0, wow = 0, talk = 0, wing = 0, walk = 0, tilt = 0, tear = 0, t = 0, neck = 0, heart = 0, dim = 0 } = o;
  const F = '#f2a65e', F2 = '#de8a44', bob = walk ? -Math.abs(Math.sin(t * 10)) * 16 * walk : Math.sin(t * 2.6) * 3, sw = Math.sin(t * 10) * 22 * walk;
  const eye = (cx, cy, rx, ry) => blink > .5 ? `<path d="M${cx - rx} ${cy} q${rx} ${ry * .55} ${rx * 2} 0" fill="none" ${S}/>` :
    `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry * (1 + wow * .12)}" fill="#fff" ${S}/><circle cx="${f(cx + 4 + look[0] * 9)}" cy="${f(cy + 3 + look[1] * 10)}" r="${f(rx * .62 * (1 - wow * .3))}" fill="${O}"/><circle cx="${f(cx + 10 + look[0] * 9)}" cy="${f(cy - 5 + look[1] * 10)}" r="${f(rx * .2)}" fill="#fff"/>`;
  const leg = (k, d) => `<path d="M${k} -62 L${f(k + d)} 0 M${f(k + d - 6)} 0 h34 M${f(k + d)} 0 l22 -13" fill="none" stroke="#f0a020" stroke-width="11" stroke-linecap="round"/>`;
  return `<g transform="translate(${f(x)} ${f(y)}) scale(${f(s * flip)} ${f(s)}) rotate(${f(tilt)})" opacity="${1 - dim * .45}"><g transform="translate(0 ${f(bob)})">
${leg(-30, sw)}${leg(28, -sw)}
<g ${S} fill="${F2}"><ellipse cx="-112" cy="-196" rx="22" ry="52" transform="rotate(-38 -112 -196)"/><ellipse cx="-128" cy="-170" rx="20" ry="46" transform="rotate(-62 -128 -170)"/></g>
<ellipse cx="0" cy="-150" rx="122" ry="104" fill="${F}" ${S}/><ellipse cx="30" cy="-108" rx="68" ry="48" fill="#ffe7c2"/>
${heart ? `<circle cx="34" cy="-150" r="${70 + heart * 30}" fill="url(#glow)"/>${heartP(34, -150, 1.5 + heart * .25, '#ff4d6d')}` : ''}
<g transform="translate(-30 -178) rotate(${f(-wing * 78)})"><ellipse cx="-8" cy="26" rx="58" ry="42" fill="${F2}" ${S} transform="rotate(18 -8 26)"/></g>
<g fill="#e5383b" ${S}><circle cx="30" cy="-374" r="22"/><circle cx="62" cy="-388" r="27"/><circle cx="96" cy="-372" r="20"/></g>
<ellipse cx="128" cy="-232" rx="13" ry="23" fill="#e5383b" ${S}/>
<circle cx="58" cy="-290" r="86" fill="${F}" ${S}/>
<path d="M-2 -226 q60 34 122 4 l4 26 q-64 34 -134 -2 z" fill="#3f7fe0" ${S}/><path d="M96 -206 l34 34 l-34 6 z" fill="#3f7fe0" ${S}/>
${neck ? `<path d="M6 -236 q52 28 108 6" fill="none" stroke="#fff" stroke-width="20" stroke-linecap="round"/><path d="M50 -232 l14 14 m0 -14 l-14 14" stroke="#e5383b" stroke-width="5" fill="none"/>` : ''}
<g transform="translate(136 -268) rotate(${f(talk * 20 + wow * 16)})"><path d="M-2 0 l44 8 l-44 14 z" fill="#f0a020" ${S}/></g>
<path d="M134 -302 l62 22 l-62 14 z" fill="#ffc533" ${S}/>
${eye(58, -306, 29, 34)}${eye(110, -304, 21, 30)}
<ellipse cx="22" cy="-258" rx="21" ry="13" fill="#ff8f8f" opacity=".75"/>
<g fill="none" ${S} stroke-width="8"><path d="M32 ${-352 - wow * 12} l44 ${f(sad * 16 - 4)}" transform="rotate(${f(-sad * 22)} 54 -352)"/><path d="M96 ${-350 - wow * 12} l30 ${f(-sad * 8 + 2)}" transform="rotate(${f(sad * 20)} 110 -350)"/></g>
${tear ? `<path d="M0 0 q-12 18 0 28 q12 -10 0 -28" transform="translate(52 ${f(-262 + ((t * .9) % 1) * 70)})" fill="#8fd3ff" ${S} stroke-width="4" opacity="${f(1 - ((t * .9) % 1) * .6)}"/>` : ''}
</g></g>`;
}
const heartP = (x, y, s, fill, op = 1) => `<path transform="translate(${f(x)} ${f(y)}) scale(${f(s)})" d="M0 14 C-34 -10 -22 -34 0 -16 C22 -34 34 -10 0 14 Z" fill="${fill}" ${S} stroke-width="${f(5 / s)}" opacity="${f(op)}"/>`;

// ------------------------------------------------------------------ the cobra (a line of points, tail first, head last)
function spline(p) {
  let d = `M${f(p[0][0])} ${f(p[0][1])}`;
  for (let i = 0; i < p.length - 1; i++) { const a = p[i - 1] || p[i], b = p[i], c = p[i + 1], e = p[i + 2] || c; d += `C${f(b[0] + (c[0] - a[0]) / 6)} ${f(b[1] + (c[1] - a[1]) / 6)} ${f(c[0] - (e[0] - b[0]) / 6)} ${f(c[1] - (e[1] - b[1]) / 6)} ${f(c[0])} ${f(c[1])}`; }
  return d;
}
function cobra(p, o = {}) {
  const { w = 46, hood = 0, lid = 0, look = 0, open = 0, tongue = 0, tear = 0, angry = 0, thorns = [], bands = [], leaves = [], ha = null, t = 0, dark = 0, pale = 0 } = o;
  const C = dark ? '#0a1024' : pale ? '#cdb277' : '#e2ad3c', B = dark ? '#0a1024' : pale ? '#a78c55' : '#a9701c', J = dark ? '#0a1024' : '#fff1c9', OC = dark ? '#0a1024' : O;
  const n = p.length - 1, H = p[n], a = ha ?? Math.atan2(H[1] - p[n - 1][1], H[0] - p[n - 1][0]), left = Math.cos(a) < 0, d = spline(p);
  const st = `stroke="${OC}" stroke-linejoin="round" stroke-linecap="round"`;
  let s = '';
  if (hood > .02) { const q = p[n - 2], na = Math.atan2(H[1] - p[n - 3][1], H[0] - p[n - 3][0]) * 180 / Math.PI + 90;
    s += `<g transform="translate(${f(q[0])} ${f(q[1])}) rotate(${f(na)}) scale(${f(hood)} 1)"><ellipse rx="86" ry="104" fill="${B}" ${st} stroke-width="7"/><ellipse rx="56" ry="78" fill="${C}"/>${dark ? '' : `<circle cy="-8" r="26" fill="none" stroke="${J}" stroke-width="9"/><circle cy="-8" r="8" fill="${B}"/>`}</g>`; }
  s += `<path d="${d}" fill="none" ${st} stroke-width="${w + 14}"/><path d="${d}" fill="none" stroke="${C}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="${B}" stroke-width="${w}" stroke-dasharray="16 44" stroke-dashoffset="-20"/>`;
  for (const i of bands) { const q = p[i], r = p[i + 1]; s += `<path d="M${f(q[0])} ${f(q[1])} L${f((q[0] + r[0]) / 2)} ${f((q[1] + r[1]) / 2)}" stroke="#fff" stroke-width="${w + 4}" fill="none"/><path d="M${f(q[0])} ${f(q[1])} L${f((q[0] + r[0]) / 2)} ${f((q[1] + r[1]) / 2)}" stroke="#d8dde8" stroke-width="${w + 4}" stroke-dasharray="3 9" fill="none"/>`; }
  for (const i of leaves) { const q = p[i]; s += `<circle cx="${f(q[0])}" cy="${f(q[1])}" r="${70 + Math.sin(t * 5 + i) * 12}" fill="url(#green)"/><path transform="translate(${f(q[0])} ${f(q[1] - 16)}) rotate(${i * 40})" d="M0 0 q28 -34 56 0 q-28 34 -56 0 M0 0 h56" fill="#5fc46a" ${st} stroke-width="5"/>`; }
  for (const i of thorns) { const q = p[i], r = (rnd(i) - .5) * 70; s += `<path transform="translate(${f(q[0])} ${f(q[1] - 6)}) rotate(${f(r)})" d="M-7 0 L0 -58 L7 0 Z" fill="#fff3d6" ${st} stroke-width="5"/><circle cx="${f(q[0])}" cy="${f(q[1] - 4)}" r="9" fill="#d6455a" opacity=".8"/>`; }
  const deg = a * 180 / Math.PI;
  s += `<g transform="translate(${f(H[0])} ${f(H[1])}) rotate(${f(deg)}) scale(1 ${left ? -1 : 1})">
${tongue ? `<path d="M92 8 h34 l16 -9 m-16 9 l16 9" fill="none" stroke="#e5383b" stroke-width="6" stroke-linecap="round"/>` : ''}
${open ? `<path d="M22 6 L96 ${f(6 + open * 44)} L30 ${f(26 + open * 26)} Z" fill="#b3202f" ${st} stroke-width="6"/><path d="M70 2 l6 ${f(open * 26)} l8 -${f(open * 22)} z M50 2 l6 ${f(open * 22)} l8 -${f(open * 20)} z" fill="#fff" ${st} stroke-width="3"/>` : ''}
<path d="M-26 -34 Q30 -58 84 -26 Q108 -8 98 8 Q60 30 -26 30 Z" fill="${C}" ${st} stroke-width="7"/>
${open ? '' : `<path d="M-10 16 Q50 26 96 6" fill="none" stroke="${J}" stroke-width="10" stroke-linecap="round"/><path d="M40 18 Q74 18 98 4" fill="none" ${st} stroke-width="5"/>`}
<circle cx="88" cy="-10" r="3.5" fill="${OC}"/>
<circle cx="40" cy="-14" r="19" fill="${dark ? '#ffd23f' : '#ffe27a'}" stroke="${OC}" stroke-width="5"/><ellipse cx="${f(42 + look * 7)}" cy="${lid > .1 ? -8 : -14}" rx="${lid > .1 ? 8 : 5.5}" ry="${lid > .1 ? 8 : 13}" fill="${O}"/>
${lid > .85 ? `<circle cx="40" cy="-14" r="19" fill="${C}" stroke="${OC}" stroke-width="5"/><path d="M24 -10 q16 12 32 0" fill="none" ${st} stroke-width="5"/>` : lid > .1 ? `<path d="M21 ${f(-14 + (lid - .5) * 14)} A19 19 0 0 1 59 ${f(-14 + (lid - .5) * 14)} L59 -36 L21 -36 Z" fill="${C}"/><path d="M19 ${f(-14 + (lid - .5) * 14)} h42" ${st} stroke-width="5"/>` : ''}
${angry ? `<path d="M16 -44 L62 -30" ${st} stroke-width="8"/>` : ''}
${tear ? `<path d="M0 0 q-10 16 0 24 q10 -8 0 -24" transform="translate(34 ${f(8 + ((t * .8) % 1) * 60)})" fill="#8fd3ff" ${st} stroke-width="4" opacity="${f(1 - ((t * .8) % 1) * .7)}"/>` : ''}
</g>`;
  return s;
}
const slither = (x, y, len, dir, ph, amp = 18, n = 14) => Array.from({ length: n + 1 }, (_, i) => { const u = i / n; return [x - dir * len * (1 - u), y + Math.sin(u * 8 + ph) * amp * (1 - u * .5)]; });
function raised(x, y, h, dir, sway = 0, lunge = 0, drop = 0) {
  const p = [];
  for (let i = 0; i <= 13; i++) { const a = i / 13 * Math.PI * 4.3 + 1, R = 104 - i * 4.6; p.push([x + Math.cos(a) * R, y - 22 - i * 2.4 + Math.sin(a) * R * .3]); }
  const top = y - 60 - h;
  p.push([x - dir * 16 + sway * .2, y - 60 - h * .3], [x - dir * 34 + sway * .6 + lunge * dir * .25, y - 60 - h * .62 + drop * .2], [x - dir * 14 + sway + lunge * dir * .62, top + h * .08 + drop * .6], [x + dir * 34 + sway + lunge * dir, top + 10 + drop]);
  return p;
}

// ------------------------------------------------------------------ sets
const G = 1130;   // the ground line
const stars = Array.from({ length: 46 }, (_, i) => `<circle cx="${f(rnd(i) * 1080)}" cy="${f(rnd(i + 99) * 820)}" r="${f(1.5 + rnd(i + 7) * 3)}" fill="#fff" opacity="${f(.4 + rnd(i + 3) * .6)}"/>`).join('');
function cactus(x, y, s, front = false) {
  const trunk = `<path d="M0 0 V-330" stroke="${O}" stroke-width="104" stroke-linecap="round" fill="none"/><path d="M0 0 V-330" stroke="#3fa372" stroke-width="90" stroke-linecap="round" fill="none"/><path d="M-18 -20 V-320 M18 -20 V-320" stroke="#2e8a5d" stroke-width="6" fill="none"/>`;
  const arm = `<path d="M30 -150 H150 V-270" stroke="${O}" stroke-width="74" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M30 -150 H150 V-270" stroke="#3fa372" stroke-width="60" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
  const arm2 = `<path d="M-30 -110 H-130 V-210" stroke="${O}" stroke-width="70" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M-30 -110 H-130 V-210" stroke="#3fa372" stroke-width="56" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
  const spikes = Array.from({ length: 16 }, (_, i) => { const yy = -30 - i * 19, sd = i % 2 ? 1 : -1; return `<path d="M${sd * 44} ${yy} l${sd * 26} -8" stroke="#fff3d6" stroke-width="5" stroke-linecap="round"/>`; }).join('');
  return `<g transform="translate(${x} ${y}) scale(${s})">${front ? arm : trunk + arm2 + spikes + `<ellipse cx="0" cy="-378" rx="16" ry="14" fill="#ff7aa2" ${S} stroke-width="5"/>`}</g>`;
}
function desert(mode = 'N', t = 0) {   // N night, D dawn
  const n = mode === 'N';
  return `<rect width="1080" height="1920" fill="url(#sky${n ? 'N' : 'D'})"/>${n ? stars : ''}
<circle cx="${n ? 830 : 800}" cy="${n ? 330 : 780}" r="170" fill="url(#glow)"/><circle cx="${n ? 830 : 800}" cy="${n ? 330 : 780}" r="${n ? 74 : 96}" fill="${n ? '#fff3c9' : '#fff0b8'}"/>
<path d="M-20 ${G} V960 H120 L160 900 H330 L370 980 H560 L600 1040 H760 L800 930 H980 L1020 990 H1100 V${G} Z" fill="${n ? '#17305a' : '#b9634f'}"/>
<path d="M-20 ${G} V1050 Q200 990 420 1060 T860 1040 T1100 1060 V${G} Z" fill="${n ? '#234a72' : '#d98a5c'}"/>
<rect y="${G - 4}" width="1080" height="800" fill="${n ? '#b98b5e' : '#e8b877'}"/><path d="M0 ${G - 4} H1080" stroke="${O}" stroke-width="7"/>
${Array.from({ length: 14 }, (_, i) => `<ellipse cx="${f(rnd(i + 40) * 1080)}" cy="${f(G + 60 + rnd(i + 60) * 620)}" rx="${f(30 + rnd(i) * 60)}" ry="7" fill="${n ? '#a37a52' : '#d4a264'}"/>`).join('')}`;
}
function coop(day = 0, t = 0, sun = null) {
  const sky = day ? 'url(#skyM)' : '#12244d';
  return `<rect width="1080" height="1920" fill="#b06f3e"/>${Array.from({ length: 9 }, (_, i) => `<path d="M${i * 135} 0 V${G}" stroke="#93582f" stroke-width="6"/>`).join('')}
<circle cx="770" cy="520" r="168" fill="${O}"/><circle cx="770" cy="520" r="150" fill="${sky}"/>
${sun !== null ? `<circle cx="${f(650 + sun * 240)}" cy="${f(560 - Math.sin(sun * Math.PI) * 110)}" r="34" fill="${day ? '#ffd23f' : '#fff3c9'}"/>` : day ? '<circle cx="820" cy="470" r="40" fill="#ffd23f"/>' : '<circle cx="810" cy="470" r="34" fill="#fff3c9"/><circle cx="700" cy="560" r="4" fill="#fff"/><circle cx="740" cy="440" r="3" fill="#fff"/>'}
<path d="M620 520 H920 M770 370 V670" stroke="${O}" stroke-width="12"/><circle cx="770" cy="520" r="159" fill="none" stroke="#7a4524" stroke-width="18"/>
<rect x="110" y="610" width="360" height="26" rx="8" fill="#7a4524" ${S}/>
<g ${S}><rect x="140" y="520" width="70" height="90" rx="14" fill="#e86a5a"/><rect x="240" y="540" width="60" height="70" rx="12" fill="#5aa9e8"/><path d="M356 610 v-70" stroke-width="22" stroke="#fff3d6"/></g>
<circle cx="356" cy="${f(506 + Math.sin(t * 9) * 2)}" r="${day ? 0 : 90}" fill="url(#glow)"/>${day ? '' : `<path d="M356 ${f(482 + Math.sin(t * 13) * 3)} q-18 30 0 46 q18 -16 0 -46" fill="#ffb02e" ${S} stroke-width="5"/>`}
<rect y="${G - 4}" width="1080" height="800" fill="#7d4a28"/><path d="M0 ${G - 4} H1080" stroke="${O}" stroke-width="7"/>${Array.from({ length: 5 }, (_, i) => `<path d="M${i * 270 - 60} ${G} l-90 800" stroke="#653a1e" stroke-width="6"/>`).join('')}`;
}
const nest = (x, y) => `<ellipse cx="${x}" cy="${y - 6}" rx="210" ry="50" fill="#e8bf55" ${S}/>${Array.from({ length: 16 }, (_, i) => `<path d="M${f(x - 190 + i * 25)} ${f(y - 4 + rnd(i) * 26)} l${f(22 + rnd(i + 5) * 20)} ${f(-14 + rnd(i + 9) * 22)}" stroke="#b8862b" stroke-width="6" stroke-linecap="round"/>`).join('')}`;
function river(t) {
  return `<rect width="1080" height="1920" fill="url(#skyD)"/><circle cx="250" cy="560" r="150" fill="url(#glow)"/><circle cx="250" cy="560" r="70" fill="#fff0b8"/>
<path d="M-20 900 Q200 820 420 880 T860 850 T1100 880 V960 H-20 Z" fill="#c9735a"/>
<rect y="930" width="1080" height="260" fill="url(#water)"/>${Array.from({ length: 12 }, (_, i) => `<path d="M${f(((i * 137 + t * 30) % 1200) - 60)} ${960 + (i % 5) * 44} q22 -12 44 0 t44 0" fill="none" stroke="#bfeef2" stroke-width="5" stroke-linecap="round" opacity=".7"/>`).join('')}`;
}
const bank = () => `<path d="M-20 1190 Q300 1120 620 1170 T1100 1180 V1920 H-20 Z" fill="#e8b877" ${S}/>${[60, 130, 950, 1010].map((x, i) => `<path d="M${x} 1180 q${i % 2 ? 10 : -10} -110 0 -190" stroke="#3f8f5d" stroke-width="12" fill="none" stroke-linecap="round"/><ellipse cx="${x}" cy="985" rx="11" ry="30" fill="#7a4524" ${S} stroke-width="5"/>`).join('')}`;
function croc(x, y, open, dizzy = 0) {
  return `<g transform="translate(${f(x)} ${f(y)}) rotate(${f(dizzy * 14)})">
<g transform="rotate(${f(open * 16)})"><path d="M0 30 H-330 Q-370 40 -330 70 H0 Z" fill="#5a9a4a" ${S}/><path d="${Array.from({ length: 9 }, (_, i) => `M${-40 - i * 32} 30 l12 -24 l12 24`).join(' ')}" fill="#fff" ${S} stroke-width="4"/></g>
<g transform="rotate(${f(-open * 22)})"><path d="M60 40 Q80 -60 -40 -50 H-320 Q-372 -40 -330 30 H60 Z" fill="#6fb35a" ${S}/><path d="${Array.from({ length: 9 }, (_, i) => `M${-40 - i * 32} 30 l12 24 l12 -24`).join(' ')}" fill="#fff" ${S} stroke-width="4"/>
<circle cx="-10" cy="-52" r="30" fill="#6fb35a" ${S}/><circle cx="-12" cy="-54" r="16" fill="#ffe27a" stroke="${O}" stroke-width="5"/>${dizzy ? `<path d="M-22 -64 l20 20 m0 -20 l-20 20" stroke="${O}" stroke-width="6"/>` : `<ellipse cx="-16" cy="-54" rx="5" ry="12" fill="${O}"/><path d="M-40 -84 L10 -70" stroke="${O}" stroke-width="8" stroke-linecap="round"/>`}
<circle cx="-318" cy="-34" r="5" fill="${O}"/></g></g>`;
}
function mountain(t) {
  return `<rect width="1080" height="1920" fill="url(#skyM)"/><circle cx="220" cy="420" r="150" fill="url(#glow)"/><circle cx="220" cy="420" r="66" fill="#fff6c9"/>
<path d="M-40 1300 L260 620 L520 1300 Z M380 1300 L700 520 L1120 1300 Z" fill="#8fa7c9" ${S}/><path d="M260 620 l-62 140 l50 -30 l34 44 l40 -40 Z M700 520 l-74 180 l56 -40 l40 50 l52 -46 l44 40 Z" fill="#fff" ${S}/>
<path d="M-40 1560 L1120 820 V1920 H-40 Z" fill="#7fbf6a" ${S}/><path d="M-40 1640 L1120 900" stroke="#6aa858" stroke-width="10" fill="none"/>`;
}
const leafBunch = (x, y, s = 1, r = 0) => `<g transform="translate(${f(x)} ${f(y)}) scale(${s}) rotate(${r})">${[-50, -15, 20, 55].map(a => `<path transform="rotate(${a})" d="M0 0 q-26 -46 0 -92 q26 46 0 92 M0 0 v-92" fill="#5fc46a" ${S} stroke-width="5"/>`).join('')}</g>`;
const star = (x, y, r, k) => `<path transform="translate(${f(x)} ${f(y)}) scale(${f(k)}) rotate(${f(k * 40)})" d="${Array.from({ length: 16 }, (_, i) => { const a = i / 16 * Math.PI * 2, R = i % 2 ? r * .5 : r; return `${i ? 'L' : 'M'}${f(Math.cos(a) * R)} ${f(Math.sin(a) * R)}`; }).join(' ')} Z" fill="#ffd23f" ${S} stroke-width="5"/>`;
const dots = (x, y, k) => `<g transform="translate(${x} ${y}) scale(${f(k)})"><path d="M-110 -50 h220 a40 40 0 0 1 40 40 v20 a40 40 0 0 1 -40 40 h-150 l-40 40 v-40 h-30 a40 40 0 0 1 -40 -40 v-20 a40 40 0 0 1 40 -40 z" fill="#fff" ${S}/><circle cx="-60" r="13" fill="${O}"/><circle r="13" fill="${O}"/><circle cx="60" r="13" fill="${O}"/></g>`;

export default {
  palette: { top: '#10173a', bottom: '#39407e', floor: 0xdde7f5, fog: [14, 40] },
  build(St) {
    St.setShots([{ t: 0, pos: [0, 2, 8], look: [0, 1, 0], fov: 30 }]);
    const svg = this.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); svg.setAttribute('viewBox', '0 0 1080 1920'); svg.style.cssText = 'position:absolute;inset:0;width:1080px;height:1920px';
    document.body.insertBefore(svg, document.getElementById('lines'));
    const v = St.lines; this.L = v.map(l => l.start); this.E = v.map(l => l.end);
    this.W = (i, w, dt = 0) => (v[i].words.find(x => (x.d ?? x.w).includes(w))?.s ?? v[i].start) + dt;
  },
  duration(St) { return St.duration + .8; },
  update(St, t) {
    const { L, E, W } = this; let i = 0; while (i + 1 < L.length && L[i + 1] <= t) i++;
    const a = t - L[i], dur = (L[i + 1] ?? St.duration + .8) - L[i], k = clamp(a / dur);
    let cam = [540, 960, 1, 1.06], art = '', over = '', tw = W;
    const blink = (t * .31 + .2) % 1 > .96 ? 1 : 0, tng = (t * 1.1) % 1 > .82 ? 1 : 0;
    const TH = [3, 5, 7, 9, 11];
    if (i === 0) {          // stuck on the cactus
      const p = slither(820, 820, 620, 1, t * 7, 30).map((q, j) => [q[0], q[1] + (j > 10 ? -(j - 10) * 16 : 0) + (j < 3 ? (3 - j) * 40 : 0)]);
      art = desert('N', t) + cactus(470, G, 1.25) + cobra(p, { thorns: TH, lid: .5, tear: 1, t, look: -1 }) + cactus(470, G, 1.25, true);
      cam = [560, 860, .95, 1.12];
    } else if (i === 1) {   // on the ground, crying
      const p = slither(700, G - 34, 520, 1, 1.2 + Math.sin(t * 14) * .08, 12).map((q, j) => [q[0], q[1] - (j > 11 ? (j - 11) * 5 : 0)]);
      art = desert('N', t) + cactus(170, G, 1.1) + cactus(170, G, 1.1, true) + cobra(p, { thorns: TH, lid: .55, tear: 1, t, ha: .12 });
      cam = [600, 960, 1.45, 1.62, 1];
    } else if (i === 2) {   // the hen walks in and asks
      const stop = tw(2, 'שאלה', -.2), w = 1 - seg(t, stop - .3, stop), x = lerp(1240, 800, ease(seg(t, L[2], stop))), q0 = tw(2, 'למה');
      const p = slither(520, G - 34, 480, 1, 1.2, 12).map((q, j) => [q[0], q[1] - (j > 11 ? (j - 11) * (5 + 14 * seg(t, stop, stop + .4)) : 0)]);
      art = desert('N', t) + cactus(120, G, 1.1) + cactus(120, G, 1.1, true) + cobra(p, { thorns: TH, lid: .45, t, tear: 1 }) + hen(x, G + 20, 1, { flip: -1, walk: w, t, look: [.8, .6], sad: .7 * (1 - w), talk: pulse(t, q0, E[2]) * Math.abs(Math.sin(t * 16)), blink });
      cam = [600, 930, 1.0, 1.08];
    } else if (i === 3) {   // silence
      const p = slither(560, G - 34, 480, 1, 1.2, 12);
      art = desert('N', t) + cobra(p, { thorns: TH, lid: lerp(.5, 1, seg(a, .1, .4)), t, ha: .25 }) + dots(600, 880, back(seg(a, .15, .5)));
      cam = [600, 940, 1.5, 1.6, 1];
    } else if (i === 4) {   // home: thorns out, bandages, food
      const t1 = tw(4, 'שלפה'), t2 = tw(4, 'חבשה'), t3 = tw(4, 'והאכילה'), each = (t2 - t1) / 4;
      const p = raised(650, G - 10, 90, -1, Math.sin(t * 2) * 6), idx = [2, 5, 8, 11], left = idx.filter((_, j) => t < t1 + j * each + .1);
      let fly = ''; idx.forEach((ix, j) => { const u = (t - (t1 + j * each + .1)) / .7; if (u > 0 && u < 1) fly += `<path transform="translate(${f(p[ix][0] - u * 260)} ${f(p[ix][1] - 240 * Math.sin(u * Math.PI) - 60)}) rotate(${f(u * 500)})" d="M-7 0 L0 -58 L7 0 Z" fill="#fff3d6" ${S} stroke-width="5"/>` + (u < .35 ? star(p[ix][0], p[ix][1] - 40, 46, u / .35) : ''); });
      const bk = seg(t, t2, t2 + .5), act = pulse(t, t1, t2, .15) * (.5 + .5 * Math.abs(Math.sin((t - t1) / each * Math.PI))) + pulse(t, t2, t2 + .9, .2) + pulse(t, t3, t3 + 1.2, .2);
      const bowl = t > t3 ? `<g transform="translate(${f(lerp(300, 470, eout(seg(t, t3, t3 + .5))))} ${G + 60})"><path d="M-70 -40 h140 q0 60 -70 60 q-70 0 -70 -60 z" fill="#fff" ${S}/><ellipse cy="-40" rx="70" ry="16" fill="#f2c14e" ${S}/></g>` : '';
      art = coop(0, t) + nest(650, G) + cobra(p, { thorns: left, bands: bk > .1 ? [3, 7, 11].slice(0, Math.ceil(bk * 3)) : [], lid: lerp(.6, .3, seg(t, t3, t3 + .6)), t, tongue: t > t3 + .5 && tng, tear: t < t2 }) + fly + hen(300, G + 30, 1, { t, look: [.8, .5], wing: act * .9, sad: .5 * (1 - seg(t, t2, t3)), blink }) + bowl;
      cam = [520, 900, 1.0, 1.1];
    } else if (i === 5) {   // the next morning he crawls for the door
      const x = lerp(640, 250, ease(seg(a, .2, dur))), p = slither(x, G - 30, 380, -1, t * 5, 16), hx = lerp(1280, 790, ease(seg(a, dur * .45, dur * .8)));
      art = coop(1, t) + `<rect x="-10" y="560" width="150" height="${G - 560}" fill="#cfeaf7" ${S}/><path d="M140 560 l60 -30 v${G - 500} l-60 -30 z" fill="#7a4524" ${S}/>` + nest(760, G) + cobra(p, { bands: [3, 7, 10], lid: .45, t }) + hen(hx, G + 30, 1, { flip: -1, t, walk: 1 - seg(a, dur * .7, dur * .8), wow: seg(a, dur * .7, dur * .85), look: [.9, .5] });
      cam = [470, 930, 1.0, 1.06];
    } else if (i === 6) {   // she asks again, he says nothing again
      const q1 = tw(6, 'שאלה'), sh = tw(6, 'ושוב'), p = slither(300, G - 30, 380, -1, 2, 16);
      art = coop(1, t) + `<rect x="-10" y="560" width="150" height="${G - 560}" fill="#cfeaf7" ${S}/><path d="M140 560 l60 -30 v${G - 500} l-60 -30 z" fill="#7a4524" ${S}/>` + cobra(p, { bands: [3, 7, 10], lid: lerp(.45, 1, seg(t, sh, sh + .4)), t, ha: Math.PI - .2 }) + hen(730, G + 30, 1, { flip: -1, t, sad: .8, look: [.9, .5], talk: pulse(t, L[6], q1) * Math.abs(Math.sin(t * 16)), blink }) + (t > sh ? dots(330, 860, back(seg(t, sh + .2, sh + .6))) : '');
      cam = [480, 930, 1.02, 1.1];
    } else if (i === 7) {   // up the mountain for healing leaves, then days of care
      const cut = tw(7, 'וטיפלה', -.15);
      if (t < cut) { const u = ease(seg(t, L[7], tw(7, 'הביאה'))), x = lerp(140, 760, u), y = lerp(1470, 1075, u), got = seg(t, tw(7, 'הביאה'), tw(7, 'הביאה') + .3);
        art = mountain(t) + (got < 1 ? leafBunch(840, 1000, 1 - got * .2) : '') + hen(x, y, .9, { t, walk: 1 - got, tilt: -12, look: [.8, -.4], wing: got * .9 }) + (got > 0 ? leafBunch(x + 110, y - 330 * got, .8, 10) : '');
        cam = [560, 1000, 1.0, 1.1, 1];
      } else { const u = seg(t, cut, L[8]), day = Math.floor(u * 3) % 2 === 0 ? 0 : 1, p = raised(650, G - 10, 110, -1, Math.sin(t * 2) * 6);
        art = coop(day, t, (u * 3) % 1) + nest(650, G) + cobra(p, { bands: [3, 7], leaves: [5, 10, 14], lid: .3, t, tongue: tng }) + hen(300, G + 30, 1, { t, look: [.8, .3], wing: .5 + .4 * Math.sin(t * 5), blink });
        cam = [520, 900, 1.0, 1.08]; }
    } else if (i === 8) {   // the river: a crocodile
      const c = tw(8, 'תנין', -.25), u = eout(seg(t, c, c + .7)), sc = seg(t, c, c + .2), p = raised(330, 1240, 120, 1, Math.sin(t * 2) * 6 - sc * 30);
      art = river(t) + croc(lerp(1500, 900, u), lerp(1200, 1085, u), .2 + u * .8 * (.8 + .2 * Math.sin(t * 9))) + `<rect y="1150" x="560" width="600" height="60" fill="#1b6f8c"/>` + bank() + cobra(p, { bands: [7], lid: sc ? 0 : .3, t, look: sc ? -.6 : .4, tongue: !sc && tng });
      cam = [560, 1010, 1.12, 1.2, 1];
    } else if (i === 9) {   // the hen and the stone
      const th = tw(9, 'אבן', .25), hit = th + .45, u = seg(t, th, hit), gone = eout(seg(t, hit + .15, hit + 1.2)), hx = lerp(-200, 150, eout(seg(a, 0, .5)));
      const p = raised(400, 1250, 120, 1, -30 + seg(t, hit, hit + .5) * 30);
      const stone = t < th ? `<path transform="translate(${f(hx + 120)} ${f(1190 - 300 * seg(t, L[9] + .4, th))})" d="M-30 0 l10 -26 l34 -6 l20 22 l-14 26 l-36 4 z" fill="#9aa3b5" ${S}/>` : u < 1 ? `<path transform="translate(${f(lerp(hx + 120, 640, u))} ${f(lerp(890, 1010, u) - 220 * Math.sin(u * Math.PI))}) rotate(${f(u * 400)})" d="M-30 0 l10 -26 l34 -6 l20 22 l-14 26 l-36 4 z" fill="#9aa3b5" ${S}/>` : '';
      art = river(t) + croc(900 + gone * 620, 1085 + gone * 150, t < hit ? 1 : .15, t > hit ? 1 : 0) + `<rect y="1150" x="560" width="600" height="60" fill="#1b6f8c"/>` + bank() + cobra(p, { bands: [7], t, look: t < hit ? -.6 : .5, lid: t > hit + .4 ? .3 : 0 }) + hen(hx, 1250, .95, { t, walk: 1 - seg(a, .35, .5), wing: seg(t, L[9] + .4, th) * (1 - seg(t, th, th + .3)), look: [.9, -.2], sad: -0 }) + stone + (t > hit && t < hit + .45 ? star(650, 1000, 90, (t - hit) / .45) : '');
      cam = [540, 1010, 1.1, 1.16, 1];
    } else if (i === 10 || i === 11 || i === 12) {   // healed, she turns her back, the bite
      const turn = tw(11, 'והסתובבה'), b = tw(12, 'הכיש', -.05), turned = t > turn, hx = turned ? 300 - seg(t, turn, b) * 70 : 300;
      const wind = ease(seg(t, b - .5, b - .1)), hitk = seg(t, b - .1, b), bk = ease(seg(t, b + .35, b + 1.1)), lunge = (hitk * 300 - wind * 60) * (1 - bk);
      const rise = i === 10 ? back(seg(a, 0, .8)) : 1, p = raised(720, G - 6, 150 + 180 * rise, -1, Math.sin(t * 1.8) * 10 * (1 - hitk), lunge, hitk * (1 - bk) * 150);
      const spark = i === 10 ? Array.from({ length: 6 }, (_, j) => star(520 + rnd(j) * 420, 520 + rnd(j + 8) * 420, 26, Math.abs(Math.sin(t * 3 + j * 1.3)))).join('') : '';
      const hurt = t > b ? 1 : 0;
      art = desert('D', t) + cactus(960, G, .8) + cactus(960, G, .8, true) + cobra(p, { hood: rise, t, lid: i === 10 ? .15 : lerp(.2, .5, seg(t, turn, turn + .5)), angry: i >= 11 && turned, open: hitk * (1 - bk), tongue: i === 10 && tng, look: -.3 }) + spark +
        hen(hx + hurt * -20, G + 30, 1, { flip: turned ? -1 : 1, t, look: turned ? [.6, 0] : [.8, -.5], wing: i === 10 ? .5 + .5 * Math.sin(t * 12) : hurt * .9, talk: i === 11 ? pulse(t, L[11], tw(11, 'אמרה')) * Math.abs(Math.sin(t * 16)) : 0, walk: turned && !hurt ? .6 : 0, wow: hurt, tilt: hurt * -14 * seg(t, b, b + .3), blink: !hurt && blink });
      if (t > b && t < b + .22) over += `<rect width="1080" height="1920" fill="#fff" opacity="${f(1 - (t - b) / .22)}"/>`;
      const sh = t > b ? Math.max(0, 1 - (t - b) / .5) : 0;
      cam = i === 12 ? [500 + Math.sin(t * 90) * 18 * sh, 880, 1.06, 1.12] : [520, 880, 1.0, 1.08];
    } else if (i === 13) {  // on the ground: after all I did for you?
      art = desert('D', t) + hen(700, G - 70, 1.05, { flip: -1, t, tilt: 74, sad: 1, tear: 1, look: [-.6, -.6], talk: pulse(t, L[13], tw(13, 'לחשה')) * Math.abs(Math.sin(t * 13)) * .6, neck: 0 });
      cam = [500, 900, 1.08, 1.2];
    } else if (i === 14) {  // the cobra answers
      const p = raised(620, G - 6, 380, -1, Math.sin(t * 1.5) * 12, 0, 30), sp = pulse(t, tw(14, 'מתי'), E[14], .1) * Math.abs(Math.sin(t * 13));
      art = desert('D', t) + cobra(p, { hood: 1, t, lid: .4, angry: 1, open: sp * .45, look: -1 });
      cam = [560, 760, 1.02, 1.14];
    } else if (i === 15 || i === 16) {  // the moral: she gives time, strength and heart to a shadow that never asked
      const ws = [tw(15, 'זמן'), tw(15, 'כוח'), tw(15, 'ולב')], go = i === 16 ? eout(seg(t, tw(16, 'אף'), E[16] + .6)) : 0;
      const icon = (j, x, y, sc) => j === 0 ? `<g transform="translate(${f(x)} ${f(y)}) scale(${f(sc)})"><circle r="52" fill="#fff" ${S}/><path d="M0 -30 V0 L22 14" fill="none" ${S}/></g>` : j === 1 ? `<path transform="translate(${f(x)} ${f(y)}) scale(${f(sc)})" d="M10 -62 L-34 6 H-4 L-14 62 L36 -12 H6 Z" fill="#ffd23f" ${S}/>` : heartP(x, y, sc * 3, '#ff4d6d');
      let ic = ''; if (i === 15) ws.forEach((w0, j) => { const u = seg(t, w0, w0 + 1.1); if (t > w0 && u < 1) ic += icon(j, lerp(400, 760, ease(u)), 760 - Math.sin(u * Math.PI) * 150, back(Math.min(1, u * 4)) * (1 - Math.max(0, u - .8) * 5)); });
      const given = i === 16 ? 1 : seg(t, ws[0], ws[2] + 1), p = raised(800 + go * 520, G - 6, 300, i === 16 && go > 0 ? 1 : -1, Math.sin(t * 1.5) * 10);
      art = `<rect width="1080" height="1920" fill="#101c40"/><ellipse cx="540" cy="${G + 40}" rx="620" ry="90" fill="#1c2c5c"/><circle cx="${f(800 + go * 520)}" cy="760" r="330" fill="#2c4a8c" opacity=".55"/>` + cobra(p, { hood: 1, dark: 1, t, lid: .35 }) + hen(290, G + 30, 1, { t, look: [.8, -.2], sad: given, wing: i === 15 ? pulse(t, ws[0], ws[2] + .6, .2) * .8 : 0, dim: given, tear: i === 16, blink });
      over += `<rect width="1080" height="1920" fill="url(#vig)"/>`;
      cam = [540, 880, 1.0, 1.08];
    } else {                // she gets up with her heart still hers; follow
      const up = i === 17 ? ease(seg(a, .2, 1.4)) : 1, wave = i === 18;
      art = desert('D', t) + cactus(930, G, .9) + cactus(930, G, .9, true) + hen(540, G + 30, 1.1, { t, tilt: lerp(60, 0, up), flip: 1, sad: 1 - up, neck: 1, heart: up * (.6 + .4 * Math.sin(t * 5)), look: [.2, -.2], wing: wave ? .7 + .3 * Math.sin(t * 11) : 0, blink });
      if (wave) art += [0, 1, 2].map(j => { const u = ((t - L[18]) * .5 + j * .33) % 1; return heartP(360 + j * 180 + Math.sin(u * 6 + j) * 20, 640 - u * 220, 1.6 * Math.sin(u * Math.PI), '#ff4d6d', Math.sin(u * Math.PI)); }).join('');
      cam = [540, 900, i === 17 ? 1.05 : 1.2, i === 17 ? 1.2 : 1.28];
    }
    let z = Math.max(1, lerp(cam[2], cam[3], 1 - Math.exp(-a / (dur * .6)))); if (!cam[4]) { z *= 1.22; cam[1] = G - 250 / z; } cam[0] = clamp(cam[0], 540 / z, 1080 - 540 / z); cam[1] = clamp(cam[1], 960 / z, 1920 - 960 / z);
    this.svg.innerHTML = `${DEFS}<rect width="1080" height="1920" fill="#101c40"/><g transform="translate(540 960) scale(${f(z * 100) / 100}) translate(${f(-cam[0])} ${f(-cam[1])})">${art}</g>${over}`;
  },
};
