// Flat illustrated characters for the story films, drawn as SVG strings from a pose. Built like a rig:
// the hen has a body, a head on a neck, eyes with lids and clipped irises, a two part beak, legs that step;
// the cobra is one tapered body along a line of points, with a hood that is the body itself spreading.
export const O = '#1b1430';
const f = n => (+n).toFixed(1), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k;
const ST = `stroke="${O}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"`;
let UID = 0;
export const resetIds = () => { UID = 0; };
export const heartP = (x, y, s, fill, op = 1) => `<path transform="translate(${f(x)} ${f(y)}) scale(${f(s)})" d="M0 14 C-34 -10 -22 -34 0 -16 C22 -34 34 -10 0 14 Z" fill="${fill}" stroke="${O}" stroke-linejoin="round" stroke-width="${f(5 / Math.max(.2, s))}" opacity="${f(op)}"/>`;

// ------------------------------------------------------------------ the hen (drawn facing right, feet at 0,0)
export function hen(x, y, s, o = {}) {
  const { flip = 1, look = [0, 0], blink = 0, sad = 0, wow = 0, happy = 0, talk = 0, wing = 0, walk = 0, tilt = 0, tear = 0, t = 0, neck = 0, heart = 0, dim = 0, sq = 0, head = [0, 0, 0], shadow = 1 } = o;
  const id = 'h' + (++UID), F = '#f4a85f', F2 = '#dc8742', F3 = '#fbd3a0', BK = '#ffc533', BK2 = '#ee9a1c';
  const ph = t * 10, bob = walk ? -Math.abs(Math.sin(ph)) * 14 * walk : Math.sin(t * 2.4) * 2.5, br = 1 + Math.sin(t * 2.4) * .012;
  // legs: each foot travels back on the ground and is lifted forward
  const leg = (hx, p, front) => { const c = Math.sin(p), l = Math.max(0, Math.cos(p)) * 26 * walk, fx = hx + c * 30 * walk, fy = -l, kx = (hx + fx) / 2 - 12 - l * .3, ky = (-74 + fy) / 2 + 4;
    const d = `M${f(hx)} ${f(-78 + bob)} L${f(kx)} ${f(ky)} L${f(fx)} ${f(fy - 4)}`, toe = `M${f(fx)} ${f(fy - 4)} l34 ${f(4 + l * .2)} M${f(fx)} ${f(fy - 4)} l24 -12 M${f(fx)} ${f(fy - 4)} l22 16 M${f(fx)} ${f(fy - 4)} l-16 6`;
    return `<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="${d} ${toe}" stroke="${O}" stroke-width="18"/><path d="${d} ${toe}" stroke="${front ? '#f5a623' : '#d98a14'}" stroke-width="9"/></g>`; };
  const lidTop = clamp(Math.max(blink, .03 + sad * .3 - wow * .1)), lidBot = clamp(happy * .2 + blink * .1);
  const eye = (cx, cy, rx, ry, k) => { const e = id + k, lx = clamp(look[0], -1, 1) * rx * .3, ly = clamp(look[1], -1, 1) * ry * .26, ir = rx * (.64 - wow * .1), top = cy - ry + lidTop * ry * 2, bot = cy + ry - lidBot * ry * 2;
    return `<clipPath id="${e}"><ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${f(ry)}"/></clipPath><ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${f(ry)}" fill="#fff"/>
<g clip-path="url(#${e})"><ellipse cx="${cx}" cy="${f(cy + ry * .9)}" rx="${rx}" ry="${f(ry * .5)}" fill="#dfe6f5"/>
<circle cx="${f(cx + 3 + lx)}" cy="${f(cy + 2 + ly)}" r="${f(ir)}" fill="#6b3f1d"/><circle cx="${f(cx + 3 + lx)}" cy="${f(cy + 2 + ly)}" r="${f(ir * .62)}" fill="${O}"/>
<circle cx="${f(cx + 3 + lx + ir * .42)}" cy="${f(cy + 2 + ly - ir * .42)}" r="${f(ir * .3)}" fill="#fff"/><circle cx="${f(cx + 3 + lx - ir * .4)}" cy="${f(cy + 2 + ly + ir * .42)}" r="${f(ir * .14)}" fill="#fff" opacity=".8"/>
<path d="M${cx - rx - 4} ${f(cy - ry - 6)} H${cx + rx + 4} V${f(top)} Q${cx} ${f(top + (1 - lidTop) * 12 - sad * 6)} ${cx - rx - 4} ${f(top + sad * 10 * k2(k))} Z" fill="${F2}" stroke="${O}" stroke-width="5"/>
${lidBot > .02 ? `<path d="M${cx - rx - 4} ${f(cy + ry + 6)} H${cx + rx + 4} V${f(bot)} Q${cx} ${f(bot - 12)} ${cx - rx - 4} ${f(bot)} Z" fill="${F}" stroke="${O}" stroke-width="5"/>` : ''}</g>
<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${f(ry)}" fill="none" stroke="${O}" stroke-width="6"/>`; };
  const k2 = k => k === 'a' ? 1 : -1;
  const open = clamp(talk * .9 + wow * .7), tailSway = Math.sin(ph - 1.2) * 9 * walk + Math.sin(t * 2.4 - 1) * 2, scf = Math.sin(t * 6) * 6 + Math.sin(ph - .8) * 10 * walk;
  const brow = (x1, y1, len, r) => `<path transform="rotate(${f(r)} ${x1 + len / 2} ${y1})" d="M${x1} ${y1} q${len / 2} -10 ${len} 0" fill="none" stroke="${O}" stroke-width="9" stroke-linecap="round"/>`;
  return `<g transform="translate(${f(x)} ${f(y)}) scale(${f(s * flip)} ${f(s)})" opacity="${f(1 - dim * .45)}">
${shadow ? `<ellipse cx="0" cy="4" rx="${f(128 + sq * 60)}" ry="15" fill="#000" opacity=".2"/>` : ''}
<g transform="rotate(${f(tilt)})"><g transform="scale(${f(1 + sq * .5)} ${f(1 - sq * .5)})">
${leg(-28, ph + Math.PI, false)}
<g transform="translate(0 ${f(bob)})">
<g transform="rotate(${f(tailSway)} -100 -200)" fill="${F2}" ${ST}>${[-58, -34, -10].map((r, j) => `<path transform="translate(-102 -204) rotate(${r})" d="M0 6 C-26 -26 -30 -84 -4 -118 C20 -84 20 -28 0 6 Z" fill="${j === 1 ? F : F2}"/>`).join('')}</g>
<clipPath id="${id}b"><path d="M-120 -200 C-134 -118 -72 -60 10 -60 C92 -60 134 -110 130 -172 C126 -238 70 -264 10 -260 C-42 -257 -82 -242 -120 -200 Z"/></clipPath>
<g transform="scale(${f(br)} ${f(br)})"><path d="M-120 -200 C-134 -118 -72 -60 10 -60 C92 -60 134 -110 130 -172 C126 -238 70 -264 10 -260 C-42 -257 -82 -242 -120 -200 Z" fill="${F}"/>
<g clip-path="url(#${id}b)"><ellipse cx="-10" cy="-50" rx="150" ry="58" fill="${F2}" opacity=".6"/><ellipse cx="46" cy="-112" rx="74" ry="54" fill="${F3}" transform="rotate(-12 46 -112)"/><path d="M20 -84 q10 8 20 0 M52 -74 q10 8 20 0 M36 -112 q10 8 20 0" fill="none" stroke="${F2}" stroke-width="4" stroke-linecap="round" opacity=".7"/></g>
<path d="M-120 -200 C-134 -118 -72 -60 10 -60 C92 -60 134 -110 130 -172 C126 -238 70 -264 10 -260 C-42 -257 -82 -242 -120 -200 Z" fill="none" ${ST}/></g>
${heart ? `<circle cx="40" cy="-150" r="${f(72 + heart * 30)}" fill="url(#glow)"/>${heartP(40, -150, 1.5 + heart * .25, '#ff4d6d')}` : ''}
${leg(30, ph, true)}
<g transform="rotate(${f(-wing * 82 + Math.sin(ph) * 5 * walk)} -44 -196)"><path d="M-54 -200 C-8 -220 44 -194 48 -152 C34 -128 10 -120 -4 -126 C-10 -112 -28 -110 -36 -122 C-46 -108 -64 -112 -66 -128 C-80 -152 -72 -184 -54 -200 Z" fill="${F2}" ${ST}/><path d="M-30 -176 C-4 -180 18 -168 24 -150 M-40 -156 C-20 -160 -4 -150 2 -138" fill="none" stroke="${O}" stroke-width="4" stroke-linecap="round" opacity=".45"/></g>
<g transform="translate(${f(head[0])} ${f(head[1] + Math.sin(ph - .6) * 4 * walk)}) rotate(${f(head[2] + sad * 5)} 40 -236)">
<path d="M16 -366 C2 -404 36 -420 46 -392 C50 -426 90 -428 90 -394 C108 -416 134 -396 118 -364 Z" fill="#e63946" ${ST}/><path d="M34 -392 q6 -10 12 -2 M74 -400 q8 -10 14 0" fill="none" stroke="#ff8a8f" stroke-width="5" stroke-linecap="round"/>
<path d="M118 -262 C104 -238 110 -212 126 -208 C142 -212 146 -238 136 -262 Z" fill="#e63946" ${ST}/>
<ellipse cx="60" cy="-298" rx="88" ry="84" fill="${F}" ${ST}/><path d="M-22 -270 A88 84 0 0 0 100 -222 A120 110 0 0 1 -22 -270 Z" fill="${F2}" opacity=".5"/>
<path d="M-8 -238 C40 -206 96 -208 128 -232 L134 -204 C96 -176 30 -176 -14 -210 Z" fill="#3f7fe0" ${ST}/><path d="M-4 -226 C40 -198 92 -198 128 -220" fill="none" stroke="#7fb0ff" stroke-width="5" stroke-linecap="round"/>
<g transform="rotate(${f(scf)} 104 -196)"><path d="M98 -200 C120 -190 136 -170 138 -146 L116 -152 L108 -132 C98 -154 92 -178 98 -200 Z" fill="#3f7fe0" ${ST}/></g><circle cx="102" cy="-200" r="15" fill="#2f66c2" ${ST}/>
${neck ? `<path d="M0 -252 C44 -224 92 -222 124 -244" fill="none" stroke="${O}" stroke-width="30" stroke-linecap="round"/><path d="M0 -252 C44 -224 92 -222 124 -244" fill="none" stroke="#fff" stroke-width="20" stroke-linecap="round"/><path d="M52 -246 l14 14 m0 -14 l-14 14" stroke="#e63946" stroke-width="5" fill="none" stroke-linecap="round"/>` : ''}
${open > .03 ? `<path d="M138 -288 L204 -282 L${f(138 + 58 * Math.cos(open * .5))} ${f(-284 + 58 * Math.sin(open * .5) + 6)} Z" fill="#8f1d2c" ${ST} stroke-width="5"/>` : ''}
<g transform="rotate(${f(open * 28)} 138 -284)"><path d="M136 -286 C158 -284 182 -282 198 -280 C182 -264 156 -260 136 -264 Z" fill="${BK2}" ${ST}/></g>
<g transform="rotate(${f(-open * 7)} 138 -288)"><path d="M132 -322 C162 -322 194 -302 208 -282 C184 -278 156 -280 134 -284 Z" fill="${BK}" ${ST}/><circle cx="160" cy="-302" r="3.5" fill="${O}"/><path d="M144 -312 C160 -312 178 -304 190 -294" fill="none" stroke="#ffe28a" stroke-width="5" stroke-linecap="round"/></g>
${eye(64, -308, 30, 35 + wow * 5, 'a')}${eye(116, -306, 22, 31 + wow * 4, 'c')}
<ellipse cx="24" cy="-258" rx="22" ry="13" fill="#ff8f8f" opacity=".7"/>
${brow(36, -356 - wow * 14, 46, -sad * 20 + happy * 4)}${brow(98, -352 - wow * 14, 32, sad * 22)}
${tear ? `<path d="M0 0 C-14 20 -10 34 0 34 C10 34 14 20 0 0 Z" transform="translate(54 ${f(-266 + ((t * .9) % 1) * 80)})" fill="#8fd3ff" stroke="${O}" stroke-width="4" opacity="${f(1 - ((t * .9) % 1) * .6)}"/><path d="M38 -274 q16 10 34 2" fill="none" stroke="#8fd3ff" stroke-width="6" stroke-linecap="round"/>` : ''}
</g></g></g></g></g>`;
}

// ------------------------------------------------------------------ the cobra (a line of points, tail first, head last)
const SUB = 6;
function dense(p) {
  const out = [];
  for (let i = 0; i < p.length - 1; i++) { const a = p[i - 1] || p[i], b = p[i], c = p[i + 1], e = p[i + 2] || c;
    for (let j = 0; j < SUB; j++) { const u = j / SUB, u2 = u * u, u3 = u2 * u;
      out.push([0, 1].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * u2 + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * u3))); } }
  out.push(p[p.length - 1].slice(0, 2)); return out;
}
export function cobra(p, o = {}) {
  const { w = 25, hood = 0, lid = 0, look = 0, open = 0, tongue = 0, tear = 0, angry = 0, thorns = [], bands = [], leaves = [], ha = null, t = 0, dark = 0, pale = 0, shadow = null } = o;
  const C = dark ? '#0a1024' : pale ? '#cdb277' : '#e3ae3c', B = dark ? '#0a1024' : pale ? '#a78c55' : '#a56b18', J = dark ? '#0a1024' : '#fff0c4', HI = dark ? '#0a1024' : '#f7d27a', OC = dark ? '#060a18' : O;
  const c = dense(p), n = c.length - 1, st = `stroke="${OC}" stroke-linejoin="round" stroke-linecap="round"`;
  const nor = c.map((q, i) => { const a = c[Math.max(0, i - 1)], b = c[Math.min(n, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [-dy / l, dx / l]; });
  const bump = i => hood * 64 * Math.exp(-((((i / n) - .87) / .055) ** 2));
  const wd = i => { const u = i / n; return w * Math.min(1, .1 + Math.pow(u / .22, .8)) * (u > .93 ? lerp(1, .86, (u - .93) / .07) : 1) + bump(i); };
  const side = (i, k, sc = 1, base = null) => { const ww = (base ?? wd(i)) * sc; return [c[i][0] + nor[i][0] * ww * k, c[i][1] + nor[i][1] * ww * k]; };
  const poly = (i0, i1, sc, base) => { let d = ''; for (let i = i0; i <= i1; i++) { const q = side(i, 1, sc, base); d += `${i === i0 ? 'M' : 'L'}${f(q[0])} ${f(q[1])}`; } for (let i = i1; i >= i0; i--) { const q = side(i, -1, sc, base); d += `L${f(q[0])} ${f(q[1])}`; } return d + 'Z'; };
  const line = (i0, i1, k, sc, base) => { let d = ''; for (let i = i0; i <= i1; i++) { const q = side(i, k, sc, base); d += `${i === i0 ? 'M' : 'L'}${f(q[0])} ${f(q[1])}`; } return d; };
  let s = '', len = 0; const al = [0]; for (let i = 1; i <= n; i++) { len += Math.hypot(c[i][0] - c[i - 1][0], c[i][1] - c[i - 1][1]); al.push(len); }
  if (shadow !== null) s += `<ellipse cx="${f(shadow[0])}" cy="${f(shadow[1])}" rx="${f(shadow[2])}" ry="16" fill="#000" opacity=".2"/>`;
  s += `<path d="M${f(c[0][0])} ${f(c[0][1])} L${f(c[3][0])} ${f(c[3][1])}" ${st} stroke-width="12" fill="none"/>`;
  const CH = 4;
  for (let i0 = 0; i0 < n; i0 += CH) { const i1 = Math.min(n, i0 + CH), hd = bump(i0 + 2) > 4;
    s += `<path d="${poly(i0, i1, 1)}" fill="${hd ? B : C}" stroke="${hd ? B : C}" stroke-width="1.5"/>`;
    if (!dark) { for (let i = i0; i < i1; i++) if (al[i] % 62 < 20 && !hd) s += `<path d="${poly(i, i + 1, 1)}" fill="${B}" stroke="${B}" stroke-width="1"/>`;
      if (!hd) s += `<path d="${line(i0, i1, -1, .5)}" fill="none" stroke="${HI}" stroke-width="5" stroke-linecap="round" opacity=".8"/>`; }
    if (hd) { s += `<path d="${poly(i0, i1, .78)}" fill="${dark ? C : '#f6dc94'}" stroke="${dark ? C : '#f6dc94'}" stroke-width="1.5"/>`;
      if (!dark) for (let i = i0; i < i1; i++) if (al[i] % 30 < 6) { const a = side(i, 1, .78), b = side(i, -1, .78); s += `<path d="M${f(a[0])} ${f(a[1])} L${f(b[0])} ${f(b[1])}" stroke="#e2bd68" stroke-width="4"/>`; }
      s += `<path d="${poly(i0, i1, 1, w * .9)}" fill="${C}" stroke="${C}" stroke-width="1.5"/>`;
      if (!dark) { for (let i = i0; i < i1; i++) if (al[i] % 62 < 20) s += `<path d="${poly(i, i + 1, 1, w * .9)}" fill="${J}" stroke="${J}" stroke-width="1"/>`; s += `<path d="${line(i0, i1, 1, 1, w * .9)} ${line(i0, i1, -1, 1, w * .9)}" fill="none" ${st} stroke-width="4" opacity=".5"/>`; } }
    s += `<path d="${line(i0, i1, 1, 1)} ${line(i0, i1, -1, 1)}" fill="none" ${st} stroke-width="7"/>`; }
  for (const k of bands) { const i = k * SUB; s += `<path d="${poly(i, i + 4, 1.06)}" fill="#fff" ${st} stroke-width="5"/><path d="${line(i + 1, i + 3, 0, 1)}" stroke="#c9d1e0" stroke-width="${f(wd(i) * 1.6)}" stroke-dasharray="3 7" fill="none"/>`; }
  for (const k of leaves) { const q = c[k * SUB]; s += `<circle cx="${f(q[0])}" cy="${f(q[1])}" r="${f(64 + Math.sin(t * 5 + k) * 12)}" fill="url(#green)"/><path transform="translate(${f(q[0] - 24)} ${f(q[1] - 12)}) rotate(${k * 40 % 50 - 25})" d="M0 0 C16 -30 44 -30 60 0 C44 30 16 30 0 0 M0 0 H60" fill="#5fc46a" ${st} stroke-width="5"/>`; }
  for (const k of thorns) { const i = k * SUB, q = side(i, -1, .5), r = Math.atan2(-nor[i][1], -nor[i][0]) * 180 / Math.PI + 90 + (((k * 37) % 50) - 25); s += `<circle cx="${f(q[0])}" cy="${f(q[1])}" r="10" fill="#d6455a" opacity=".85"/><path transform="translate(${f(q[0])} ${f(q[1])}) rotate(${f(r)})" d="M-7 4 L0 -60 L7 4 Z" fill="#fff3d6" ${st} stroke-width="5"/>`; }
  // the head
  const H = c[n], a = ha ?? Math.atan2(c[n][1] - c[n - 4][1], c[n][0] - c[n - 4][0]), left = Math.cos(a) < 0, fl = (t * 1.6) % 1, tl = tongue ? (fl < .5 ? Math.sin(fl * 2 * Math.PI) : 0) : 0;
  s += `<g transform="translate(${f(H[0])} ${f(H[1])}) rotate(${f(a * 180 / Math.PI)}) scale(1.12 ${left ? -1.12 : 1.12})">
${tl > .05 ? `<path d="M96 6 h${f(36 * tl)} l${f(14 * tl)} -9 m-${f(14 * tl)} 9 l${f(14 * tl)} 9" fill="none" stroke="#e63946" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>` : ''}
${open > .03 ? `<path d="M-8 8 L104 -6 L${f(-8 + 108 * Math.cos(open * .75))} ${f(16 + 108 * Math.sin(open * .75))} Z" fill="#8f1d2c" ${st} stroke-width="5"/>` : ''}
<g transform="rotate(${f(open * 42)} -8 12)"><path d="M-30 4 C20 14 70 12 106 0 C96 24 40 36 -30 30 Z" fill="${J}" ${st} stroke-width="7"/>${open > .2 && !dark ? `<path d="M30 10 C50 2 76 2 92 4" fill="none" stroke="#f08a9a" stroke-width="8" stroke-linecap="round"/>` : ''}</g>
<g transform="rotate(${f(-open * 16)} -8 8)">
${open > .15 ? `<path d="M74 2 l7 30 l9 -30 Z M54 4 l6 22 l8 -22 Z" fill="#fff" ${st} stroke-width="3"/>` : ''}
<path d="M-32 -30 C-4 -52 56 -54 94 -30 C116 -18 122 -4 110 6 C70 16 20 14 -32 8 Z" fill="${C}" ${st} stroke-width="7"/>
${dark ? '' : `<path d="M-20 -32 C4 -46 50 -48 84 -30" fill="none" stroke="${HI}" stroke-width="6" stroke-linecap="round"/><path d="M-30 -8 C-10 -4 4 -2 14 -2" fill="none" stroke="${B}" stroke-width="6" stroke-linecap="round" opacity=".6"/>`}
<ellipse cx="106" cy="-8" rx="3.5" ry="2.5" fill="${OC}"/>
<ellipse cx="52" cy="-20" rx="19" ry="17" fill="${dark ? '#ffd23f' : '#ffe066'}" stroke="${OC}" stroke-width="5"/><ellipse cx="${f(54 + look * 7)}" cy="-19" rx="${f(5 + lid * 3)}" ry="${f(13 - lid * 4)}" fill="${O}"/><circle cx="${f(60 + look * 5)}" cy="-26" r="4" fill="#fff"/>
${lid > .05 ? `<path d="M30 -40 H74 V${f(-37 + lid * 33)} Q52 ${f(-33 + lid * 36)} 30 ${f(-37 + lid * 30)} Z" fill="${C}" stroke="${OC}" stroke-width="5" stroke-linejoin="round"/>` : ''}
<path d="M26 ${f(-40 - angry * 4)} C44 ${f(-46 + angry * 4)} 62 ${f(-42 + angry * 10)} 80 ${f(-30 + angry * 8)}" fill="none" ${st} stroke-width="${f(6 + angry * 3)}"/>
</g>
${tear ? `<path d="M0 0 C-12 18 -9 30 0 30 C9 30 12 18 0 0 Z" transform="translate(44 ${f(6 + ((t * .8) % 1) * 60)})" fill="#8fd3ff" stroke="${O}" stroke-width="4" opacity="${f(1 - ((t * .8) % 1) * .7)}"/>` : ''}
</g>`;
  return s;
}
export const slither = (x, y, len, dir, ph, amp = 18, n = 14) => Array.from({ length: n + 1 }, (_, i) => { const u = i / n; return [x - dir * len * (1 - u), y + Math.sin(u * 8 + ph) * amp * (1 - u * .5)]; });
// coiled on the ground with the neck raised h px, facing dir; reach = [x, y, k] pulls the head toward a point (the strike)
export function raised(x, y, h, dir, sway = 0, reach = null) {
  const p = [];
  for (let i = 0; i <= 13; i++) { const a = i / 13 * Math.PI * 4.3 + 1, R = 108 - i * 5; p.push([x + Math.cos(a) * R, y - 26 - i * 2.6 + Math.sin(a) * R * .3]); }
  const top = y - 62 - h, nk = [[x - dir * 14 + sway * .2, y - 62 - h * .3], [x - dir * 36 + sway * .6, y - 62 - h * .64], [x - dir * 22 + sway, top + h * .06], [x + dir * 30 + sway, top + 16]];
  if (reach) { const k = reach[2], T = [reach[0], reach[1]], base = nk[0], mid = [(base[0] + T[0]) / 2, Math.min(base[1], T[1]) - 150 * (1 - k * .55)];
    const q = u => [(1 - u) * (1 - u) * base[0] + 2 * u * (1 - u) * mid[0] + u * u * T[0], (1 - u) * (1 - u) * base[1] + 2 * u * (1 - u) * mid[1] + u * u * T[1]];
    [0, .4, .75, 1].forEach((u, j) => { const g = q(u); nk[j] = [lerp(nk[j][0], g[0], k), lerp(nk[j][1], g[1], k)]; }); }
  return p.concat(nk);
}
