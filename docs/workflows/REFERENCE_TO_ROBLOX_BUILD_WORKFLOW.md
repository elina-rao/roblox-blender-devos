# Reference-to-Roblox Build Workflow

Status: **steps 4 and 10 tested on one photo of a small object** (`docs/examples/phone-box/README.md`, Blender only). The rest is documented, not tested. Turns photos, videos or floor plans of a real building into a buildable Roblox plan.
Feeds into step 2 of `ARCHITECTURAL_PLANNING_WORKFLOW.md`. Extends the vault notes `13 Environment Building/Reference-to-Roblox Workflow.md` and `Studs Scale and Proportions.md`.

## Rule zero: separate what you see from what you guess

Every statement in the analysis gets one label:

| Label | Meaning | Example |
|---|---|---|
| OBSERVED | Visible in a named image | "3 storeys, image 02" |
| MEASURED | Computed from a known-size object in the image | "façade ≈ 18 m from 7 door widths" |
| ESTIMATED | Reasoned guess, with the reason | "ceiling ≈ 3 m, typical for 1970s offices" |
| UNKNOWN | Cannot be seen | "rear rooms not visible" |

A photo never shows hidden rooms or exact sizes. Do not invent them as fact; design them as ESTIMATED and say so.

## Steps

1. **Collect.** List every reference: file or URL, what it shows (front, side, interior, plan), date. Ask for more views if the back or the inside is missing and it matters. Use video for interiors when possible: it shows how rooms connect. Record which sides have a reference (front, back, left, right, roof, interior). A side with none is UNKNOWN, and anything built there is ESTIMATED: say so in the plan and in the comparison (step 10).
2. **Identify.** Building type, purpose, era, style, region. Note what makes it recognisable (3–5 traits: roof shape, window rhythm, materials, entrance).
3. **Structure.** Floors, bays, structural grid (column spacing), roof form, entrances, windows per floor.
4. **Measure.** Pick known-size objects in each image:

   | Object | Typical real size |
   |---|---|
   | Single door | 0.9 × 2.1 m |
   | Brick course | 75 mm (7.5 cm) per course |
   | Stair riser | 0.17–0.18 m |
   | Storey (homes / offices) | 2.8–3.0 m / 3.5–4.0 m |
   | Car | 4.5 × 1.8 × 1.5 m |
   | Adult person | 1.7 m |

   **For one main photo, let the script measure.** Mark 8 or more points in the photo, give at least one known size, and run `blender/reference_match.py` (the file format is at the top of the script). It works out the camera and the unknown sizes, each with a margin. Rules from the test:
   - Mark corners you can see exactly, spread over the whole object, and give parts that stick out their own depth.
   - A side that is only a thin strip in the photo cannot be measured. Use a second photo or a known size.
   - A point error far above the others means a wrong pixel or a wrong position. Fix it before you build.
   - Use a photo that is not cropped off-centre and not taken with a very wide lens.

   Without the script: count objects across the façade height and width. Correct for perspective: measure on the flattest view, or use two views and compare. Convert with the building standard (§1: touch sizes × 3.57, space sizes × 3.57 × 1.25–1.5), then snap to the 4-stud grid.
5. **Interior.** From interior images: room types, door and window positions, finishes, furniture, lighting. Where the interior is unknown, design it from the standard's room program to fit the observed façade.
6. **Compare views.** Check counts and positions agree between images. Note conflicts and which image you trust more.
7. **Materials and light.** List materials with closest Roblox `Enum.Material` or a custom MaterialVariant; colour as hex sampled from the image; light colour and type.
8. **Write the plan.** Output the brief, room schedule, floor grids and kit list from the planning workflow, each row labelled as above.
9. **Adapt for play.** Apply space inflation, add gameplay rooms the real building lacks if the RP needs them, and remove real rooms that add nothing. List each change and why.
10. **After building:** put screenshots next to the references, same angles, and list matches and differences (see vault note `Final Reference Comparison`). For a Blender model, do this before export: add the object's `outline` to the same `.ref.json` file and run `blender/reference_match.py` on the model. Open `side_by_side.png` yourself. Red is missing in the model, blue is too much. Fix the largest area, run it again, and stop when the remaining difference does not matter for the game. The outline does not judge windows, colours or materials, so compare those by eye. Report the first and last numbers.

## Output template

```markdown
# <Building> — reference analysis
References: 01 front (url), 02 side, 03 lobby interior
Type / era / style:
Recognisable traits: 1. … 2. … 3. …
Façade: <W> × <H> m MEASURED from <object> in 01 → <W> × <H> studs
Floors: 3 OBSERVED (01, 02); floor-to-floor 3.6 m ESTIMATED → 14 studs
Room schedule: (table)
Unknowns: rear wing, basement
Play adaptations: corridor 1.8 → 2.4 m equivalent (camera); added holding cells (RP need)
```

## Privacy and rights

Use references for proportions and style. Do not trace copyrighted plans for a public game, and do not rebuild a real private home or a sensitive site (real police station layouts, schools) in identifiable detail. Make an original building inspired by the type.
