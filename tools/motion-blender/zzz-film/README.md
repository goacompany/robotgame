# 1v1 in exchanges (film; the game plays Gladion's strokes from it, src/18c2-duel.js)

Gladion against a Force as a chain of pieces that the game can later call one by one:
p1 run, slash, turning slash, jump turning kick | p2 two fast blows, each parried, front kick | p3 delayed leap slam, dodged over, kick from behind |
p4 three shots struck aside, pounce, slide under it with an upward cut | p5 groggy, low sweep, heel from overhead | p6 second finisher, the dash cut through the waist.

Base of the motion: real human movement from the CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu; free for research and commercial use, not to be resold as data).
The files are not in this repository: put the BVH version (github.com/una-dinosauria/cmu-mocap) in the folder `bvh.py` names. Clip and frame numbers stand in p1..p6.

- `bvh.py` reads a clip, `mo.py` puts it onto the robot (feet planted, arms and legs solved for its own lengths), `lib.py` joins, aims and corrects,
  `tidy.py` keeps legs, arms, chest and door wings clear of each other and the soles on the road, and rounds off jerks away from the blows.
- `all.py` chains everything -> `f/d.json`; `blend.py` sets it as keys on two Blender armatures (`../rig.py`), saves the .blend and reads the evaluated pose back -> `f/db.json`.
- `pops.py` lists jerks and sliding feet. `f/par.sh` tests triangles between the robots (`xchk.py`) or inside each (`self.py | sum.py`).
- `cam.py` camera, `f/film.py` film clock (stops on contact, slow motion), `f/setup.js` light, sparks, dust, blade bows, `f/ren.py` frames, `f/snd.py` sound.

The paths inside are those of the work folder they were made in; set them before running.

`limbs.py` runs last, before `solve`: ankles stay within what an ankle can do (the heel comes up, the knee follows the foot), no raised
upper arm far behind the chest, wrists lag behind the forearm, Force's hands open when he is hit or lies down. Each row has 8 more values
after the 51: right hand xyz + open, left hand xyz + open. `armchk.py` lists arms no shoulder could hold, `chk.sh [step]` the lowest points
and the crossings between the two, `chk2.sh` also those inside each robot against the last version (`cmp.py`).
