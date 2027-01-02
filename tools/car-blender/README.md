# Chugo's car details (Blender)

The car body itself (paint skin, glasshouse, cabin) is still lofted in `src/08c-chugo-car.js`. The detail parts on it are
modelled in Blender from script and baked into `src/08b5-car-mesh.js` as `CAR_MESH`:

- front bumper: one painted cover from the bonnet's edge to the splitter, bowed in plan and raked, with shut lines to bonnet and wings; its normals come
  from the body's true shape, its openings (lamp band, intake, side ducts) are cut through a sheet with wall thickness, its columns are those of the bonnet
- front: lamp band with four projector lamps (stepped chrome bezel, reflector bowl, lens, emitter, LED halo), 3D honeycomb
  grille bay, hex badge, lower honeycomb intake with slats, carbon splitter with end fences and dive planes, amber side markers in pockets
- rear: one painted cover from wheel arch to wheel arch: bumper with a shelf on top, boot lid with its own shut lines and a hollow face,
  LED light bar in a recess, chevron lamp clusters under smoked lenses, dark red reflectors and side markers in pockets, flush fuel flap (left);
  below it a carbon valance set back behind the paint, cut-outs for the quad double-wall exhaust tips, tunnel and fins of the diffuser
- side: aero mirror pods on blade stalks, louvred wing gills that follow the body skin
- hood: louvred bonnet vent with a chrome surround
- wip: dark cowl strip and two wipers; they ride with the windscreen (`CCR='gh'`) in its seal material, in two halves that stay off the middle line
- wh / wc (wheel-local, mirrored for the left wheels): 10-spoke face with grooved spokes, polished lip, hub boss, cap and
  lug nuts, cross-drilled disc, four-piston caliper

The car-space parts are added to the car before it is cut into its transforming panels, so each piece follows its panel
into robot mode (the lamps and grille end up on the chest).

    pip install bpy                       # Blender as a Python module (5.x)
    python export_c.py && python mkjs_c.py   # car.json -> src/08b5-car-mesh.js
    python saveblend_c.py                 # robot-car.blend
    python ../../build.py                 # rebuild ruin-city.html

`build_car.py` reads the body surface (`ccA`, `ccH`, `ccX`) from `../car2-blender/chugo_surface.py`, so the covers, the gills and the bonnet vent sit on the skin.
Positions are stored at scale 4 (`s:4`).

What lies behind the tail's paint is kept flat: its pieces pass close by each other when he changes shape. After a change of the body's shape two more
things have to be made again, or the old ones show through the new paint and parts cross on the way: the inner sheets and the steps aside, both in
`../transform-blender` (`skin.js`, `mkskin.py` -> `chugo-skin.npz`, `build_inner.py`, `pack_inner.py`; `relax.py`, `mkjs.py`).
