// המסעדה של עילם: day 47 (@eilam.lev99, "מסעדה ליד המגרש של הפועל ספיר ואני היה הבעלים"; @ilayhameleh asked for a
// Michelin one). A fancy red-and-black restaurant near הפועל ארנה: a two-storey dining hall with tall arched windows, a
// rooftop terrace with a red awning and string lights, a glass kitchen where you watch the chef, a big ball on the corner
// tower, an outdoor terrace with round tables and fans in red shirts eating, a scarf-striped carpet to the door, the
// owner's golden star plaque, a scooter for deliveries, palm trees and planters. Small lot (r 18), front toward +z.
import { sign } from '../sign.js';
const RED = 0xc8102e, BLACK = 0x1b1d21, CREAM = 0xfff6e6, GOLD = 0xe8b323, GLASS = 0x8fc3d8, WOOD = 0x8a6240, PAVE = 0xe5dccb,
  GRASS = 0x86c766, SKIN = 0xe2b48f, WHITE = 0xf7f7f2, STEEL = 0xb8bec6, GREEN = 0x4f9a43, LIGHT = 0xffe9a8;

function fan(p, x, z, rot, shirt = RED, sitting = true) {
  p.at(x, z, rot); const y = sitting ? .9 : 0;
  if (sitting) { p.box(-.3, .9, .5, .45, .45, 1, 0x2a3550); p.box(.3, .9, .5, .45, .45, 1, 0x2a3550); p.box(-.3, 0, .95, .4, .9, .4, 0x2a3550); p.box(.3, 0, .95, .4, .9, .4, 0x2a3550); }
  else { p.box(-.3, 0, 0, .45, 1.4, .5, 0x2a3550); p.box(.3, 0, 0, .45, 1.4, .5, 0x2a3550); }
  p.box(0, y + .5, 0, 1.2, 1.4, .8, shirt); p.box(0, y + 1.9, 0, .9, .9, .9, SKIN); p.box(0, y + 2.7, 0, .95, .25, .95, 0x4a3020);
  p.box(.7, y + 1.2, .5, .35, .35, .7, SKIN); p.at(0, 0, 0);
}
function table(p, x, z, guests) {
  p.cyl(x, 0, z, .3, 1.5, BLACK); p.cyl(x, 1.5, z, 2.4, .12, WHITE); p.cyl(x, 1.62, z, .5, .1, GOLD);                 // a round table, cloth, a candle dish
  p.cyl(x, 1.72, z, .14, .5, CREAM); p.ball(x, 2.2, z, .16, .22, 0xffb020);
  for (let k = 0; k < guests; k++) { const a = k * Math.PI * 2 / guests + .4, gx = x + Math.sin(a) * 1.9, gz = z + Math.cos(a) * 1.9;
    p.box(gx, 0, gz, .9, .9, .9, RED); fan(p, gx, gz, a + Math.PI, k % 3 === 2 ? 0x13213b : RED);
    p.cyl(x + Math.sin(a) * .8, 1.62, z + Math.cos(a) * .8, .55, .06, WHITE); p.ball(x + Math.sin(a) * .8, 1.66, z + Math.cos(a) * .8, .35, .18, 0xd8452f); }
}
export function drawRestaurant(p) {
  p.at(0, 0, 0);
  // the ground: lawn, a pavement plaza in front, a red carpet with black stripes to the door
  p.box(0, 0, 0, 36, .08, 36, GRASS); p.box(0, .08, 6, 34, .08, 22, PAVE);
  p.box(0, .16, 10, 3.2, .04, 12, RED); for (let z = 5; z <= 15; z += 2.5) p.box(0, .2, z, 3.2, .02, .5, BLACK);
  // the dining hall: cream walls, a black base, a red band, two storeys
  p.box(0, .16, -7, 24, 1, 12, BLACK); p.box(0, 1.16, -7, 24, 9, 12, CREAM); p.box(0, 10.16, -7, 24.6, 1.1, 12.6, RED); p.box(0, 11.26, -7, 25, .4, 13, BLACK);
  p.box(0, 5.4, -7, 24.3, .4, 12.3, RED);                                                                                  // the band between the storeys
  // tall arched windows on the front, two rows
  for (const x of [-9, -5.4, 5.4, 9]) { p.box(x, 1.6, -.95, 2.4, 3.4, .2, GLASS); p.ball(x, 4.3, -.95, 2.4, 1.4, GLASS); p.box(x, 1.4, -.8, 2.9, .3, .4, BLACK);
    p.box(x, 6.2, -.95, 2.4, 2.8, .2, GLASS); p.ball(x, 8.4, -.95, 2.4, 1.2, GLASS); p.box(x - 1.35, 1.6, -.85, .3, 7.6, .3, BLACK); p.box(x + 1.35, 1.6, -.85, .3, 7.6, .3, BLACK); }
  // the door: double, gold handles, a red canopy with poles, two potted trees
  p.box(0, .16, -.9, 3.6, 4.6, .3, BLACK); p.box(-.85, .4, -.7, 1.5, 4, .1, 0x5a2a20); p.box(.85, .4, -.7, 1.5, 4, .1, 0x5a2a20);
  p.box(-.2, 2.2, -.6, .12, .8, .12, GOLD); p.box(.2, 2.2, -.6, .12, .8, .12, GOLD);
  p.box(0, 5.0, 1.4, 4.6, .35, 4.8, RED); for (const x of [-2.1, 2.1]) p.cyl(x, .16, 3.6, .18, 4.9, GOLD);
  for (const x of [-3.4, 3.4]) { p.box(x, .16, .8, 1.2, 1.1, 1.2, BLACK); p.cyl(x, 1.26, .8, .25, 1.4, WOOD); p.ball(x, 2.3, .8, 2, 2, GREEN); }
  // the glass kitchen on the east side: you see the chef, the stove and the pots
  p.box(15, .16, -6, 6, 6, 9, BLACK); p.box(12.1, .7, -6, .15, 4.5, 8, GLASS); p.box(15, 6.16, -6, 6.4, .4, 9.4, RED);
  p.box(15, .16, -3, 4.5, 2.6, 1.2, STEEL); for (const x of [13.8, 15.2, 16.6]) { p.cyl(x, 2.76, -3, .9, .8, STEEL); p.ball(x, 3.5, -3, .6, .3, 0xffffff); }
  fan(p, 15, -5, Math.PI, WHITE, false); p.cyl(15, 3.3, -5, .9, 1.1, WHITE); p.ball(15, 4.3, -5, 1.1, .7, WHITE);           // the chef and his tall hat
  p.box(15, .16, -9.8, 5, 4, .4, STEEL); for (const y of [1.2, 2.4, 3.4]) p.box(15, y, -9.5, 4.6, .1, .6, 0xd0d4da);
  p.cyl(17.2, 6.56, -8, 1, 3, STEEL); p.cone(17.2, 9.56, -8, 1.4, .8, STEEL);                                                 // the chimney
  // the corner tower on the west with a giant football on top
  p.box(-15, .16, -6, 5.6, 14, 5.6, RED); p.box(-15, 14.16, -6, 6.2, .6, 6.2, BLACK);
  for (const y of [3, 7, 11]) { p.box(-15, y, -3.15, 2, 2, .2, GLASS); p.box(-17.85, y, -6, .2, 2, 2, GLASS); }
  p.ball(-15, 14.8, -6, 5, 5, WHITE); for (let k = 0; k < 10; k++) { const a = k * 1.9, b = (k % 3) * .55 + .3;
    p.ball(-15 + Math.cos(a) * Math.cos(b) * 2.3, 17.3 + Math.sin(b) * 2.3 - .6, -6 + Math.sin(a) * Math.cos(b) * 2.3, 1.2, 1.2, BLACK); }
  // the rooftop terrace: a red awning, a glass railing, string lights, tables
  p.box(0, 11.66, -7, 23, .15, 11, WOOD); p.box(0, 11.8, -1.6, 23, 1.2, .15, GLASS); p.box(-11.5, 11.8, -7, .15, 1.2, 11, GLASS); p.box(11.5, 11.8, -7, .15, 1.2, 11, GLASS);
  for (const x of [-10, 10]) for (const z of [-11.5, -2.5]) p.cyl(x, 11.8, z, .25, 4, BLACK);
  for (let x = -10; x <= 10; x += 2.5) p.gable(x, 15.6, -7, 2.5, 1.4, 10, x / 2.5 % 2 ? WHITE : RED);
  for (let x = -10; x <= 10; x += 1.25) { p.ball(x, 15.2, -2.6, .35, .35, LIGHT); p.ball(x, 15.2, -11.4, .35, .35, LIGHT); }
  for (const [x, z] of [[-6, -5], [0, -9], [6, -5]]) { p.cyl(x, 11.8, z, .25, 1.4, BLACK); p.cyl(x, 13.2, z, 2, .1, WHITE); p.cyl(x, 13.3, z, .4, .4, 0xd8452f);
    for (const dx of [-1.5, 1.5]) { p.box(x + dx, 11.8, z, .8, .8, .8, RED); fan(p, x + dx, z, dx > 0 ? -Math.PI / 2 : Math.PI / 2, RED); p.at(0, 0, 0); } }
  // the terrace in front: round tables full of fans, umbrellas
  table(p, -9.5, 6, 4); table(p, 9.5, 6, 4); table(p, -9.5, 12.5, 3); table(p, 9.5, 12.5, 3);
  for (const [x, z] of [[-9.5, 6], [9.5, 6], [-9.5, 12.5], [9.5, 12.5]]) { p.cyl(x, 2.3, z, .15, 2.4, STEEL); p.cone(x, 4.7, z, 5, 1.3, (x + z) % 2 ? RED : BLACK); }
  // a waiter carrying a tray, a man at the door reading the menu board
  fan(p, -5, 9, 0.5, WHITE, false); p.cyl(-4.3, 2.6, 9.7, 1.5, .1, STEEL); p.ball(-4.3, 2.7, 9.7, 1, .5, 0xd9963e);
  p.box(3.2, .16, 3.5, .2, 2.2, .2, BLACK); p.box(3.2, 1.6, 3.5, 1.6, 2, .25, BLACK); fan(p, 3.2, 5.2, Math.PI, 0x13213b, false);
  // the delivery scooter in red and black
  p.at(13, 13, -.4); p.box(0, .5, 0, .8, .8, 2.6, RED); p.cyl(0, 0, -1.1, 1, .3, BLACK); p.cyl(0, 0, 1.1, 1, .3, BLACK);
  p.box(0, 1.3, -.9, .6, 1.2, .3, BLACK); p.box(0, 2.4, -.9, 1.6, .15, .15, STEEL); p.box(0, 1.3, .7, 1.4, 1.2, 1.2, RED); p.box(0, 2.5, .7, 1.5, .1, 1.3, BLACK); p.at(0, 0, 0);
  // palm trees, planters, lamps, a bench, flags of הפועל on poles
  for (const [x, z] of [[-16, 12], [16, 4], [-16, 2], [-3, 16]]) { p.cyl(x, 0, z, .6, 7, WOOD); for (let k = 0; k < 6; k++) { const a = k * 1.05; p.box(x + Math.cos(a) * 1.6, 6.8, z + Math.sin(a) * 1.6, 3.2, .2, .9, GREEN, a); } p.ball(x, 6.6, z, 1.4, 1, 0x6b4a2a); }
  for (const x of [-6, 6]) { p.box(x, .16, 16.5, 3, .9, 1.2, BLACK); p.ball(x - .8, 1, 16.5, 1.2, 1, 0xd8452f); p.ball(x + .8, 1, 16.5, 1.2, 1, 0xf2b632); p.ball(x, 1, 16.5, 1.2, 1.1, GREEN); }
  for (const x of [-13, 13]) { p.cyl(x, 0, 16, .2, 6, BLACK); p.ball(x, 5.8, 16, .8, .8, LIGHT); }
  for (const x of [-15.5, 15.5]) { p.cyl(x, 0, -14, .2, 10, STEEL); p.box(x + (x > 0 ? -1.6 : 1.6), 8, -14, 3, 1.8, .1, RED); p.box(x + (x > 0 ? -1.6 : 1.6), 8, -13.95, 3, .6, .1, BLACK); }
  p.box(-11, .16, -15, 4, .5, 1.2, WOOD); p.box(-11, .66, -15.5, 4, 1, .2, WOOD);
  p.tree(11, -15, .9); p.tree(-3, -15, .8);
}
export function restaurantLive(group) {
  group.add(sign('המסעדה של עילם', { w: 13, h: 2.4, bg: '#c8102e', fg: '#ffffff', border: '#1b1d21', font: '900 {px}px "Secular One", Rubik' }).at(0, 8.2, -.6));
  group.add(sign('מסעדת הפועל · כוכב הזהב של המלך ⭐', { w: 8, h: 1.2, bg: '#1b1d21', fg: '#e8b323', border: '#e8b323' }).at(0, 5.6, 3.85));
  group.add(sign('הבעלים: @eilam.lev99', { w: 4.2, h: 1, bg: '#e8b323', fg: '#1b1d21', border: '#1b1d21' }).at(-3.4, 3.3, -.55));
  const menu = sign('תפריט: שניצל אלופים · צ׳יפס אדום', { w: 1.5, h: 1.9, bg: '#1b1d21', fg: '#ffffff', border: '#c8102e' }); menu.position.set(3.2, 2.6, 3.65); group.add(menu);
  group.add(sign('משלוחים ⚽', { w: 1.4, h: .9, bg: '#c8102e', fg: '#ffffff', border: '#1b1d21' }).at(13, 2.1, 13.62));
}
export const RESTAURANT = { key: 'restaurant', name: 'המסעדה של עילם', draw: drawRestaurant, live: restaurantLive, top: 18 };
