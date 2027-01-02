<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img alt="get-references" src="assets/logo-light.svg" width="420">
</picture>

Look at the real thing before you make it.<br>
A Claude skill that finds reference images, studies them, then builds from what it saw.

**[Install it →](#install)**

![Claude skill](https://img.shields.io/badge/Claude-skill-7c6cf6) ![version](https://img.shields.io/badge/version-1.0-blue)

<img alt="A fire hydrant modelled with the skill, seen from the front, side and three-quarter" src="assets/banner.png" width="100%">

</div>

## Install

**Claude Code:** copy `skills/get-references` into `~/.claude/skills/`.

```bash
git clone https://github.com/flabagizza/get-references
cp -r get-references/skills/get-references ~/.claude/skills/
```

**Claude app:** download [`get-references.skill`](get-references.skill) and upload it in the Skills settings.

## Use

Ask for something with a real shape:

```text
get references for a fire hydrant, then model it
```

## Examples

Monsters made with the skill's sculpting method: references for each feature, one sculpted body, separate jaw and eyelids.

<img alt="A patchwork plush monster: front, back, close-up and asleep" src="assets/patchwork-monster.jpg" width="100%">

<img alt="A one-eyed candy monster: front, side, close-up and asleep" src="assets/candy-monster.jpg" width="100%">

## How it works

1. **Finds** images of one exact version, from several angles. For original designs, it can have ChatGPT draw them from your own login.
2. **Asks what you want** in clickable questions (style, triangle count, where it's going), and once more before downloading, with pictures.
3. **Studies** every image and writes down how the thing is put together.
4. **Builds** from those notes.
5. **Compares** the result side by side and gets a second opinion.

Works for props, characters, clothing, vehicles, places and UI. Blender and a browser tool help but are not required.

Reference images are for looking only. They are never uploaded or used as assets.
