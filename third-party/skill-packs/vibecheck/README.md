<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img alt="vibecheck" src="assets/logo-light.svg" width="420">
</picture>

"Make it sound premium." Premium *how*?<br>
A Claude skill that finds out what you mean before it makes a single Roblox sound.

![Claude skill](https://img.shields.io/badge/Claude-skill-7c6cf6) ![licence](https://img.shields.io/badge/licence-MIT-blue)

</div>

## Install

**Claude Code plugin:**

```text
/plugin marketplace add flabagizza/vibecheck
/plugin install vibecheck@vibecheck
```

**By hand:**

```bash
git clone https://github.com/flabagizza/vibecheck
mkdir -p ~/.claude/skills
cp -r vibecheck/skills/vibecheck ~/.claude/skills/
```

**Claude app:** download [`vibecheck.skill`](vibecheck.skill) and upload it in the Skills settings.

## Use

Ask the way you would ask a person:

```text
make my shop sounds feel modern and premium
```

## How it works

1. **Reads** your game: genre, art style, existing sounds.
2. **Researches** what your word means there, unless you already named sounds or a reference.
3. **Asks** one question if the word could still mean two things.
4. **Writes** a sound brief: meaning, references, sources, processing, what to avoid, every sound.
5. **Makes or finds** the sounds to that brief.
6. **Fixes** weak prompts before generating, then measures each file and fixes quiet volume and silent edges (needs ffmpeg).

**Recommended:** the [ElevenLabs MCP](https://elevenlabs.io/docs/eleven-api/resources/mcp-server) for generating the sounds.

See [an example brief](examples/modern-shop.md).

## Licence

[MIT](LICENSE)
