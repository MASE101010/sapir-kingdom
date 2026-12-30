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
