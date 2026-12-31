# No two parts through each other in robot mode

Everything here serves one rule: car panels, wheels, doors, frame and armour never pass through anything, in any motion.

What the game reads
- `yield.json` -> `mkjs.py` -> `src/08m-yield-data.js`: panels, wheels and shoulders that slide or swing out of the way at a joint angle, fixed
  moves, joint limits. Played by `src/19a-panel-yield.js`.
- `clear.json`: small joint changes per clip frame (Chugo, Slabshot, mass-production units), added to the Blender bake by `tools/motion-blender/mkjs.py`.
- `room.json`: per clip frame, how far the trunk may turn towards the opponent (left, right) before something crosses; same script, used in `src/19-pose-transform.js`.

How they are made (paths at the top of the scripts point at a scratch folder `S`; Blender's python `bpy`/`mathutils` is needed)
1. `isect.js page.html out.json types...` dumps each robot standing. The page must be a build without the `yieldInit(...)` loop.
2. `solve.py group i/n seconds pass` (passes 0-4; groups speed, mixer, g) finds the smallest joint changes that clear every frame; `mid.py group i/n` does the same
   for the moments between two samples; `solst.py` shows what is left.
3. `mkclear.py group` writes `clear.json`; `room.py body i/n` + `mkroom.py` write `room.json`; then run `tools/motion-blender/mkjs.py`.
4. Check in the real game code: `fd.js page out.json type clips N` or `fd.js page out.json type live SECONDS foe SEED`, then `fchk.py` and `fcrep.py`.

After any change to a panel, armour piece or joint body: repeat from 1. Allowed contacts are only mounts set into the body they sit on
(wheel arm on the back plate, joint balls in their sockets).

Moving: `fd.js page out.json type loco 0_.9_-.9` and `... type rstr 1_.5_-1` (also in `fdw.js` with the weapon out). `evalall.py group i/n [clips]` tests every solved frame again after a change of `yield.json`; `room.py body i/n clip,clip` measures only these clips.

## Attack chains (V339)

`fd.js` / `fdw.js` mode `atkf`, argument `distance_run[_part/parts]` (e.g. `3_0_0/4` near and standing, `9_1_0/4` far and out of a run): plays every chain through
the game's own `stepFighter`. `gl.py` lists each touching frame, `ang.py` the joint angles in those frames, `grid.py` a pair over a grid of one joint's angles.

## Blows that carry their own steps (V459)

Clips from `tools/motion-blender/combat.py` (body, way over the ground, steps), played by `src/15e-own-steps.js`. `fd.js` / `fdw.js` mode `atkf` takes a chain as fourth part
(`4.4_0_0/1_gF1+gF2+gF3`, `~` in front: from the stand turned round); `fd.js` mode `vic` (`4.4_gF1+gF2+gF3`) records the one who is hit.
To solve only new clips: `ONLY=gF1,gF2 solve.py speed 0/1 60 0` (then passes 1, 2), `mkclear.py`, `room.py body 0/1 clips`, `mkroom.py`: the other clips stay as they are.
What already meets in the old moves (mounts) is the base (`mkbase` in `kit2.py`), only more than that counts. Paths `S` are scratch folders.
