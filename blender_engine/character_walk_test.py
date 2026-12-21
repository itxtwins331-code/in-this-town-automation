import bpy
import math
import os
from mathutils import Vector

# Build a small, original block-style town character and a short walk cycle.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 48
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.filepath = os.path.abspath("character_walk_test.mp4")

def material(name, color, roughness=0.8):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.roughness = roughness
    return mat

skin = material("Warm skin", (0.72, 0.42, 0.25))
shirt = material("Teal hoodie", (0.04, 0.42, 0.42))
pants = material("Dark trousers", (0.08, 0.12, 0.2))
hair = material("Dark hair", (0.035, 0.025, 0.02))
white = material("Eye whites", (0.95, 0.95, 0.88))
black = material("Pupils", (0.01, 0.01, 0.01))
grass = material("Town grass", (0.12, 0.28, 0.16))
building_mat = material("Townhouse", (0.22, 0.32, 0.48))
window_mat = material("Warm windows", (0.95, 0.58, 0.18))

def cube(name, location, scale, mat, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft block edges", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def pivot_limb(name, pivot, offset, scale, mat):
    bpy.context.scene.cursor.location = pivot
    obj = cube(name, (pivot[0] + offset[0], pivot[1] + offset[1], pivot[2] + offset[2]), scale, mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    obj.select_set(False)
    return obj

# Character body and head.
cube("Torso", (0, 0, 2.05), (1.05, 0.52, 1.25), shirt)
cube("Head", (0, -0.01, 3.02), (0.82, 0.72, 0.82), skin)
cube("Hair cap", (0, 0.0, 3.43), (0.86, 0.75, 0.18), hair)
# Eyes face toward the camera (negative Y).
cube("Left eye", (-0.19, -0.379, 3.08), (0.11, 0.035, 0.12), white, 0.01)
cube("Right eye", (0.19, -0.379, 3.08), (0.11, 0.035, 0.12), white, 0.01)
cube("Left pupil", (-0.19, -0.402, 3.08), (0.045, 0.02, 0.065), black, 0.005)
cube("Right pupil", (0.19, -0.402, 3.08), (0.045, 0.02, 0.065), black, 0.005)
cube("Smile", (0, -0.389, 2.88), (0.19, 0.025, 0.035), hair, 0.005)

# Swinging arms and legs, each rotating around its shoulder/hip.
left_arm = pivot_limb("Left arm", (-0.62, 0, 2.58), (0, 0, -0.43), (0.34, 0.42, 0.92), shirt)
right_arm = pivot_limb("Right arm", (0.62, 0, 2.58), (0, 0, -0.43), (0.34, 0.42, 0.92), shirt)
left_leg = pivot_limb("Left leg", (-0.27, 0, 1.42), (0, 0, -0.48), (0.42, 0.48, 0.98), pants)
right_leg = pivot_limb("Right leg", (0.27, 0, 1.42), (0, 0, -0.48), (0.42, 0.48, 0.98), pants)

for frame, phase in ((1, 0), (13, 1), (25, 0), (37, -1), (48, 0)):
    swing = math.radians(28) * phase
    for obj, angle in ((left_arm, swing), (right_arm, -swing), (left_leg, -swing), (right_leg, swing)):
        obj.rotation_euler.x = angle
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)

# Ground and simple town buildings behind the character.
cube("Grass ground", (0, 0, -0.18), (18, 18, 0.3), grass, 0.02)
for x, y, height in ((-3.0, 3.2, 3.2), (3.1, 4.2, 4.2)):
    cube("Town building", (x, y, height / 2), (2.4, 2.2, height), building_mat)
    for z in (1.1, 2.1, 3.1):
        if z < height - 0.2:
            cube("Glowing window", (x, y - 1.12, z), (0.48, 0.04, 0.55), window_mat, 0.01)

# Lighting and portrait camera.
world = bpy.data.worlds.new("Soft blue town sky")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.12, 0.19, 0.3, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7

bpy.ops.object.light_add(type="AREA", location=(1, -5, 8))
key = bpy.context.object
key.data.energy = 850
key.data.shape = "DISK"
key.data.size = 6
key.rotation_euler = (math.radians(20), 0, math.radians(8))

bpy.ops.object.light_add(type="AREA", location=(-4, 2, 5))
fill = bpy.context.object
fill.data.energy = 450
fill.data.size = 5
fill.rotation_euler = (math.radians(25), 0, math.radians(-35))

bpy.ops.object.camera_add(location=(5.4, -10.5, 5.1))
camera = bpy.context.object
target = Vector((0, 0.7, 1.85))
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 48
scene.camera = camera

scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.render.resolution_percentage = 100
scene.frame_set(1)

print("Starting 48-frame block character walk-cycle render")
bpy.ops.render.render(animation=True)
print("CHARACTER WALK TEST COMPLETED")
