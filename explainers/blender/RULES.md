# The laws of the 3D films (Michael, 30.12)

Checked by measurement, not by eye: `python3 explainers/blender/inspect3d.py story<id>` must say "clean" before the farm renders.
Sources: Blender manual (cloth, collisions), UCSD CSE169 on skinning, Blender Studio (mesh deform, dual quaternions), Garcia "Principles of Animation Physics" (SIGGRAPH 2012), the twelve principles.

## 1. Mesh: how polygons behave
1. **A living body is one skin** (`skin.py`): shapes on bones melt into one closed net of even quads. Never balls stuck together with visible seams. Built once, kept in `<name>.skin.npz`.
2. **Bending keeps volume**: dual quaternions, up to 4 bones a point, weights smoothed over the net. `inspect3d` allows 7% change. No joint may pinch.
3. **Cells follow the bend**: at least 3 rings of quads across every joint, 10 round the thinnest limb. A long soft limb (trunk, tail, neck) has 10+ joints, none turning more than about 35 degrees.
4. **A moving part on its own hinge is its own closed piece** (jaw, eyelid): never glue it into the skin, the skin tears into a web.
5. **What is on the skin belongs to it**: blush, dirt and spots are colours of the points; a smile, a rope or a tusk starts from the nearest point of the skin. Textures use the `rest` position so they do not swim.
6. **Thickness**: nothing is a sheet without thickness (ear, leaf, cloth, feather: SOLIDIFY). Hard things have a bevel. No two faces in the same plane.
7. **Soft or stiff, never in between by accident**: rigid (stone, peg, tusk) never bends; elastic (ear, trunk, belly) bends and returns; cloth (leaf, blanket) drapes and does not return; rope keeps its length.

## 2. Contact
1. **Nothing enters anything** (more than 12 mm). Bodies that hug or push are kept apart by a measured distance.
2. **Weight shows**: what lies on something follows its form (`drape.py`, `nature.Line`); the loop of a rope lies on the measured skin (`savanna.ring`).
3. **Feet on the ground do not slide**: `nature.gait` moves the foot back exactly as fast as the body goes; the body sinks as much as its legs need to reach.
4. **Everything stands in the world**: plants start under the ground, a stone has a third of it buried, a peg has a mound, feet leave dust. No object floats and none is just put on a plane.
5. Collisions in a simulation: a distance between the bodies, small steps (300+ a second), closed meshes with normals out, a limit on speed.

## 3. Motion
1. **Gravity by size**: `nature.gravity(height in the scene, height in life)`. Falls speed up (1, 3, 5, 7...), jumps are parabolas, a jump of height h stays 2*sqrt(2h/g) in the air. Big things move slowly.
2. **Nothing starts or stops at once**: anticipation, action, then loose parts (ears, tail, hair) arrive late, pass and settle: `nature.follow`.
3. **Force has a cause**: who pulls leans away and pushes with the legs; a tight rope is straight, a loose one lies on the ground; a peg that comes out lifts earth with it.
4. Paths are arcs. Squash keeps the volume (`nature.flat`). Something always breathes and blinks. A bird moves its head in jumps, an elephant never does.

## 4. World
1. **One height function** (`ground(x, y)`) and **one wind** for all of it.
2. **Three depths**: something near the lens, the stage, and a distance that gets lighter and bluer.
3. **The place tells the story**: trodden dust where he walked for years. Grass grows in clumps, thinner near a path.
4. Trees branch by r^2 = a^2 + b^2; scale is fixed by one thing of a known size.
5. One warm key light, cool sky for the shadows, a shadow touching every foot. The hero has the colour the background does not have.
6. Faces and the thing the voice speaks of stay between 6% and 60% of the height; captions live under them.

## People (31.12, after Michael turned down the first man)

- Never scale the eyes by pushing the skin round them (`person(eyes=)` stays 1.00 to 1.12 for the young): it swells the brow and hollows the cheeks. Bigger eyes come from the `eye-scale` targets.
- Look at every new face in clay first (front, three quarter, profile): no ridge over the brow, no shelf at the cheekbone, one soft line from cheek to jaw.
- The hairline is measured from the person's own ear (`haircut`, `pinna`): hair closes right above and behind it. Always render the back and the side.
- Hair, brows and lashes are strands (`strands`, `mk_hair`), with clumps; sculpted locks only for the old vet.
- Shoes are built round the person's own foot (`shoe`): about 2 cm longer than it, no more.
- Clothes: slack goes across the body, not down it (`across`), and the shirt rests on a smoothed chest.
- Men's hair is modern (Michael, 31.12): a fade with a sharp line and a long textured top (`textured`), never a smooth slicked helmet. Hair material stays mostly Principled: the pure hair shader lets back light through and a dark side looks bald.

## People, second round (31.12, afternoon)
- Measure before looking. `measure.py` puts a tape round the body, the trousers and the face; the bodies in `bodies.json` were fitted to the measures of real men (calf about 38 cm, thigh about 60 to 62, 7 to 7.5 heads tall). Never judge proportions by eye alone.
- The head has its own shape (`figure()`), so changing the body never changes the face.
- Trousers are cut by a tailor's numbers (`girths`: thigh, knee, hem in cm). Straight jeans: 60, 42, 37.
- The shoe is a body the trousers collide with (`Cloth.also`). `poke(person)` must print 0 before a render.
- What is under a coat stays under it (pushed inside after the simulation). Small dents in soft garments are ironed out.
- Arms hang almost straight, fingers close together and curl a little more towards the little finger, the thumb lies near the palm. No claws.
- Eyes: a clear cornea in front of the iris, a wet line on the lower lid. Skin: pores, uneven shine, colour that varies, all in rest coordinates. Beard and brows are real hairs.
- The man's hair is black. A hairline is never a ruler line, and the long top has no shelf over the clipped side.

## People in motion (1.1, learned from the film Michael sent)
- People act with their hands: `armto` / `reach` in story9012.py finds the arm for a hand target, and keeps the elbow beside the body and the forearm out of the belly (`body` must print about 0).
- A new shot about every two seconds, the camera low, near and never nailed down (`cam(hand=)`). One strong warm key, a cool edge, dark enough walls.
- Clothes are simulated while the film runs, each shot from its first frame; bare feet mean no shoe collision.
- A thing that is held is led by the fingers: `pinch` closes thumb and first finger on it, the arm is solved for that point, and the thing hangs from it and tips by its own weight (`s_glasses`). It comes off the ears forward first, then down.
- The message comes first (Michael, 1.1): watch the source fable to its very end, and write down its moral and its real-life part before writing a script. A fable without the turn to the viewer's own life is not finished.
- A smile needs more than the corners of the mouth: cheeks up, angles up, the upper lip lifted so the upper teeth show (`BIG` in shots9012.py). The teeth sit 6 mm lower than the base mesh puts them. Look at every expression big, in front, before filming it.
- A shadow can tell the truth about a person: `shadow` / `rise_sh` draw a snake's shadow behind someone, and `ghost` takes his own shadow away.

## Clothes on a body (1.1.2027)
- The body's net is very dense at three small points (chest, navel); a shirt cut from it keeps a point there that no ironing removes. `even()` in cast.py spreads the threads again and `membrane()` takes the points off the body the cloth feels. Look at every shirt from close before a final render.
- A snake's shadow: one column that leans in from behind its person, never a neck that goes out and comes back (it reads as two humps).
- Story flags come after `--`: `python3 story9012.py -- --list 57 --pct 45`; without it the whole film starts rendering.

## Michael's list for better 3D and sound (1.1.2027): go over it before every new fable
Already in the engine: rigged people with cloth that follows the body, cloth simulation, inverse kinematics (`reach`), blend shapes (faces), subdivision, subsurface scattering in the skin, cornea reflections, global illumination and refraction (Cycles), area and rim lights, measured proportions, emission (the ruler). Hair is real strands, which is better than hair cards.
Weak today, the work for the next film, in this order:
1. Set dressing: 15 to 25 props in a room, things that tell who lives there, nothing repeated; a view behind the window.
2. PBR: every material gets its own roughness map and normal map (wood, wall paint, cotton, denim, ceramic), not one flat value. Photoscanned CC0 textures (Poly Haven, ambientCG) once those hosts are allowed for the workspace.
3. High poly modelling: bevelled edges on every object, folds in curtains and bedding, modelled seams.
4. Light: one motivated key per set (window, lamp), a soft fill, a rim on every person; the background a stop darker than the face.
5. Colour grade: compare ACES with AgX on three stills of each set, one look for the whole film.
6. Physics simulation for everything that falls or hangs.
7. Procedural geometry for buildings (ledges, windows, spires) when a story goes outdoors.
Only for real-time games, no use in Cycles: GPU instancing as a speed trick (we do use instances for many copies), planar reflections (Cycles has true ones).
Sound: foley for every touch and step, sync points on words and cuts, two or three layers for each big hit, an ambience bed for every place that changes on the cut (`fable_sound_9012.py` has the first ones), mix levels (voice first, music about 10 dB under, effects between). "User gesture" belongs to web pages (sound starts after a tap), not to films.

Pronunciation: ינסו is sent to the voice plain, with no nikud (Michael, 1.1). With nikud the stress moved to the middle (yeNAsu). שרוך is sent as סְרוֹךְ and shown as שרוך.

## Eyes, old people, touch (2.1.2027, after Michael's notes on the snake film)
- Eyes come from `eyes.py`: a sunken concave iris with fibres, a dark soft rim, a soft pupil, a pink inner corner, and a window of light mirrored in the cornea. Call `eyes.glints()` after the camera is set in every frame, or the eyes look dead. The upper lid covers the top of the iris; white above it means fear.
- Old people's hair, brows, moustache and beard are strands (`elder.py`, `old=dict(tash=, beard=)`), never clay pieces.
- Arms are solved by `arm.py` only: real joints with real limits (elbow a hinge, wrist to 25 degrees in comfort, forearm turning 80, fingers one by one). Michael rejected the free solver of 2.1: a wrist bent at 90 and fingers in the air. `lay_on()` brings a hand to rest: the palm and every finger pad within about 5 mm of the surface, nothing inside. `way()` plays the movement and keeps it out of the other body in every frame. Read the printed pads and look from close before filming. Aim at the top of the shoulder, 3 to 4 cm outside the collar.
- Lashes grow from the real edge of the lid as it is now (`eyes.lid_line`), follow its arch and fan out; no dark painted line across the eye.
- Every fable gets its own people. Do not bring back a face from an earlier film as another person (Michael, 2.1).
- 9013, what really happened: a kind man cooked rice and called one pupil to fetch the pot; the pupil looked in and saw dirt on top; the teacher, who did not know, saw him eat.
