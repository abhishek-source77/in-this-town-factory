# Run with Blender: blender -b --python scripts/create_scenes.py
import bpy, math, json, random
from pathlib import Path
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"output"; OUT.mkdir(exist_ok=True)
story=json.loads((OUT/"story.json").read_text(encoding="utf-8"))
random.seed(42)

def material(name, color, rough=0.8, emission=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.roughness=rough
    if emission:
        m.use_nodes=True
        bs=m.node_tree.nodes.get("Principled BSDF")
        emission_input = "Emission Color" if "Emission Color" in bs.inputs else "Emission"
        bs.inputs[emission_input].default_value=(*color,1)
        if "Emission Strength" in bs.inputs:
            bs.inputs["Emission Strength"].default_value=emission
    return m

def cube(name, loc, scale, mat, bevel=0.035):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new("Soft block edges","BEVEL"); b.width=bevel; b.segments=1
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o

def key(obj, frame, loc=None, rot=None):
    if loc is not None:
        obj.location=loc; obj.keyframe_insert(data_path="location",frame=frame)
    if rot is not None:
        obj.rotation_euler=rot; obj.keyframe_insert(data_path="rotation_euler",frame=frame)

def make_character(prefix, x, y, shirt, skin, pants):
    parts={}
    parts["body"]=cube(prefix+"_body",(x,y,1.5),(0.75,0.48,0.9),shirt)
    parts["head"]=cube(prefix+"_head",(x,y,2.25),(0.68,0.62,0.68),skin)
    parts["hair"]=cube(prefix+"_hair",(x,y,2.58),(0.72,0.66,0.20),pants)
    parts["legL"]=cube(prefix+"_legL",(x-0.19,y,0.58),(0.25,0.35,0.78),pants)
    parts["legR"]=cube(prefix+"_legR",(x+0.19,y,0.58),(0.25,0.35,0.78),pants)
    parts["armL"]=cube(prefix+"_armL",(x-0.49,y,1.52),(0.20,0.30,0.78),skin)
    parts["armR"]=cube(prefix+"_armR",(x+0.49,y,1.52),(0.20,0.30,0.78),skin)
    eye=material(prefix+"_eyes",(0.01,0.01,0.015))
    cube(prefix+"_eyeL",(x-0.14,y-0.315,2.30),(0.07,0.025,0.08),eye,0.005)
    cube(prefix+"_eyeR",(x+0.14,y-0.315,2.30),(0.07,0.025,0.08),eye,0.005)
    return parts

def animate_character(parts, start, end, x):
    for f,dx in [(start,-0.7),(start+int((end-start)*0.5),0.0),(end,0.8)]:
        key(parts["body"],f,(x+dx,0,1.5))
        key(parts["head"],f,(x+dx,0,2.25))
        key(parts["hair"],f,(x+dx,0,2.58))
        key(parts["legL"],f,(x+dx-0.19,0,0.58),(0,math.radians(12 if f%2 else -12),0))
        key(parts["legR"],f,(x+dx+0.19,0,0.58),(0,math.radians(-12 if f%2 else 12),0))
        key(parts["armL"],f,(x+dx-0.49,0,1.52),(math.radians(0),0,math.radians(18 if f%2 else -18)))
        key(parts["armR"],f,(x+dx+0.49,0,1.52),(0,0,math.radians(-18 if f%2 else 18)))

def clean():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)

def make_shot(index, label):
    clean()
    day=material("Grass",(0.12,0.30,0.16)) if index<3 else material("Night ground",(0.025,0.045,0.075))
    road=material("Road",(0.11,0.12,0.15))
    house=material("House",(0.72,0.46,0.27))
    roof=material("Roof",(0.30,0.10,0.10))
    skin=material("Skin",(0.88,0.62,0.43))
    hero_shirt=material("Hero shirt",(0.08,0.27,0.78))
    other_shirt=material("Other shirt",(0.62,0.12,0.16))
    pants=material("Hair and trousers",(0.07,0.08,0.12))
    window=material("Windows",(0.55,0.80,1.0),0.3,0.3)
    cube("Ground",(0,1,-0.25),(28,30,0.5),day,0)
    cube("Street",(0,-1,0.02),(28,3,0.08),road,0)
    for x in (-6,6):
        cube("House",(x,5,1.3),(3,2.5,2.6),house)
        cube("Roof",(x,5,2.75),(3.4,2.8,0.4),roof)
        cube("Window",(x-0.8,3.72,1.6),(0.55,0.06,0.55),window,0.01)
        cube("Door",(x+0.6,3.72,0.8),(0.65,0.08,1.6),pants,0.01)
    # Town landmark changes across shots
    tower=cube("Town tower",(0,8,2.8),(1.5,1.5,5.6),house)
    clock=material("Clock face",(0.95,0.68,0.12),0.4,0.2)
    cube("Clock face",(0,7.22,4.5),(0.9,0.08,0.9),clock)
    hero=make_character("Hero", -1.4,0,hero_shirt,skin,pants)
    villager=make_character("Villager",2.2,1,other_shirt,skin,pants)
    start=1; end=85
    animate_character(hero,start,end,-1.4)
    animate_character(villager,start,end,2.2)
    # Shot-specific story prop
    propmat=material("Mystery prop",(0.85,0.18,0.12),0.35,0.25)
    if index==0:
        cube("Town rule sign",(-5,-1,1.5),(2.2,0.18,1.1),propmat)
    elif index==1:
        cube("Mysterious letter",(0,-0.7,2.1),(0.8,0.08,0.55),propmat)
    elif index==2:
        cube("Warning board",(4,-1,1.7),(1.6,0.15,1.3),propmat)
    elif index==3:
        bpy.ops.object.light_add(type="POINT",location=(0,0,4))
        bpy.context.object.data.energy=350
        bpy.context.object.data.color=(0.12,0.35,1.0)
    elif index==4:
        cube("Glowing doorway",(0,5.8,1.5),(1.7,0.18,3.0),clock)
    else:
        cube("Final clue",(0,-2,1.3),(1.2,0.2,0.8),propmat)
    bpy.ops.object.camera_add(location=(0,-13,6.5))
    cam=bpy.context.object; cam.data.lens=43
    target=Vector((0,1.2,1.6))
    for f,dx,dz in [(1,-1.8,0),(43,0,0.25),(85,1.8,0)]:
        cam.location=(dx,-13,6.5+dz)
        direction=target-cam.location
        cam.rotation_euler=direction.to_track_quat("-Z","Y").to_euler()
        cam.keyframe_insert(data_path="location",frame=f)
        cam.keyframe_insert(data_path="rotation_euler",frame=f)
    bpy.context.scene.camera=cam
    bpy.ops.object.light_add(type="AREA",location=(1,-5,9))
    light=bpy.context.object; light.data.energy=1300 if index<3 else 900; light.data.shape="DISK"; light.data.size=7
    bpy.ops.object.light_add(type="AREA",location=(-5,2,5))
    bpy.context.object.data.energy=400; bpy.context.object.data.size=5
    scene=bpy.context.scene
    scene.frame_start=1; scene.frame_end=85; scene.render.fps=12
    scene.render.resolution_x=720; scene.render.resolution_y=1280; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    if hasattr(scene,"eevee"):
        scene.eevee.taa_render_samples=8
    scene.render.image_settings.color_mode="RGB"
    scene.view_settings.view_transform="Standard"
    scene.view_settings.look="Medium High Contrast"
    scene.render.filepath=str(OUT/f"shot_{index+1}_")
    bpy.ops.render.render(animation=True)
    print("Rendered shot",index+1,label)

labels=["Town rule","Hero appears","The warning","The town changes","The secret door","The final reveal"]
for i,label in enumerate(labels):
    make_shot(i,label)
