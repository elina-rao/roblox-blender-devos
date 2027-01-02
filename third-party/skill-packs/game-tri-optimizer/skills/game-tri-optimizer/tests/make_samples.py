"""blender -b --factory-startup -P make_samples.py -- <folder> : small models with known waste, to try tri_cut on"""
import math
import os
import sys

import bmesh
import bpy

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, c, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Alpha"].default_value = alpha
    return m


def save(name, fmt="glb"):
    f = os.path.join(out, name + "." + fmt)
    if fmt == "glb":
        bpy.ops.export_scene.gltf(filepath=f, export_animations=True)
    elif fmt == "fbx":
        bpy.ops.export_scene.fbx(filepath=f)
    else:
        bpy.ops.wm.obj_export(filepath=f)


# 1 voxel hut: 1-unit cubes that touch, each with all six faces, two colours, twice as the same mesh data copied
fresh()
wall, roof = mat("wall", (.7, .5, .3)), mat("roof", (.5, .1, .1))
for k in range(2):
    b = bmesh.new()
    for x in range(8):
        for y in range(8):
            for z in range(6):
                r = bmesh.ops.create_cube(b, size=1)
                bmesh.ops.translate(b, verts=r["verts"], vec=(x, y, z + .5))
                for f in {f for v in r["verts"] for f in v.link_faces}:
                    f.material_index = int(z > 3)
    me = bpy.data.meshes.new("hut")
    b.to_mesh(me)
    me.materials.append(wall)
    me.materials.append(roof)
    o = bpy.data.objects.new(f"hut_{k}", me)
    o.location.x = k * 12
    bpy.context.scene.collection.objects.link(o)
save("voxel_huts")

# 2 hard: a crate cut far too fine with a checker texture, a bolt inside it, and a glass pane in front of a lamp
fresh()
img = bpy.data.images.new("checker", 2048, 2048)
img.generated_type = "COLOR_GRID"
img.pack()
m = mat("crate", (1, 1, 1))
t = m.node_tree.nodes.new("ShaderNodeTexImage")
t.image = img
m.node_tree.links.new(t.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
crate = bpy.context.object
crate.name = "crate"
crate.data.materials.append(m)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.subdivide(number_cuts=15)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=.4, location=(0, 0, 1))
bpy.context.object.name = "bolt_inside"
bpy.context.object.data.materials.append(mat("steel", (.5, .5, .5)))
bpy.ops.mesh.primitive_cube_add(size=1, location=(4, 0, .5))
bpy.context.object.name = "glass_box"
bpy.context.object.data.materials.append(mat("glass", (.6, .8, 1), .3))
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.3, location=(4, 0, .5))
bpy.context.object.name = "lamp_in_glass"
bpy.context.object.data.materials.append(mat("lamp", (1, .8, .2)))
save("hard_crate")

# 3 organic: a lumpy rock with far too many triangles
fresh()
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1)
o = bpy.context.object
o.name = "rock"
for v in o.data.vertices:
    c = v.co
    v.co = c * (1 + .12 * math.sin(3 * c.x + 1) * math.cos(4 * c.y) + .06 * math.sin(7 * c.z + 2 * c.x))
o.data.materials.append(mat("rock", (.4, .38, .35)))
bpy.ops.object.shade_smooth()
save("rock")

# 4 skinned: a bending arm with weights and an animation, plus a head with a shape key
fresh()
bpy.ops.object.armature_add()
arm = bpy.context.object
bpy.ops.object.mode_set(mode="EDIT")
e = arm.data.edit_bones
e[0].name, e[0].head, e[0].tail = "upper", (0, 0, 0), (0, 0, 2)
n = e.new("lower")
n.head, n.tail, n.parent = (0, 0, 2), (0, 0, 4), e[0]
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.4, depth=4, location=(0, 0, 2))
o = bpy.context.object
o.name = "arm"
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.subdivide(number_cuts=5)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.transform_apply(location=True)
for name in ("upper", "lower"):
    g = o.vertex_groups.new(name=name)
    for v in o.data.vertices:
        w = min(1, max(0, (v.co.z - 1.5)))
        g.add([v.index], w if name == "lower" else 1 - w, "REPLACE")
o.data.materials.append(mat("skin", (.8, .5, .4)))
o.parent = arm
o.modifiers.new("a", "ARMATURE").object = arm
p = arm.pose.bones["lower"]
p.rotation_mode = "XYZ"
p.keyframe_insert("rotation_euler", frame=1)
p.rotation_euler.x = 1.2
p.keyframe_insert("rotation_euler", frame=20)
bpy.context.scene.frame_set(1)
bpy.ops.mesh.primitive_uv_sphere_add(location=(2, 0, 1), radius=.7)
h = bpy.context.object
h.name = "head"
h.shape_key_add(name="Basis")
h.shape_key_add(name="smile").data[5].co.z += .3
save("skinned_arm")

# 5 a thin sheet with a front and a back, and a plane painted with point colours: both must survive
fresh()
b = bmesh.new()
q = [b.verts.new(c) for c in ((0, 0, 0), (2, 0, 0), (2, 0, 2), (0, 0, 2))]
b.faces.new(q)
q = [b.verts.new(c) for c in ((0, 0, 0), (2, 0, 0), (2, 0, 2), (0, 0, 2))]
b.faces.new(q[::-1])
me = bpy.data.meshes.new("sheet")
b.to_mesh(me)
me.materials.append(mat("sheet", (.2, .5, .3)))
bpy.context.scene.collection.objects.link(bpy.data.objects.new("sheet", me))
bpy.ops.mesh.primitive_grid_add(x_subdivisions=20, y_subdivisions=20, size=2, location=(4, 0, 0))
o = bpy.context.object
o.name = "painted"
c = o.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
for i, v in enumerate(o.data.vertices):
    c.data[i].color = (1, 0, 0, 1) if v.co.x < 0 else (0, (v.co.y + 1) / 2, 1, 1)
m = mat("paint", (1, 1, 1))
a = m.node_tree.nodes.new("ShaderNodeVertexColor")
a.layer_name = "Color"
m.node_tree.links.new(a.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
o.data.materials.append(m)
save("sheet_and_paint")
print("SAMPLES", sorted(os.listdir(out)))
