# mixer-blender

The truck and the robot's inner blocks. The robot armour is `am_*` in tools/mech-blender/build_armor.py, the whole head (eyes included) is in tools/mech-blender/build_heads.py.
Since V392 the truck looks like a real one: smooth cab face with a hexagonal grille, bumper built flat and bent round the cab's corner (`bo`, `bwrap`, `bump_part`), doors with one shut line, plain tanks, round mudguards (`arc`), drum with two seams.
Helpers: `rpoly` (rounded outline), `prism`, `frame2` (ring made of quads), `bevel`, `cutx`. `export_m.py` gives the `t_` groups area-weighted normals (< 40 degrees), so wide panels stay flat beside rounded edges. The thigh frame (`frameER`) moved 35 mm so that it no longer cuts the door.
`python3 export_m.py && python3 mkjs_m.py`, then `python3 build.py` in the root.

Since V321 no two materials share a face: where one piece ends flush with another, the hidden one stops 2 to 3 mm short (rail and flanges, barrel and end rings, door glass and gasket, chrome and lamp housings). Keep it so when adding pieces: coplanar faces flicker.
