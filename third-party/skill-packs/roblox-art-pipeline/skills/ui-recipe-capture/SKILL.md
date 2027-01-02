---
name: ui-recipe-capture
description: Use after the owner approves a real Roblox Studio gameplay capture beside the exact screen mockup. Save the layout, assets, code steps and capture command as a reusable skill.
license: MIT
---
# UI recipe capture

## Approval check

Write or replace a recipe only when all three checks pass.

1. The approved mockup and a real in-game Studio capture appear side by side, for example in `sbs-settings.jpg`.
2. The capture shows the actual screen during play at the stated size. A demo panel or mock preview cannot establish a match. Painted and code-drawn interfaces are both valid.
3. The owner explicitly approved this screen and version after seeing the comparison. Confirm the decision in a message or approval record. A critic score or passing test alone is insufficient.

If any check is missing, leave existing recipes untouched. Record the gap in the revision notes and stop.

## Inputs

- Screen slug, approval date and record, mockup, gameplay capture and comparison.
- Asset list, layout notes, changed files, helpers, rejected attempts and the command used for the approved capture.

## Steps

1. Choose a stable screen slug such as `settings`, `hud-phone` or `hud-desktop`. Keep separate recipes when layouts differ.
2. Create `skills/ui-recipe-<screen>/SKILL.md` in the project's recipe library. Set the frontmatter name to the folder name and describe when to reuse this layout.
3. Fill in the sections below. Use project-relative references. Record only verified asset IDs. Omit credentials and private approval messages.
4. Check the steps against the approved capture. Use the existing evidence without launching Studio again. If the capture command is missing, mark it missing and request the original.
5. Copy only this recipe to the project's usual skill locations when authorized. Avoid files in active use. Record the recipe path in the handoff and leave publishing to the owner.

## Recipe sections

- **Approval and references**. Give the screen, version, date, viewport, mockup, capture and side-by-side filenames.
- **Kit assets**. List component names, PNGs, icons, portraits and any verified image IDs.
- **Layout and code**. Number the build steps. Include files, helpers, spacing, scaling and any restrictions on gradients, corners or strokes.
- **Pitfalls**. Describe rejected attempts, the fixes that worked and remaining phone or desktop differences.
- **Capture command**. Save the exact reproducible invocation with sensitive arguments replaced by placeholders. Flag any missing details.

## Example

For an approved collection screen, record the grid spacing, how undiscovered items get silhouettes and which helper draws each tile. Include the phone capture that showed the last row clearing the bottom bar.

## Output and check

Return the new recipe path and a one-line handoff. Limit the approval claim to the reviewed screen and version.
