import bpy
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
bpy.ops.object.light_add(type="SUN", location=(4, -4, 6))
bpy.ops.object.camera_add(location=(0, -8, 3), rotation=(1.2, 0, 0))
bpy.context.scene.camera = bpy.context.object
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y = 1080, 1920
s.render.engine = "CYCLES"
s.cycles.samples = 32
s.cycles.use_denoising = False
s.cycles.device = "CPU"
s.render.filepath = "/home/user/john7101/blender_test/prueba_hd.png"
bpy.ops.render.render(write_still=True)
print("OK render")
