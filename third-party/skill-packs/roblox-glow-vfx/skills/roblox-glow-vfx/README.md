# roblox-glow-vfx

A Claude Code skill for glowing Roblox effects (slash crescents and hit bursts). It asks what you
want, makes original textures from noise, shows a preview, waits for approval, then gives you a
Luau module. No plain neon parts, no flat rings, no copied packs.

| slash (fire) | impact (fire) |
|---|---|
| ![slash](examples/slash_fire_preview.gif) | ![impact](examples/impact_fire_preview.gif) |

## Install (Windows PowerShell)

```powershell
git clone https://github.com/JLKunakorn/roblox-glow-vfx "$HOME\.claude\skills\roblox-glow-vfx"
```

macOS / Linux: clone into `~/.claude/skills/roblox-glow-vfx`.

## Needs

Claude Code, Roblox Studio, and Python:

```powershell
pip install numpy scipy pillow
```

## Run without Claude

```
python scripts/vfx.py impact lightning out
```

Effects: `slash`, `impact`. Elements: `fire`, `wind`, `water`, `lightning`.

---

สกิลทำ VFX เรืองแสงสำหรับ Roblox: ถามก่อนทุกครั้ง ทำทีละเอฟเฟกต์ ให้ดูตัวอย่างและยืนยันก่อนไปต่อ ห้ามใช้รูปเรขาคณิตง่ายๆ

MIT License
