import bpy, math, sys
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
sc.view_settings.view_transform = "Standard"
coll = sc.collection

def mat(name, color, rough=0.5, emit=None, strength=0.0, transmission=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = transmission
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m

def add(ob, m):
    ob.data.materials.append(m)
    return ob

# table
bpy.ops.mesh.primitive_plane_add(size=3)
table = bpy.context.object
wood = bpy.data.materials.new("wood")
nt = wood.node_tree
b = nt.nodes["Principled BSDF"]
noise = nt.nodes.new("ShaderNodeTexWave")
noise.inputs["Scale"].default_value = 1.2
noise.inputs["Distortion"].default_value = 1.5
noise.inputs["Detail"].default_value = 4.0
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.16, 0.08, 0.035, 1)
ramp.color_ramp.elements[1].color = (0.32, 0.17, 0.08, 1)
nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.45
add(table, wood)

players = [  # (color, lit?)
    ((0.9, 0.12, 0.1), False),
    ((0.1, 0.35, 1.0), True),
    ((0.1, 0.85, 0.25), False),
    ((1.0, 0.75, 0.05), False),
]
body = mat("body", (0.05, 0.05, 0.055), rough=0.6)
r_ring = 0.2
for i, (c, lit) in enumerate(players):
    ang = math.radians(135 + i * 90)
    x, y = r_ring * math.cos(ang), r_ring * math.sin(ang)
    # puck body: 70 mm wide, 30 mm tall
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.035, depth=0.03, location=(x, y, 0.015))
    p = add(bpy.context.object, body)
    bv = p.modifiers.new("bevel", "BEVEL"); bv.width = 0.004; bv.segments = 4
    bpy.ops.object.shade_smooth()
    # glow ring under the dome
    bpy.ops.mesh.primitive_torus_add(major_radius=0.029, minor_radius=0.003, location=(x, y, 0.0305))
    add(bpy.context.object, mat(f"ring{i}", c, emit=c, strength=4 if lit else 0.05))
    # frosted dome
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.027, location=(x, y, 0.03))
    d = bpy.context.object
    d.scale.z = 0.55
    bpy.ops.object.shade_smooth()
    add(d, mat(f"dome{i}", c if lit else tuple(0.25 + 0.45 * v for v in c), rough=0.35, transmission=0.0,
               emit=c, strength=1.2 if lit else 0.0))
    # a bit of real light from the lit one
    if lit:
        bpy.ops.object.light_add(type="POINT", location=(x, y, 0.06))
        L = bpy.context.object.data; L.color = c; L.energy = 3; L.shadow_soft_size = 0.02
    # USB-C slot on the side facing the camera-ish
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + 0.035 * math.cos(ang + math.pi), y + 0.035 * math.sin(ang + math.pi), 0.012))
    s = bpy.context.object; s.scale = (0.004, 0.009, 0.003); s.rotation_euler.z = ang
    add(s, mat(f"usb{i}", (0.6, 0.6, 0.62), rough=0.3))

# some cards and meeples in the middle so it reads as game night
card = mat("card", (0.12, 0.22, 0.35), rough=0.7)
for j, (cx, cy, rot) in enumerate([(-0.05, 0.02, 12), (0.04, -0.03, -20), (0.0, 0.06, 40)]):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, 0.001 + j * 0.0008))
    k = bpy.context.object; k.scale = (0.063, 0.088, 0.0008); k.rotation_euler.z = math.radians(rot)
    add(k, card)
for j, (cx, cy, c) in enumerate([(0.09, 0.08, (0.9, 0.12, 0.1)), (-0.1, -0.07, (0.1, 0.35, 1.0)), (0.12, -0.1, (1.0, 0.75, 0.05))]):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.016, location=(cx, cy, 0.008))
    add(bpy.context.object, mat(f"m{j}", c, rough=0.4))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.007, location=(cx, cy, 0.021))
    add(bpy.context.object, mat(f"mh{j}", c, rough=0.4))

# lighting: dim warm room so the lit dome pops
w = bpy.data.worlds.new("w"); sc.world = w
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.018, 0.016, 1)
bpy.ops.object.light_add(type="AREA", location=(0.2, -0.3, 0.9))
a = bpy.context.object; a.data.energy = 25; a.data.size = 1.2; a.data.color = (1, 0.9, 0.78)

# camera
bpy.ops.object.camera_add(location=(0.0, -0.6, 0.42))
cam = bpy.context.object; sc.camera = cam
cam.data.lens = 50
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 8.0
tgt = bpy.data.objects.new("tgt", None); coll.objects.link(tgt); tgt.location = (0, 0, 0.02)
cam.data.dof.focus_object = tgt
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"

sc.eevee.use_raytracing = True
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
