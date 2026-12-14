# Pixel science engine (px4)

Videos in the "8-bit science" style, made only with code. Michael's bar (14.12): better than the reference reel,
4K, an anatomically believable subject, crisp readable Hebrew.

## How it works
1. **Model, don't paint.** Every object is a height field (how far each pixel rises toward the viewer) added to a
   shared z-buffer (`HF.add`). Shapes come from polygons, capsules, tubes along curves, gaussian bumps and
   `inflate(mask, R)`. Anatomy is built from its real parts (the ear: helix, antihelix with two crura, scapha,
   triangular fossa, concha, tragus, antitragus, lobule, canal; the hand: forearm, back with knuckles and tendons,
   thumb, index with creases and nails, three curled fingers).
2. **One light, real physics** (`HF.render`): Lambert from the normals, cast shadows marched across the height
   field, ambient occlusion from the local height deficit, specular for glossy materials.
3. **Pixel-art finish:** the light is quantised into each material's hue-shifted ramp (5 to 7 tones), a 3x3 median
   removes speckles, outlines appear only at depth jumps (darkest tone on the shadow side).
4. **Crisp overlay** (`Overlay`): titles, labels with leader lines and the time HUD are drawn at output resolution
   with Rubik (fonts/), never pixelated. Sizes are in 1080p units, so 4K and Full HD look the same.
5. Native canvas 270x480, nearest-neighbour upscale: `--scale 8` = 2160x3840 (4K), `--scale 4` = 1080x1920.

## Files
- `px4.py` the engine. `px3.py` flat cel painting helpers (used for the layered cross sections).
- `head4.py` the outdoor close-up (head, ear, hand with swab, towel). `python3 head4.py OUT` writes look-dev stills.
- `hand3.py` the hand: a skeleton in centimetres (bone lengths, joint angles, thumb by inverse kinematics, nails on the
  dorsal side), projected from any side as 3D capsules. Poses: pen, fist, relaxed. Never draw a hand as a 2D shape again
  (Michael, 14.12: "this is not what a normal hand looks like, and not in these directions").
- `face3.py` (work in progress) the head in 3D: signed-distance volumes for skull, jaw, nose, lips, ears, hair; eyes as
  real balls (iris = the part facing the gaze, lids = outside the opening angles); expressions calm, shock, pain, worry,
  happy; any yaw from profile (0) to front (90). Still to fix: the far brow and eye bulge past the silhouette at 3/4,
  the nose is heavy, hair is a smooth cap, the smile.
- `ear4.py` the video "מה קורה באוזן כשמנקים עם מקלון". `python3 ear4.py OUT --frames 1.5,9` for stills.

## Rules learned from Michael
- Real proportions (a hand is about as long as the face; an ear spans brow to nose base).
- Check every scene zoomed in before rendering; look at stills, fix, then render.
- No voice needed: the labels carry the story, so these cost no ElevenLabs credits.

## Character look (learned 14.12 from two more reference reels: brain freeze, push-ups)
- Characters are **ink and cel**, like manhwa panels in pixels: a near-black warm ink line around every silhouette
  (lit side too), and ink in the grooves (eyelids, nostril, mouth, the inside of the ear, between fingers, jaw).
  In px4: `render(ink=(30, 14, 16), crease=1.15)`; creases are found from the concavity of the height field.
- Skin uses few tones: base, one warm shadow, a deep tone for holes, a small highlight. Shadow shapes are graphic
  (under the jaw, under the nose, eye socket, cast shadow of the hand), not soft gradients.
- Hair is a dark mass with a few lighter streaks that follow the growth direction, and a clumped silhouette.
- Eyes carry the expression: a thick upper lid line, visible white, iris with a 1 px highlight, brow close to the eye.
- Dither only where a shadow fades into light or for an x-ray / see-through effect, never as general texture.
- Backgrounds are quiet and low contrast (walls, floor, dusk) so the character reads first; the day meadow is the
  exception for outdoor topics.
- Staging: the character acts out the topic in the first second (hands to the head, a push-up), three-quarter views
  when the face matters, then the camera dives into the cross section. Every label has a second line in colour with
  a number or status ("CLEANUP: +16 / 16 CLEARED"), and a progress bar under the day counter.

## Social safe zone (Michael, 14.12: "all the text gets cut by the apps' UI")
Every title, label, HUD and the subject of the shot stays inside `px4.SAFE` (native 16..222 x 66..358, that is
64..888 x 264..1432 on a 1080x1920 frame): clear of the top bar, the caption and audio rows at the bottom and the
button column on the right of Reels / TikTok / Shorts. Check with `--safe` (tints the unsafe area) before rendering.
Cross sections keep their key anatomy (here: the eardrum) left of x = 222.

## What the reference does (measured 15.12 on the @8bit_sciences leg frame) and how px4 now does it

- Native canvas 135x240 (the pixel grid repeats every 5.33 px on a 720 px frame), half of ours: `render(down=2)` shades a
  half-size copy of the scene and repeats each pixel, so scenes stay authored at 270x480.
- Four or five tones per material, not a smooth ramp: one wide flat base, a narrow shade band on the side away from the
  light, a narrow highlight streak along ridges (shin, tendons), a dark red-brown outline. `mat(levels=[...])` sets the
  thresholds by hand; `dither` only softens the border between two bands.
- The outline is dark on the shadow side and a lighter tone on the lit side (`rim=True`); the light comes from the lamp,
  upper right, so the cast shadow falls lower left.
- A body part starts from its contour (traced from anatomy), then forms are raised inside it: calf belly, shin crest,
  ankle bones, tendons. The silhouette is what makes it read.
- Still weaker than the reference: toes (they read as a block), veins and tendon drawing on the foot, the section art.

## Fourteen differences found against the reference leg (15.12) and the rule each one became

1 silhouette: a limb is its axis plus the measured half-width to each side (`HF.limb`), never a tube. 2 highlight: a narrow
streak from specular light on a ridge (shin crest, tendons), base tone capped below the highlight threshold (`lit=.86`).
3 ankle: narrow, with the bone as a bump and a hollow beside the heel cord. 4 heel: part of the width profile. 5 toes: five
separate cylinders, dark lines drawn between them, small nails. 6 blanket: fold ridges running to the hem. 7 hem: its own
lighter material with a stitch line. 8 sheet: few long wrinkles, darker greyer ramp. 9 shadows: blurred occlusion (`soft`)
so the dither can draw a penumbra; the blanket shades the top of the leg. 10 lamp: three tones and a dithered halo.
11 clock: pixel digits on the same grid, not a font. 12 room: table top, drawer, the lit rim of the mattress.
13 framing: the subject fills the frame; only text has to stay in the safe zone. 14 outline: dark on the shadow side,
a lighter tone on the lit side.
