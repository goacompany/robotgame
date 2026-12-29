# Tow-truck robot, unfinished (put aside)

The car alone is finished (`../build_tow.py`) and stands on the robot page (`src/08b3d-tow-mesh.js`, `src/08d3-tow-truck.js`). The robot was stopped on request, half way; nothing here is read by `build.py`.

- `08b3e-tow-armour-mesh.js` (armour and head, `../../mech-blender/build_tow_bot.py`, `pack.py tow`, `pack.mjs tow`), `08d3-tow-truck.js` (assembly and layout table): move into `src/` (`08d3` takes the place of the short one there; keep `towShow` or drop its use in `21-layout-map.js`).
- `game.patch`: registers the type `g6` (`git apply`).
- `view.js` pictures; `stand_dump.js` + `stand_check.py` crossing test of the standing robot (paths point at a scratch folder).

Open: the crane on the back still passes through the uprights, lockers and rear wall; doors, shoulder wheels and calf wheels hang loose; the hook (now a part of its own) has no place in `TOW_L`; no transform clips, motion overlap check, chest parts, cabin entry, menu buttons or pictures.
