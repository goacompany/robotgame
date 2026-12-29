# tow-blender

The car of the coming tow-truck robot (V437, not in the game yet): a light Korean cab-over wrecker, white over teal, no plate, no letters.
`kit_t.py`: modelling helpers; `iso` finds the smooth surface of a body given by a function, `puti` gives every piece cut from it that surface's exact normals, so cuts and facets do not show. `build_tow.py`: cab (`SIDE`, `PLAN`, `FRONT` are its three outlines), fittings, chassis, bed, crane, stabilisers, each piece named `group_material_nnn`, so the groups can become the moving parts of the robot. `loose.py`: says whether anything floats (must print `bodies 1`).
Pictures: `LOOSE=1 SAVE=1 python render.py OUT "azimuth,height,distance[,x,y,z] ..." WIDTH HEIGHT SAMPLES`; `SAVE` writes `tow-car.blend`.
281 000 triangles: for the game it has to be made much lighter.
