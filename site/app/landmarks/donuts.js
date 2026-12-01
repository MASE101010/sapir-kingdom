// דוכן הסופגניות של הפועל ספיר: day 49, the last day of the kingdom's story (@eilam.lev99, "סופגנייה לכל אוהד הפועל ספיר").
// A round red-and-white Hanukkah kiosk: a striped cone roof with a giant sufganiya on top (powdered sugar, a drop of jam,
// seen from far away), a serving counter all round with trays of doughnuts, a fryer, a cook, a big lit menorah beside it,
// a queue of fans in red shirts, standing tables, string lights, red flags, a tree or two. Small lot (r 18), front +z.
import { sign } from '../sign.js';
const RED = 0xd8262f, RED2 = 0xb31b24, WHITE = 0xf7f4ee, CREAM = 0xfff3dc, GOLD = 0xe8b323, STEEL = 0xb8bec6, PAVE = 0xe5dccb,
  GRASS = 0x86c766, DOUGH = 0xd99a4a, DOUGH2 = 0xc9863a, SUGAR = 0xfbf7ee, JAM = 0xc8102e, SKIN = 0xe2b48f, WOOD = 0x8a6240,
  NAVY = 0x13213b, FLAME = 0xffb020, LIGHT = 0xffe9a8, GREEN = 0x4f9a43;

function fan(p, x, z, rot, shirt = RED, donut = true) {
  p.at(x, z, rot);
  p.box(-.3, 0, 0, .45, 1.4, .5, 0x2a3550); p.box(.3, 0, 0, .45, 1.4, .5, 0x2a3550);
  p.box(0, 1.4, 0, 1.2, 1.4, .8, shirt); p.box(0, 1.9, .42, .5, .5, .02, shirt === RED ? WHITE : RED);   // the shirt's number patch
  p.box(0, 2.8, 0, .9, .9, .9, SKIN); p.box(0, 3.6, 0, .95, .25, .95, 0x4a3020);
  p.box(.7, 2.1, .5, .35, .35, .7, SKIN); if (donut) { p.ball(.7, 2.25, .95, .7, .45, DOUGH); p.ball(.7, 2.5, .95, .55, .2, SUGAR); }
  p.at(0, 0, 0);
}
function donut(p, x, y, z, r, flat = .7) {          // a sufganiya: dough, sugar cap, jam drop
  p.ball(x, y, z, r * 2, r * 2 * flat, (Math.round(x * 3 + z * 5) & 1) ? DOUGH : DOUGH2);
  p.ball(x, y + r * flat * 1.55, z, r * 1.7, r * .5, SUGAR); p.ball(x, y + r * flat * 2.05, z, r * .5, r * .35, JAM);
}
function tray(p, x, y, z, rot = 0) {
  p.box(x, y, z, 2.2, .12, 1.4, 0xd8dce2, rot);
  for (let i = 0; i < 6; i++) { const lx = -.66 + (i % 3) * .66, lz = -.3 + Math.floor(i / 3) * .6, c = Math.cos(rot), s = Math.sin(rot);
    donut(p, x + lx * c + lz * s, y + .12, z - lx * s + lz * c, .26); }
}
export function drawDonuts(p) {
  p.at(0, 0, 0);
  // the ground: lawn, a round pavement plaza, red and white tiles to the counter
  p.box(0, 0, 0, 36, .08, 36, GRASS); p.cyl(0, .08, 2, 30, .1, PAVE);
  for (let k = 0; k < 16; k++) { const a = k / 16 * Math.PI * 2; p.box(Math.sin(a) * 9.4, .18, Math.cos(a) * 9.4, 2.2, .04, 1.4, k % 2 ? RED : WHITE, a); }
  // the kiosk: a round base, cream walls, a steel counter running all the way round
  p.cyl(0, .18, 0, 13, .6, RED2); p.cyl(0, .78, 0, 12, 2.6, CREAM); p.cyl(0, 3.38, 0, 13.4, .35, STEEL);
  for (let k = 0; k < 12; k++) { const a = k / 12 * Math.PI * 2; p.box(Math.sin(a) * 6.2, .9, Math.cos(a) * 6.2, 2.4, 1.6, .1, k % 2 ? RED : WHITE, a); }   // striped skirt
  // posts and the open serving window, the inside with the fryer and a cook
  for (let k = 0; k < 8; k++) { const a = k / 8 * Math.PI * 2 + .2; p.cyl(Math.sin(a) * 6.3, 3.7, Math.cos(a) * 6.3, .35, 3.4, WHITE); }
  p.cyl(0, 3.7, 0, 9, .2, 0x2a2a30);
  p.box(0, 3.7, -1.2, 3.6, 1.4, 1.6, STEEL); p.box(0, 5.1, -1.2, 3.2, .25, 1.3, 0x6a4a1a);
  for (let k = 0; k < 8; k++) donut(p, -1.2 + (k % 4) * .8, 5.25, -1.6 + Math.floor(k / 4) * .8, .3);
  fan(p, 2.4, -1.4, 0, WHITE, false); p.cyl(2.4, 7.3, -1.4, .8, .9, WHITE);                                    // the cook and his hat
  // trays of doughnuts on the counter, all round
  for (let k = 0; k < 10; k++) { const a = k / 10 * Math.PI * 2; tray(p, Math.sin(a) * 6.1, 3.73, Math.cos(a) * 6.1, a); }
  // the striped cone roof and the giant sufganiya on top (seen from all over the kingdom)
  p.cyl(0, 7.1, 0, 14.2, .5, RED); p.box(0, 7.0, 7.15, 11.6, 2.4, .2, RED2);
  for (let k = 0; k < 4; k++) p.cone(0, 7.6 + k * 1.3, 0, 14 - k * 3.2, 1.6, k % 2 ? WHITE : RED);
  p.cyl(0, 12.6, 0, 1.6, 1.2, WHITE);
  p.ball(0, 13.2, 0, 10.4, 4.6, DOUGH); p.ball(0, 16.9, 0, 8.6, 1.6, SUGAR);
  for (let k = 0; k < 10; k++) { const a = k / 10 * Math.PI * 2; p.ball(Math.sin(a) * 3.8, 17.1, Math.cos(a) * 3.8, 1.3, .6, SUGAR); }   // sugar lumps on the rim
  p.ball(0, 18.0, 0, 2.6, 1.4, JAM); p.ball(1.0, 16.9, 2.2, .9, 1.3, JAM);                                       // the jam, and a drip
  for (let k = 0; k < 8; k++) { const a = k / 8 * Math.PI * 2; p.box(Math.sin(a) * 7.2, 7.3, Math.cos(a) * 7.2, .4, .4, .4, LIGHT); }   // bulbs on the roof rim
  // the big menorah on the east side, eight candles and the shamash, all lit
  p.box(12, .16, -6, 4.2, 1.6, 3, NAVY); p.cyl(12, 1.76, -6, .5, 4.9, GOLD); p.box(12, 6.6, -6, 9, .5, .7, GOLD);
  for (let k = -4; k <= 4; k++) { if (!k) continue; const x = 12 + k * 1.05, h = 1.6; p.cyl(x, 4.4, -6, .22, 2.2, GOLD); p.cyl(x, 7.1, -6, .3, h, CREAM); p.ball(x, 7.1 + h, -6, .4, .7, FLAME); }
  p.cyl(12, 7.1, -6, .34, 2.6, CREAM); p.ball(12, 9.7, -6, .45, .8, FLAME);
  for (let k = -4; k <= 4; k++) if (k) p.box(12 + k * 1.05 * .5, 4.4, -6, Math.abs(k) * 1.05, .25, .4, GOLD);     // the arms
  // the queue of fans in red shirts, the standing tables, more fans with doughnuts
  for (let k = 0; k < 5; k++) fan(p, -3.2 + k * 1.6, 10.6 + (k % 2) * .5, Math.PI, k === 3 ? WHITE : RED, false);
  for (const [x, z] of [[-11, 8], [11, 8], [-12, -4], [9, 13]]) {
    p.cyl(x, 0, z, .25, 3, NAVY); p.cyl(x, 3, z, 1.5, .12, RED); donut(p, x - .4, 3.15, z, .3); donut(p, x + .5, 3.15, z + .3, .3);
    p.cyl(x - .6, 3.12, z - .6, .16, .5, WHITE);
  }
  fan(p, -12.6, 8.3, Math.PI / 2); fan(p, -9.4, 8.4, -Math.PI / 2, WHITE); fan(p, 12.5, 8.2, -Math.PI / 2); fan(p, -12.5, -3.4, Math.PI / 2);
  fan(p, 10.4, 13.6, -Math.PI / 2); fan(p, 7.6, 13.2, Math.PI / 2, WHITE);
  // string lights from the roof to four poles, red flags, planters, palms
  for (const [x, z] of [[-15, 12], [15, 12], [-15, -12], [15, -12]]) {
    p.cyl(x, 0, z, .2, 8, NAVY); p.box(x + .9, 6.6, z, 1.8, 1.2, .08, RED); p.box(x + .9, 6.6, z + .01, .6, .6, .1, WHITE);
    for (let i = 1; i < 8; i++) { const t = i / 8, px = x * (1 - t) + Math.sign(x) * 7 * t, pz = z * (1 - t) + Math.sign(z) * 4 * t, sag = Math.sin(t * Math.PI) * 1.2;
      p.ball(px, 7.8 - sag + t * .2, pz, .35, .35, i % 2 ? LIGHT : 0xff8a8a); }
  }
  for (const x of [-6, 6]) { p.box(x, .16, 16, 3, .9, 1.2, RED); donut(p, x - .8, 1.1, 16, .45); donut(p, x + .8, 1.1, 16, .45); p.ball(x, 1, 16, 1.2, 1.1, GREEN); }
  for (const [x, z] of [[-16, 0], [16, 3]]) { p.cyl(x, 0, z, .6, 7, WOOD); for (let k = 0; k < 6; k++) { const a = k * 1.05; p.box(x + Math.cos(a) * 1.6, 6.8, z + Math.sin(a) * 1.6, 3.2, .2, .9, GREEN, a); } p.ball(x, 6.6, z, 1.4, 1, 0x6b4a2a); }
  p.tree(-8, -15, .8); p.tree(4, -15, .9);
}
export function donutsLive(group) {
  group.add(sign('הסופגניות של הפועל ספיר', { w: 11, h: 1.9, bg: '#d8262f', fg: '#ffffff', border: '#ffffff', font: '900 {px}px "Secular One", Rubik' }).at(0, 8.2, 7.3));
  group.add(sign('סופגנייה לכל אוהד · חנוכה שמח', { w: 7.6, h: 1, bg: '#ffffff', fg: '#d8262f', border: '#d8262f' }).at(0, 1.7, 6.38));
  group.add(sign('הרעיון של @eilam.lev99', { w: 2.8, h: .7, bg: '#13213b', fg: '#e8b323', border: '#e8b323' }).at(-6, .6, 16.64));
  group.add(sign('חנוכה שמח 🕎', { w: 4, h: 1, bg: '#e8b323', fg: '#13213b', border: '#13213b' }).at(12, 1.0, -4.45));
}
export const DONUTS_STAND = { key: 'donuts', name: 'הסופגניות של הפועל ספיר', draw: drawDonuts, live: donutsLive, top: 20 };
