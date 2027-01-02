"""Characters for make.py of the blender-model skill: one function draws the whole body, limb by limb, in the character's own space
(0, 0, 0 on the ground between the feet, front -z, its right hand at +x). See example.py.

Every limb becomes its own model, "<Name>_<Limb>", because each one moves by itself. "<Name>" is the whole body, for the picture and
the checks, and "<Name>_MidStep" the same while it walks; they are not exported. export/<Name>_rig.luau is written too: it joins the limbs into a Roblox character in Studio.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender-model"))
import kit
from mathutils import Matrix

# limb: joint, the limb it hangs on, and where the joint is on Roblox's own R15 body of 5.4 studs (read from Studio, 2026-12-26)
PLAN = {
    "LowerTorso": ("Root", "HumanoidRootPart", (0, 2.19, 0)), "UpperTorso": ("Waist", "LowerTorso", (0, 2.59, 0)), "Head": ("Neck", "UpperTorso", (0, 4.24, 0)),
    "RightUpperArm": ("RightShoulder", "UpperTorso", (0.97, 3.99, 0)), "RightLowerArm": ("RightElbow", "RightUpperArm", (1.5, 3.21, 0)), "RightHand": ("RightWrist", "RightLowerArm", (1.5, 2.44, 0)),
    "RightUpperLeg": ("RightHip", "LowerTorso", (0.5, 2.19, 0)), "RightLowerLeg": ("RightKnee", "RightUpperLeg", (0.5, 1.32, 0)), "RightFoot": ("RightAnkle", "RightLowerLeg", (0.5, 0.4, 0)),
}
for limb in [name for name in PLAN if name.startswith("Right")]:
    joint, on, (x, y, z) = PLAN[limb]
    PLAN[limb.replace("Right", "Left")] = (joint.replace("Right", "Left"), on.replace("Right", "Left"), (-x, y, z))

# the middle of a step, in degrees: a limb swings forward for more than 0
STEP = {"RightHip": 35, "RightKnee": -20, "RightAnkle": -8, "LeftHip": -30, "LeftKnee": -30, "LeftAnkle": 10,
        "RightShoulder": -35, "RightElbow": 12, "LeftShoulder": 35, "LeftElbow": 25, "Waist": -4, "Neck": 4}


class Body:
    """What the drawing function gets. grey, colors: as on a model. joints: where every joint is, to draw towards."""

    def __init__(self, real, wanted, joints, step=False):
        self.real, self.wanted, self.joints, self.grey, self.colors, self.step = real, wanted, joints, real.grey, real.colors, step
        self.other = kit.Model("Other", real.grey)  # takes the limbs that are not wanted now
        self.other.colors, self.drawn = real.colors, set()

    def limb(self, name):
        assert name in PLAN, f"no limb is called {name}; they are {', '.join(PLAN)}"
        self.drawn.add(name)
        if self.step:
            self.real.frames[:] = [self.swing(name)]
        return self.real if self.wanted in (name, None) else self.other

    def swing(self, name, mirrored=False):
        joint, on, _ = PLAN[name]
        x, y, z = self.joints[joint]
        spot = Matrix.Translation((-x if mirrored else x, y, z))  # a mirrored limb is drawn on the right and flipped at the end
        turn = spot @ Matrix.Rotation(math.radians(STEP.get(joint, 0)), 4, "X") @ spot.inverted()
        return self.swing(on, mirrored) @ turn if on in PLAN else turn

    def pair(self, name):
        """for m in c.pair("UpperArm"): draw the right one, at +x. The left one is its mirror image."""
        for side, sides in (("Right", (1,)), ("Left", (-1,))):
            m = self.limb(side + name)
            before, m.sides = m.sides, sides
            if self.step and side == "Left":
                m.frames[:] = [self.swing(side + name, True)]
            yield m
            m.sides = before


def character(size, triangles=8000, scale=1.0, name=None, **moved):
    """Marks a function as a character. size: the whole body in studs. scale: Roblox's body times this gives the joints; move single ones
    with Neck=(x, y, z) or RightElbow=(x, y, z) in studs, the left side follows."""
    def mark(draw):
        title = name or "".join(word.capitalize() for word in draw.__name__.split("_"))
        joints = {joint: tuple(v * scale for v in spot) for joint, _, spot in PLAN.values()}
        for joint, spot in moved.items():
            assert joint in joints and not joint.startswith("Left"), f"{joint} is not a joint; they are {', '.join(j for j in joints if not j.startswith('Left'))}"
            joints[joint] = tuple(spot)
            if joint.startswith("Right"):
                joints[joint.replace("Right", "Left")] = (-spot[0], spot[1], spot[2])

        def one(limb):
            def build(m):
                draw(Body(m, limb, joints))
            return build

        def whole(m):
            body = Body(m, None, joints)
            draw(body)
            missing = [limb for limb in PLAN if limb not in body.drawn]
            assert not missing, f"{title} has no {', '.join(missing)}: every limb needs at least one shape"
            boxes, cores = {}, {}
            for limb in PLAN:
                part = kit.Model(limb, m.grey)
                one(limb)(part)
                points = [p for shape in part.shapes for p in shape[0]]
                boxes[limb] = [[pick(p[i] for p in points) for i in range(3)] for pick in (min, max)]
                cores[limb] = [[pick(p[i] for p in part.shapes[0][0]) for i in range(3)] for pick in (min, max)]  # what bumps into walls: not the hat
            for limb, (joint, on, _) in PLAN.items():  # a joint outside its limb looks like a dislocated bone as soon as it bends
                for owner in (limb, on):
                    if owner in boxes:
                        low, high = boxes[owner]
                        off = max(max(low[i] - joints[joint][i], joints[joint][i] - high[i]) for i in range(3))
                        if off > 0.15 * scale:
                            kit.TROUBLE.append(f"{title}: joint {joint} is {off:.2f} outside {owner}, move the joint or let the limb reach it")
            write_rig(title, joints, cores, scale)

        def stepping(m):
            draw(Body(m, None, joints, True))
            m.frames[:] = [Matrix()]

        kit.MODELS.append((title, whole, size, "ground", triangles, False))
        kit.MODELS.append((f"{title}_MidStep", stepping, None, "ground", triangles, False))
        kit.ONLY_PICTURE.update((title, f"{title}_MidStep"))
        for limb in PLAN:
            kit.MODELS.append((f"{title}_{limb}", one(limb), None, "ground", triangles, False))
            kit.NO_PICTURE.add(f"{title}_{limb}")
        return draw
    return mark


def write_rig(title, joints, boxes, scale):
    source = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("--") + 1]))
    export = os.path.join(os.path.dirname(source) if os.path.basename(source) == "source" else source, "export")
    os.makedirs(export, exist_ok=True)
    rows = []
    for limb, (joint, on, _) in PLAN.items():
        low, high = boxes[limb]
        numbers = [*joints[joint], *((a + b) / 2 for a, b in zip(low, high)), *(max(0.2, b - a) for a, b in zip(low, high))]
        rows.append(f'\t{{ "{limb}", "{joint}", "{on}", {", ".join(f"{v:.3f}" for v in numbers)} }},')
    text = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rig.luau"), encoding="utf-8").read()
    text = text.replace('"NAME"', f'"{title}"').replace("local SCALE = 1", f"local SCALE = {scale}").replace("\t--ROWS", "\n".join(rows))
    open(os.path.join(export, title + "_rig.luau"), "w", encoding="utf-8", newline="\n").write(text)
