# roblox-icon-generator

![24 game icons drawn with this skill](images/showcase.png)

A Claude skill that draws icons for your Roblox game. No AI image model, no credits: Claude writes code that draws them, shape by shape.

<p>
<img src="images/chest.png" width="110" alt="Treasure chest"> <img src="images/sword.png" width="110" alt="Sword"> <img src="images/egg.png" width="110" alt="Pet egg"> <img src="images/potion.png" width="110" alt="Potion"> <img src="images/rocket.png" width="110" alt="Rocket"> <img src="images/donut.png" width="110" alt="Donut">
</p>

You get transparent PNGs in 512 and 256 px that still read when they are tiny. Works for any game, not only Roblox.

## Install

```bash
git clone https://github.com/mvvthw/roblox-icon-generator ~/.claude/skills/roblox-icon-generator
```

On Windows, run that in Git Bash.

**Without git:** click **Code > Download ZIP** and unzip it. Rename the folder to `roblox-icon-generator` and put it into `.claude/skills` in your user folder (make `skills` if it isn't there). `SKILL.md` has to sit directly inside `roblox-icon-generator`.

Then start a new chat in Claude Code.

## Use

Type `/roblox-icon-generator`, or just ask:

- "Draw a game icon of a treasure chest."
- "I need shop icons for 3 coin packs: small, medium and huge."
- "Make icons for all the tools in my game, in green and purple."

Don't like something? Say so ("bigger handle", "make the gem blue") and Claude changes just that. A picture of the item from your game helps it match.

## Needs

Python 3 with three free packages. Claude can install them for you:

```bash
python -m pip install numpy opencv-python pillow
```

On a Mac it's `python3`.

## What's inside

- [SKILL.md](SKILL.md): how Claude draws a good icon, and the mistakes to avoid.
- [scripts/sticker.py](scripts/sticker.py): the drawing tools. Colors and outline are settings.
- [scripts/examples.py](scripts/examples.py): four complete icons as code.
- [scripts/showcase.py](scripts/showcase.py): puts all your icons into one picture, like the one at the top.

It draws things you can picture: items, tools, food, rewards, currency. It's not made for realistic art, detailed characters or plain symbols like a gear or an arrow.

## License

[MIT](LICENSE)
