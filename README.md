# Print Studio + ADU

A building with an artist's print studio and an accessory dwelling unit (ADU).
These are concept schemes to react to. They are not for construction.

**Scheme A — studio below, ADU above.** Two storeys, 36' × 24', ridge running east-west.
The print studio is on the ground floor: slab on grade for the press, an 8' loading door,
and a separate wet/etch room with a fume hood. A one-bedroom ADU sits above, with its own
enclosed stair and entry.

**Scheme B — ADU below, studio above.** Two storeys, 30' (north-south) × 25' (east-west),
ridge running north-south with gables facing north and south. A one-bedroom ADU fills the
ground floor. The studio is upstairs under the roof, with a glazed north gable for even
light, a south loading door with a hoist beam, a studio-only stair on the east side, a wet
room over the ADU bath, and the press over the main bearing line.

**Exterior walls (both schemes):** 8" double-stud walls (two rows of 2x4s at 24" o.c.
with a 1" gap), filled with dense-pack cellulose, about R-30 nominal. With 1/2" sheathing
and 1/2" drywall they are 9" thick overall. Footprints are measured to the outside of the
sheathing.

| | Ground floor | Upper floor |
| --- | --- | --- |
| Scheme A | ![](output/scheme-a/plan-ground.svg) | ![](output/scheme-a/plan-upper.svg) |
| Scheme B | ![](output/scheme-b/plan-ground.svg) | ![](output/scheme-b/plan-upper.svg) |

## Viewing the models with free tools

Each scheme has its own folder, `output/scheme-a/` and `output/scheme-b/`, with the same files:

| File | Open it with |
| --- | --- |
| `viewer.html` | Any web browser. Download it and double-click. It has an orbitable 3D model, section cut, layer toggles, floor plans, and the brief. It needs internet access to load three.js. |
| `building.stl` | Click it on GitHub to get an interactive 3D preview in the browser. |
| `building.glb` | Windows 3D Viewer, macOS Preview / Quick Look, Blender, or drag it onto <https://gltf-viewer.donmccurdy.com>. Colours and transparency are kept. |
| `building.obj` | Blender, SketchUp (via import), most 3D tools. |
| `plan-*.svg` | Any browser, Inkscape, Illustrator. |
| `building.3dm` | **Rhino** (later). Units are feet, with one layer per building system. It also opens in Blender with the free *Import Rhinoceros 3D* add-on, and in the free online viewer at <https://www.rhino3d.com/viewer/>. |

## Changing the design

Every output is generated from Python. Change a number in a scheme file (the footprint,
floor heights, roof pitch, window positions, the press location) and rebuild:

```sh
pip install -r requirements.txt
python build.py              # both schemes
python build.py scheme-b     # just one
```

| Path | What it is |
| --- | --- |
| `model/scheme_a.py` | Scheme A: dimensions, walls, openings, rooms, equipment, brief. |
| `model/scheme_b.py` | Scheme B: the same, for the 30' × 25' studio-above scheme. |
| `model/common.py` | Shared layers, room tables and viewer camera settings. |
| `model/furniture.py` | Shared pieces: the Steinway Model S grand, the etching press. |
| `model/walls.py` | The exterior wall assembly (layers, stud rows, framing, gables). |
| `model/geometry.py` | Primitives (boxes, extruded profiles, walls with openings). |
| `model/export.py` | Writers for `.3dm`, `.glb`, `.obj`, `.stl`, SVG plans, viewer data. |
| `viewer/template.html` | The browser viewer (three.js). |
| `build.py` | Runs everything and writes `output/<scheme>/`. |

Coordinates are in feet. x points east, y points north, z points up. The origin is the
building's southwest corner at the top of the ground-floor slab.

## Rhino notes for later

* Every object is a closed extrusion, named (for example "Etching press bed",
  "Living south window") and placed on a layer: Walls-Ext-Sheathing, Walls-Ext-Cellulose,
  Walls-Ext-Framing (every stud, plate, header and rim), Walls-Ext-Drywall, Walls-Interior,
  Floors, Roof, Glazing, Doors, Stair, Studio-Equipment, Studio-Zones, ADU-Furniture,
  ADU-Piano, Slab, Site.
* Walls are split into pieces around openings. In Rhino, `BooleanUnion` per wall merges
  them if you want single solids.
