# Example: a phone box from one photo

Status: **tested in Blender 5.2.2 on macOS, 2026-12-29. Not imported into Studio.**

This is step 4 and step 10 of `docs/workflows/REFERENCE_TO_ROBLOX_BUILD_WORKFLOW.md`, run on a real photo.
Left: the photo. Middle: the model from the same viewpoint. Right: red is missing in the model, blue is too much.

![Photo, model and difference](side_by_side.jpg)

| | First build | Final build |
|---|---|---|
| Outline match (overlap ÷ total area) | 93.1 % | 96.8 % |
| Width / height compared with the photo | 101.4 % / 99.5 % | 98.1 % / 100.0 % |
| Export check (`blender/devos_asset.py`) | failed | passed, 3,192 triangles |

Both builds were scored with the same final points. The first build already used measured sizes, so this does not show how a build by eye would score.

## What was known and what was measured

- **KNOWN:** the K6 kiosk is 8 ft 3 in tall ([Wikipedia](https://en.wikipedia.org/wiki/Red_telephone_box), citing Stamp 1989) = 8.98 studs, and square in plan (Historic England list entries). The height was put at the top of the front arch. If the dome behind it is higher, all sizes are a few percent too large.
- **MEASURED** from the photo: width 3.19 ± 0.13 studs (0.89 m), door, window, sign and roof edge.
- **ESTIMATED:** the dome, the back, and thicknesses. The photo does not show them.
- Left out: the crown, the lettering, the hinges, the handle and the rope, which is not part of the box.

## What went wrong on the way

1. **Depth from a flat view.** The side is only about 45 pixels wide. Measured from the photo, the depth came out as 4.8 ± 0.8 studs; the real one is 3.2. Take the depth from a second photo or a known size.
2. **Points on different planes.** The plinth and roof edge stick out a little. With all points on one plane, errors went up to 18 pixels; with the right depths on the front, 3.4 pixels.
3. **Faults that only the render showed:** black patches where faces overlapped at the corners, and a body that was too narrow.

The final camera also uses two points on the side. They fit badly (up to 19 pixels), so treat the right-hand edge as the least certain part.

## Run it

```bash
blender -b --factory-startup --python docs/examples/phone-box/build.py -- /tmp/phone-box.blend
blender -b /tmp/phone-box.blend --python blender/reference_match.py -- docs/examples/phone-box/phone-box.ref.json --out /tmp/phone-box
```

Photo: "Bermuda (UK) image number 253 telephone booth still in operation" by Tomwsulcer, [CC0](https://commons.wikimedia.org/wiki/File:Bermuda_(UK)_image_number_253_telephone_booth_still_in_operation.jpg), saved again at lower quality.
