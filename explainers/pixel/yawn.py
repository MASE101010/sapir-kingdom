# "פיהוק": why we yawn and why it spreads. Usage: python3 yawn.py OUTDIR [--frames ...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px4 import Overlay, zoom, ease
import kit, headsec as hs
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
T_IN, T_CATCH, T_END, DUR = 4.0, 19.0, 29.6, 33.0
VES = [(196, 480), (190, 380), (176, 300), (150, 230), (150, 170), (170, 120)]     # blood on its way up to the brain
def yawn(u):
    """the shape of a yawn over its 0..1 course: a slow opening, a long hold, a quick close"""
    return ease(u / .35) * (1 - ease((u - .75) / .25))
def scene(t, jaw=0.0, air=0.0, heat=0.0, cool=0.0, mirror=0.0, show=True):
    tint = ((255, 120, 60), .30 * heat) if heat > cool else ((120, 190, 255), .30 * cool)
    p = hs.head(jaw=jaw, eye_shut=1.0 if jaw > .5 else 0, brain_tint=tint)
    if show:
        hs.path(p, VES, 4.0, kit.VES, .6)
        col = (255, 150, 140) if cool < .3 else (170, 210, 255)
        hs.pulses(p, VES, t, 6, .5 + .5 * jaw, col, 3)
    if air > 0:                                                            # a long cool breath in
        pts = [(-10, 330), (70, 326), (150, 330), (176, 380), (180, 480)]
        hs.pulses(p, pts, t, 12, .9, (170, 220, 255), 3.4)
    if mirror > 0 and int(t * 5) % 2:                                      # the parts of the brain that copy what we see
        for (cx, cy) in ((120, 130), (196, 120)):
            m = (np.hypot(hs.X - cx, hs.Y - cy) < 16) & p.masks['br']; p.img[m] = (255, 236, 140)
    return kit.big(p.img)
def frame_(t):
    if t < T_IN:
        j = yawn((t - .3) / 3.2)
        o = Overlay(scene(t, j, j > .4, show=False), S)
        if t < 3.6: o.title(392 - 100, 'למה מפהקים?', 'ולמה זה מדבק', size=74)
        return o
    if t < T_CATCH:
        s = t - T_IN; j = yawn((s - 5.0) / 6.0); heat = ease((s - 2.6) / 1.2) * (1 - ease((s - 8.6) / 2.0)); cool = ease((s - 8.6) / 2.0)
        o = Overlay(scene(t, j, j > .4, heat, cool), S); o.hud('ההשערה המובילה', 'play')
        o.label(170, 140, 214, 114, 'המוח', 'עובד הכי טוב כשהוא קריר', ease((s - .4) / .5) * (s < 2.4))
        o.label(170, 140, 214, 114, 'עייפים? משועממים?', 'המוח מתחמם מעט', ease((s - 2.7) / .5) * (s < 5.4))
        o.label(110, 330, 20, 392 - 60, 'פיהוק: שאיפה ארוכה', 'של אוויר קריר', ease((s - 5.8) / .5) * (s < 9.0), side='l')
        o.label(186, 380, 214, 392 - 60, 'מתיחת הלסת מזרימה', 'דם מקורר אל המוח', ease((s - 9.2) / .5) * (s < 12.6))
        if s > 12.8: o.title(392 - 100, 'כמו מאוורר קטן', 'למוח', size=74)
        return o
    if t < T_END:
        s = t - T_CATCH; j = yawn((s - 4.4) / 4.6)
        o = Overlay(scene(t, j, j > .4, mirror=ease((s - .6) / .5) * (s < 4.6)), S); o.hud('ולמה זה מדבק', 'play')
        o.label(124, 130, 214, 114, 'רואים מישהו מפהק?', 'המוח מחקה אותו', ease((s - .8) / .5) * (s < 4.4))
        o.label(110, 330, 20, 392 - 60, 'בערך חצי מהאנשים', 'מפהקים רק מלראות את זה', ease((s - 4.6) / .5) * (s < 8.4), side='l')
        if s > 8.6: o.title(392 - 100, 'פיהקתם עכשיו?', 'תכתבו בתגובות', size=74)
        return o
    return kit.endcard(END0, t - T_END, 'שלחו למישהו', 'ותראו אם הוא מפהק', S, size=70)
END0 = scene(0, 0)
sy = kit.music(DUR, T_END, 5, lambda t0: True, bpm=104)
for t0, d in ((.3, 3.2), (T_IN + 5.0, 6.0), (T_CATCH + 4.4, 4.6)):
    sy.sweep(t0, d * .5, 180, 420, .03, .5); sy.sweep(t0 + d * .5, d * .5, 420, 150, .03, .5)
kit.run('yawn', frame_, DUR, sy, 'y')
