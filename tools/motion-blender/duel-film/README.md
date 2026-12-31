Film of a two-robot exchange (not part of the game build).
1. `../duel.py d.json` bakes the scene (`../duel_blade.py`) in Blender.
2. `dsrv.js` keeps the game page open with a few hooks; `setup.js` puts the baked bodies into it, moves the camera, takes the cut-off half apart from the legs, fires sparks and dust.
3. `fix.py` holds the blade on its line through the other body (stab in and straight back out, last cut in the plane of the waist), measured on the robots in the game.
   `lift.py` (after it) raises the hips where a foot or knee would go into the road. The exact data then goes into the game with `python3 ../mkduel.py d.json` -> `src/08i2-duel-data.js`, played by `src/18c2-duel.js`.
4. `film.py` renders the frames, `snd.py` makes the sound; `dump.py` + `xchk.py` / `self.py` list triangle crossings between the two robots / inside each.
Paths point to the session's scratch folder: change them before use.
