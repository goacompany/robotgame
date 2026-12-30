# tow-blender

The car of the coming tow-truck robot (on the robot page since V439, fitted out after photographs of real Korean wreckers in V441): a wrecker with the long square bonnet, tall grille and heavy bumper of an American medium-duty truck (since V442, after the GMC TopKick; `nose()`, body function `nosef`), white over teal, no plate, no letters.
`kit_t.py`: modelling helpers; `iso` finds the smooth surface of a body given by a function, `puti` gives every piece cut from it that surface's exact normals, so cuts and facets do not show. `build_tow.py`: cab (`SIDE`, `PLAN`, `FRONT` are its three outlines), fittings, chassis, bed, crane, stabilisers, each piece named `group_material_nnn`, so the groups can become the moving parts of the robot. `loose.py`: says whether anything floats (must print `bodies 1`).
Pictures: `LOOSE=1 SAVE=1 python render.py OUT "azimuth,height,distance[,x,y,z] ..." WIDTH HEIGHT SAMPLES`; `SAVE` writes `tow-car.blend`.
`gear()` in `build_tow.py`: what a working wrecker carries (lever banks with pipes and hoses, chain and strap rack, extinguisher, towing dolly, planks, marks, lamps).
352 000 triangles; `export_game.py` makes the game's version (174 000). `BLEND=1 python render.py ...` takes pictures of the saved truck without building it again.
