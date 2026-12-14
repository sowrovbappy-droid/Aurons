# AUREON hero sculpture — Blender scene generator
# Run in Blender: Scripting workspace > New > paste this file > Run Script.
# Creates a polished abstract metallic orb with orbital rings and cinematic lighting.
import bpy, math
from mathutils import Vector

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials,):
    pass

def mat(name, color, metallic=0.0, rough=0.3, emission=None, strength=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Metallic"].default_value=metallic
    bs.inputs["Roughness"].default_value=rough
    if emission:
        bs.inputs["Emission Color"].default_value=(*emission,1)
        bs.inputs["Emission Strength"].default_value=strength
    return m

gold=mat("Champagne Gold",(.62,.39,.16),.88,.22)
dark=mat("Obsidian",(.018,.022,.028),.72,.19)
bright=mat("Warm Highlight",(.95,.72,.38),.8,.18,(.9,.48,.12),.35)
back=mat("Backdrop",(.008,.01,.014),.15,.42)

bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1.55)
orb=bpy.context.object; orb.name="AUREON | Liquid Metal Core"; orb.scale=(1,1.08,.92); orb.data.materials.append(dark)
for p in orb.data.polygons: p.use_smooth=True
sub=orb.modifiers.new("Silky surface","SUBSURF"); sub.levels=2

# Sweeping metallic accent around the core
bpy.ops.mesh.primitive_torus_add(major_radius=1.62, minor_radius=.055, major_segments=160, minor_segments=20,
                                 location=(0,0,0), rotation=(math.radians(62),math.radians(15),math.radians(-25)))
ring=bpy.context.object; ring.name="Orbit | Gold"; ring.data.materials.append(gold)
for p in ring.data.polygons: p.use_smooth=True

bpy.ops.mesh.primitive_torus_add(major_radius=2.0, minor_radius=.012, major_segments=160, minor_segments=12,
                                 location=(0,0,0), rotation=(math.radians(25),math.radians(-48),math.radians(20)))
ring2=bpy.context.object; ring2.name="Orbit | Fine silver"; ring2.data.materials.append(bright)
for p in ring2.data.polygons: p.use_smooth=True

# Small floating gold satellites
for i,loc in enumerate([(-2.0,1.05,.55),(1.95,-.8,-.35),(.3,1.95,.9)]):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=.055 if i else .075, location=loc)
    obj=bpy.context.object; obj.name=f"Accent | {i+1}"; obj.data.materials.append(bright)
    for p in obj.data.polygons: p.use_smooth=True

# Ground/backdrop plane
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-2.5))
plane=bpy.context.object; plane.name="Infinite dark stage"; plane.data.materials.append(back)

def area(name, loc, power, color, size, target=(0,0,0)):
    bpy.ops.object.light_add(type='AREA', location=loc)
    l=bpy.context.object; l.name=name; l.data.energy=power; l.data.color=color; l.data.shape='DISK'; l.data.size=size
    l.rotation_euler=(Vector(target)-l.location).to_track_quat('-Z','Y').to_euler()
area("Key | soft champagne", (1.5,-4,5), 900, (1.0,.77,.48), 4)
area("Rim | cool silver", (-4,1,2.5), 1100, (.48,.62,1.0), 3)
area("Top strip", (2,3,4), 1300, (1.0,.86,.65), 2.5)
area("Front fill", (4,-3,.2), 260, (1.0,.93,.82), 3)

# Camera
bpy.ops.object.camera_add(location=(0,-9,3.0))
cam=bpy.context.object; cam.name="Hero Camera"; cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=55; bpy.context.scene.camera=cam

scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=64
scene.render.resolution_x=1600; scene.render.resolution_y=1200; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath="//aureon_hero.png"
scene.world.color=(.012,.014,.02)
scene.view_settings.view_transform='AgX'
scene.render.film_transparent=False
# Camera depth of field is intentionally disabled for a crisp hero render.
bpy.ops.wm.save_as_mainfile(filepath="//aureon_hero_scene.blend")
print("AUREON hero scene ready. Render with F12; save file as aureon_hero_scene.blend.")
