// הפלאפל של בית"ר: day 48 (@mgmgmgkhs, "שיהיה גם מסעדה לבית״ר"). A yellow-and-black falafel and shawarma house near
// בית"ר ארנה: a long counter hall with a serving window, a shawarma spit turning behind the glass, a fryer bubbling with
// falafel balls, a giant pita stuffed with falafel and salad on the roof (seen from far away), standing tables with fans
// in yellow shirts, a striped awning, a menorah on the corner for Hanukkah, a queue at the window, a delivery bike, palms.
// Small lot (r 18), front toward +z.
import { sign } from '../sign.js';
const YEL = 0xf2c418, BLACK = 0x1b1d21, CREAM = 0xfff6e6, GOLD = 0xe8b323, GLASS = 0x8fc3d8, WOOD = 0x8a6240, PAVE = 0xe5dccb,
  GRASS = 0x86c766, SKIN = 0xe2b48f, WHITE = 0xf7f7f2, STEEL = 0xb8bec6, GREEN = 0x4f9a43, PITA = 0xe8c48a, FALAFEL = 0x8a5a24,
  TOMATO = 0xd8452f, LIGHT = 0xffe9a8;

function fan(p, x, z, rot, shirt = YEL) {
  p.at(x, z, rot);
  p.box(-.3, 0, 0, .45, 1.4, .5, 0x2a3550); p.box(.3, 0, 0, .45, 1.4, .5, 0x2a3550);
  p.box(0, 1.4, 0, 1.2, 1.4, .8, shirt); p.box(0, 1.6, .42, .6, .5, .02, shirt === YEL ? BLACK : YEL);      // the shirt's stripe
  p.box(0, 2.8, 0, .9, .9, .9, SKIN); p.box(0, 3.6, 0, .95, .25, .95, 0x4a3020);
  p.box(.7, 2.1, .5, .35, .35, .7, SKIN); p.box(.7, 2.3, .95, .5, .35, .35, PITA); p.at(0, 0, 0);            // holding a pita
}
function standTable(p, x, z) {
  p.cyl(x, 0, z, .25, 3, BLACK); p.cyl(x, 3, z, 1.5, .12, YEL); p.cyl(x - .5, 3.12, z, .35, .1, WHITE); p.cyl(x + .5, 3.12, z + .3, .35, .1, WHITE);
  p.box(x + .45, 3.2, z + .3, .5, .3, .3, PITA); p.cyl(x - .6, 3.12, z - .5, .15, .5, 0x3a8a3a);           // plates, a pita, a drink
}
export function drawFalafel(p) {
  p.at(0, 0, 0);
  // the ground: lawn, a pavement plaza, yellow and black stripes to the window
  p.box(0, 0, 0, 36, .08, 36, GRASS); p.box(0, .08, 5, 34, .08, 24, PAVE);
  for (let x = -12; x <= 12; x += 2) p.box(x, .16, 1.4, 2, .04, 1.2, (x / 2) % 2 ? YEL : BLACK);
  // the hall: one tall storey, black base, cream walls, a yellow band and a black roof edge
  p.box(0, .16, -7, 26, 1, 11, BLACK); p.box(0, 1.16, -7, 26, 7, 11, CREAM); p.box(0, 8.16, -7, 26.6, 1.2, 11.6, YEL); p.box(0, 9.36, -7, 27, .4, 12, BLACK);
  for (let x = -12; x <= 12; x += 3) p.box(x, 8.2, -1.35, 1.5, 1.1, .1, BLACK);                              // the band is striped
  // the serving window: a wide opening, a steel counter, menu boards above, the striped awning
  p.box(0, 3.2, -1.5, 14, 3.6, .2, 0x2a2a30); p.box(0, .16, .9, 14.6, 3.0, 1.6, STEEL); p.box(0, 3.16, .9, 15, .2, 1.9, 0xd0d4da);
  for (const x of [-7.4, 7.4]) p.box(x, 1.16, -1.4, .5, 6, .5, BLACK);
  for (let x = -7; x <= 7; x += 1.4) p.box(x, 7.3, .6, 1.4, .3, 4.4, Math.round((x + 7) / 1.4) % 2 ? YEL : BLACK, 0);
  p.box(0, 6.9, 2.8, 14.6, .6, .2, YEL);
  // behind the window: the shawarma spit (a turning cone of meat), the fryer with falafel balls, the cook
  p.box(-4.5, .16, -.6, 2, 2.6, 1.4, STEEL); p.cyl(-4.5, 2.76, -.6, .12, 3.6, STEEL); p.cone(-4.5, 2.9, -.6, 1.1, 2.8, 0xa85a2a); p.ball(-4.5, 6.0, -.6, .4, .3, STEEL);
  p.box(-3.1, 2.76, -.6, .3, 2.4, 1.2, 0xd8742a);                                                                  // the heater glowing beside it
  p.box(2.5, .16, -.6, 3.4, 2.6, 1.4, STEEL); p.box(2.5, 2.76, -.6, 3, .3, 1.2, 0x6a4a1a);
  for (let k = 0; k < 9; k++) p.ball(1.4 + (k % 3) * 1.1, 2.95, -.95 + Math.floor(k / 3) * .4, .45, .45, FALAFEL);
  fan(p, 5.6, -.6, 0, WHITE); p.cyl(5.6, 3.8, -.6, .8, .9, WHITE);                                       // the cook's hat
  for (const [x, c] of [[-1, TOMATO], [0, GREEN], [1, 0xf0e0a0], [2.4, 0xb04aa0], [3.6, 0xf2c418]]) p.box(x - 1, 3.36, .9, .9, .35, .7, c);   // the salads on the counter
  // the corner tower on the east, with the menorah on top for Hanukkah
  p.box(15, .16, -7, 5, 12, 5, BLACK); p.box(15, 12.16, -7, 5.6, .6, 5.6, YEL);
  for (const y of [3, 7]) { p.box(15, y, -4.45, 2, 2, .2, GLASS); p.box(17.55, y, -7, .2, 2, 2, GLASS); }
  p.box(15, 12.76, -7, 4.4, .4, .6, GOLD); p.cyl(15, 12.76, -7, .3, 1.6, GOLD);
  for (let k = -4; k <= 4; k++) { const x = 15 + k * .5, h = k === 0 ? 2.6 : 1.8; p.cyl(x, 13.16, -7, .1, h, GOLD); p.cyl(x, 13.16 + h, -7, .12, .4, CREAM); p.ball(x, 13.66 + h, -7, .18, .3, 0xffb020); }
  // the giant pita on the roof: a half pocket stuffed with falafel balls, salad and a drip of tahini
  p.box(-2, 9.76, -7, 9, .6, 6, BLACK);
  p.at(-2, -7, 0); p.ball(0, 12.6, 0, 7.5, 5, 0xf0d3a0); p.box(0, 10.2, 0, 14, .7, 5.4, 0xf0d3a0);
  for (let k = 0; k < 7; k++) p.ball(-4.5 + k * 1.5, 16 + (k % 2) * .8, .4, 1.6, 1.6, FALAFEL);
  for (let k = 0; k < 6; k++) p.ball(-3.6 + k * 1.5, 17.4, -.6, 1.1, .7, k % 2 ? GREEN : TOMATO);
  p.ball(0, 18.2, .6, 3.2, .6, 0xf3ead2); p.ball(1.5, 16.6, 2.6, .5, 1.4, 0xf3ead2); p.at(0, 0, 0);
  // the queue at the window and the standing tables with fans
  for (let k = 0; k < 4; k++) fan(p, -5.5 + k * 1.6, 4.4 + (k % 2) * .5, Math.PI, k === 2 ? BLACK : YEL);
  for (const [x, z] of [[-11, 7], [-11, 12.5], [11, 7], [11, 12.5], [0, 13]]) standTable(p, x, z);
  fan(p, -12.6, 7.4, Math.PI / 2); fan(p, -9.5, 12.8, -Math.PI / 2, BLACK); fan(p, 12.5, 7.2, -Math.PI / 2); fan(p, 1.5, 13.2, -Math.PI / 2);
  for (const [x, z] of [[-11, 7], [11, 12.5]]) { p.cyl(x, 3.2, z, .12, 2.2, STEEL); p.cone(x, 5.4, z, 3.4, 1, x < 0 ? YEL : BLACK); }
  // the delivery bike, palms, planters, lamps, flags of בית"ר
  p.at(14, 13, .5); p.cyl(0, 0, -1, .9, .25, BLACK); p.cyl(0, 0, 1, .9, .25, BLACK); p.box(0, .9, 0, .25, .25, 2.2, YEL);
  p.box(0, 1.6, -.9, .2, 1.2, .2, BLACK); p.box(0, 2.2, -.9, 1.4, .15, .15, STEEL); p.box(0, 1.2, .9, 1.4, 1.2, 1.2, YEL); p.box(0, 2.4, .9, 1.5, .1, 1.3, BLACK); p.at(0, 0, 0);
  for (const [x, z] of [[-16, 14], [16, 3], [-16, 2]]) { p.cyl(x, 0, z, .6, 7, WOOD); for (let k = 0; k < 6; k++) { const a = k * 1.05; p.box(x + Math.cos(a) * 1.6, 6.8, z + Math.sin(a) * 1.6, 3.2, .2, .9, GREEN, a); } p.ball(x, 6.6, z, 1.4, 1, 0x6b4a2a); }
  for (const x of [-5, 5]) { p.box(x, .16, 16.5, 3, .9, 1.2, BLACK); p.ball(x - .8, 1, 16.5, 1.2, 1, YEL); p.ball(x + .8, 1, 16.5, 1.2, 1, TOMATO); p.ball(x, 1, 16.5, 1.2, 1.1, GREEN); }
  for (const x of [-14, 8]) { p.cyl(x, 0, 16, .2, 6, BLACK); p.ball(x, 5.8, 16, .8, .8, LIGHT); }
  for (const x of [-15.5, 10]) { p.cyl(x, 0, -14, .2, 10, STEEL); p.box(x + 1.6, 8, -14, 3, 1.8, .1, YEL); p.box(x + 1.6, 8, -13.95, 3, .6, .1, BLACK); }
  p.tree(4, -15, .8); p.tree(-6, -15, .9);
}
export function falafelLive(group) {
  group.add(sign('הפלאפל של בית״ר', { w: 12, h: 2.2, bg: '#1b1d21', fg: '#f2c418', border: '#f2c418', font: '900 {px}px "Secular One", Rubik' }).at(0, 8.75, -1.2));
  group.add(sign('פלאפל אלופים · שווארמה · צ׳יפס צהוב', { w: 9, h: 1.1, bg: '#f2c418', fg: '#1b1d21', border: '#1b1d21' }).at(0, 5.6, -1.3));
  group.add(sign('הרעיון של @mgmgmgkhs', { w: 4.2, h: 1, bg: '#1b1d21', fg: '#f2c418', border: '#f2c418' }).at(-10.5, 3.4, -1.38));
  group.add(sign('חנוכה שמח 🕎', { w: 4, h: 1, bg: '#e8b323', fg: '#1b1d21', border: '#1b1d21' }).at(15, 10.4, -4.3));
  group.add(sign('משלוחים ⚽', { w: 1.4, h: .9, bg: '#f2c418', fg: '#1b1d21', border: '#1b1d21' }).at(14.5, 2.1, 13.95));
}
export const FALAFEL_HOUSE = { key: 'falafel', name: 'הפלאפל של בית״ר', draw: drawFalafel, live: falafelLive, top: 19 };
