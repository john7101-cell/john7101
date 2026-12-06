"""Fondo 3D de Alcatraz de noche (vertical 1080x1920) renderizado con Cycles (CPU)."""
import bpy, math, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "fondo_alcatraz.png")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 48
sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT
sc.world = bpy.data.worlds.new("cielo")
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.01, 0.015, 0.04, 1)
bg.inputs[1].default_value = 0.4

def mat(name, col, rough=0.8, emit=0.0, emit_col=(1, 0.8, 0.2, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = col
    p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = emit_col
        p.inputs["Emission Strength"].default_value = emit
    return m

# agua
water = bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
w = bpy.context.object
w.data.materials.append(mat("agua", (0.02, 0.07, 0.12, 1), rough=0.15))
# isla (roca aplanada)
bpy.ops.mesh.primitive_uv_sphere_add(radius=9, segments=48, ring_count=24, location=(0, 4, -1.5))
isla = bpy.context.object
isla.scale = (3.2, 1.6, 0.6)
isla.data.materials.append(mat("roca", (0.08, 0.08, 0.09, 1), rough=0.95))
# prisión
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 4, 4.2))
pr = bpy.context.object
pr.scale = (7.5, 2.8, 2.6)
pr.data.materials.append(mat("pared", (0.18, 0.2, 0.26, 1), rough=0.9))
# ventanas iluminadas
ven = mat("luz_ventana", (1, 0.8, 0.3, 1), emit=6.0)
for r in range(3):
    for c in range(9):
        x = -6.4 + c * 1.6
        z = 3.1 + r * 1.6
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 1.4, z))
        v = bpy.context.object
        v.scale = (0.45, 0.08, 0.5)
        v.data.materials.append(ven)
# torre de vigilancia
bpy.ops.mesh.primitive_cube_add(size=1, location=(-7.5, 4, 8))
t = bpy.context.object
t.scale = (1.2, 1.2, 3.2)
t.data.materials.append(mat("torre", (0.14, 0.15, 0.2, 1), rough=0.9))
# luna y luz fría
bpy.ops.object.light_add(type="SUN", location=(10, -15, 25), rotation=(math.radians(55), 0, math.radians(20)))
sun = bpy.context.object; sun.data.energy = 2.2; sun.data.color = (0.6, 0.75, 1.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=2.2, location=(12, 30, 18))
moon = bpy.context.object
moon.data.materials.append(mat("luna", (0.9, 0.9, 0.8, 1), emit=8.0, emit_col=(1, 0.97, 0.85, 1)))
# niebla
vol = bpy.data.materials.new("niebla"); vol.use_nodes = True
nt = vol.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); pv = nt.nodes.new("ShaderNodeVolumePrincipled")
pv.inputs["Density"].default_value = 0.004; pv.inputs["Color"].default_value = (0.6, 0.7, 0.8, 1)
nt.links.new(pv.outputs[0], out.inputs["Volume"])
bpy.ops.mesh.primitive_cube_add(size=60, location=(0, 0, 12))
bpy.context.object.data.materials.append(vol)
bpy.context.object.display_type = "WIRE"
# cámara vertical
bpy.ops.object.camera_add(location=(0, -26, 7), rotation=(math.radians(84), 0, 0))
cam = bpy.context.object
cam.data.lens = 28
sc.camera = cam
bpy.ops.render.render(write_still=True)
print("OK", OUT)
