
import bpy
import os
import math

# Reset the scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Render settings
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

# World background
world = bpy.data.worlds.new("Town Sky")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.12, 0.2, 0.32, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8

# Ground
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
ground = bpy.context.object
ground.name = "Town Ground"

# Main 3D building
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 2))
building = bpy.context.object
building.name = "Town Building"
building.dimensions = (4, 4, 4)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# Building material
mat = bpy.data.materials.new("Building Blue")
mat.diffuse_color = (0.12, 0.3, 0.65, 1)
building.data.materials.append(mat)

# Sun lighting
bpy.ops.object.light_add(type="SUN", location=(5, -5, 10))
sun = bpy.context.object
sun.data.energy = 2
sun.rotation_euler = (math.radians(25), 0, math.radians(25))

# Camera
bpy.ops.object.camera_add(location=(9, -12, 8))
camera = bpy.context.object
direction = building.location - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 45
scene.camera = camera

# Render output
scene.render.filepath = os.path.abspath("blender_test.png")
bpy.ops.render.render(write_still=True)

print("3D TEST RENDER COMPLETED")
