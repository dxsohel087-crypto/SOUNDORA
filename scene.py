import bpy, math, os
from mathutils import Vector
from math import sin, cos, pi

OUT=os.environ.get("ACTION_CINEMA_OUT","output/action_cinema_silent.mp4")
FRAME_PATTERN=os.environ.get("ACTION_CINEMA_FRAMES","output/frames/frame_")
FPS=24
END=288
# Reset
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
s.render.resolution_x=1080; s.render.resolution_y=1920; s.render.resolution_percentage=int(os.environ.get("ACTION_CINEMA_RES_PERCENT","100"))
s.render.fps=FPS; s.frame_start=1; s.frame_end=END
s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGB"; s.render.image_settings.color_depth="8"; s.render.filepath=FRAME_PATTERN
s.world.color=(.008,.012,.022)
# Support both newer and older Blender releases.
available_transforms = {item.name for item in s.view_settings.bl_rna.properties["view_transform"].enum_items}
s.view_settings.view_transform = "AgX" if "AgX" in available_transforms else "Filmic"
available_looks = {item.name for item in s.view_settings.bl_rna.properties["look"].enum_items}
preferred_look = "AgX - Medium High Contrast" if "AgX - Medium High Contrast" in available_looks else "Medium High Contrast"
if preferred_look in available_looks:
 s.view_settings.look = preferred_look
s.camera=None
def material(n,c,metal=0,rough=.4):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
 return m
suit=material("Hero | midnight tactical fabric",(.018,.032,.052),.18,.32)
armor=material("Graphite armor",(.055,.075,.095),.55,.26)
skin=material("Natural warm skin",(.48,.235,.145),0,.48)
hair=material("Dark hair",(.012,.009,.008),0,.28)
boot=material("Leather boots",(.009,.012,.017),.18,.28)
red=material("Crimson insignia",(.48,.018,.012),.35,.28)
enemy=material("Enemy charcoal clothing",(.095,.025,.022),.15,.42)
metal=material("Industrial steel",(.09,.12,.15),.72,.3)
concrete=material("Wet concrete",(.025,.038,.052),.25,.22)
warm=material("Amber practical",(.95,.22,.045),.1,.3)
def smooth(o):
 if o.type=="MESH":
  for p in o.data.polygons:p.use_smooth=True
 return o
def uv(n,loc,scale,ma,parent=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc)
 o=bpy.context.object; o.name=n; o.scale=scale; o.data.materials.append(ma); smooth(o)
 if parent:o.parent=parent
 return o
def cube(n,loc,scale,ma,bevel=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
 if bevel:
  mod=o.modifiers.new("Soft manufactured edges","BEVEL"); mod.width=bevel; mod.segments=3
  o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
 return o
def rod(n,a,b,r,ma,parent=None,r2=None):
 a,b=Vector(a),Vector(b); d=b-a
 bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=(r if r2 is None else r2), radius2=r, depth=d.length, location=(a+b)/2)
 o=bpy.context.object; o.name=n; o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); o.data.materials.append(ma); smooth(o)
 if parent:o.parent=parent
 bevel=o.modifiers.new("Rounded edges","BEVEL"); bevel.width=.035; bevel.segments=3
 o.modifiers.new("Normals","WEIGHTED_NORMAL")
 return o
def human(name,x,y,scale,clothes,hero=False):
 root=bpy.data.objects.new(name+"_ROOT",None); s.collection.objects.link(root); root.location=(x,y,0); root.scale=(scale,)*3
 def P(o):o.parent=root;return o
 # silhouette: tailored torso, pelvis, neck and head
 P(uv(name+"_jacket",(0,0,1.48),(.36,.22,.48),clothes))
 P(uv(name+"_shoulderL",(-.34,0,1.78),(.19,.23,.17),armor if hero else clothes))
 P(uv(name+"_shoulderR",(.34,0,1.78),(.19,.23,.17),armor if hero else clothes))
 P(uv(name+"_pelvis",(0,.005,1.02),(.29,.2,.22),clothes))
 P(uv(name+"_neck",(0,0,1.99),(.105,.11,.16),skin))
 P(uv(name+"_head",(0,-.005,2.22),(.205,.19,.27),skin))
 P(uv(name+"_hair",(0,.015,2.39),(.21,.195,.14),hair))
 # face features oriented toward camera (-Y)
 P(uv(name+"_nose",(0,-.194,2.22),(.045,.052,.07),skin))
 for ex in [-.075,.075]:
  P(uv(name+"_eye",(ex,-.18,2.27),(.025,.012,.018),hair))
 # arms as articulated upper/lower segments, grouped under pivot empties
 pivots={}
 for side,sgn in [("L",-1),("R",1)]:
  shoulder=bpy.data.objects.new(name+"_"+side+"_SHOULDER",None); s.collection.objects.link(shoulder); shoulder.parent=root; shoulder.location=(sgn*.39,0,1.78); pivots[side]=shoulder
  rod(name+"_"+side+"_upper",(0,0,0),(sgn*.06,0,-.34),.105,clothes,shoulder,.13)
  elbow=bpy.data.objects.new(name+"_"+side+"_ELBOW",None); s.collection.objects.link(elbow); elbow.parent=shoulder; elbow.location=(sgn*.06,0,-.34)
  rod(name+"_"+side+"_forearm",(0,0,0),(sgn*.015,-.015,-.34),.082,armor if hero else clothes,elbow,.105)
  uv(name+"_"+side+"_glove",(sgn*.015,-.02,-.37),(.095,.09,.09),boot,elbow)
  pivots[side+"_elbow"]=elbow
 for side,sgn in [("L",-1),("R",1)]:
  hip=bpy.data.objects.new(name+"_"+side+"_HIP",None); s.collection.objects.link(hip); hip.parent=root; hip.location=(sgn*.16,0,.99); pivots["leg"+side]=hip
  rod(name+"_"+side+"_thigh",(0,0,0),(0,0,-.43),.14,clothes,hip,.18)
  knee=uv(name+"_"+side+"_knee",(0,0,-.43),(.13,.13,.13),armor if hero else clothes,hip)
  rod(name+"_"+side+"_shin",(0,0,-.47),(0,-.025,-.83),.095,clothes,hip,.12)
  uv(name+"_"+side+"_boot",(0,-.12,-.86),(.14,.25,.11),boot,hip)
 if hero:
  P(uv("Hero chest insignia",(0,-.221,1.58),(.09,.018,.085),red))
  P(cube("Hero left chest armor",(-.22,-.205,1.68),(.13,.045,.2),armor,.04))
  P(cube("Hero right chest armor",(.22,-.205,1.68),(.13,.045,.2),armor,.04))
 return root,pivots
# Ground and industrial warehouse
floor=cube("Wet warehouse floor",(0,3,-.13),(18,26,.25),concrete,.03)
for x in [-6.7,6.7]:
 cube("Warehouse steel column",(x,3,3),(.42,18,6),metal,.08)
 for z in [1,3,5]: cube("Column amber marker",(x-.22,2,z),(.035,1.1,.08),warm,.01)
for y in [-4,2,8,13]:
 cube("Rear wall",(0,y,3),(13,.28,6),metal,.06)
 for x in [-5,-2,2,5]:
  cube("Wall rib",(x,y-.17,3),(.08,.12,5.8),armor,.02)
# crates and practical lamps
for loc in [(-4,1,.7),(4,4,.7),(-4,8,.7)]:
 c=cube("Industrial cargo crate",loc,(1.4,1.3,1.4),armor,.1)
 for z in [.25,.7,1.15]: cube("Crate reinforcement",(loc[0],loc[1]-.67,z),(1.35,.05,.07),metal,.015)
for x in [-4,0,4]:
 bpy.ops.object.light_add(type="AREA",location=(x,1,5.6)); l=bpy.context.object; l.data.energy=650; l.data.color=(1,.27,.1); l.data.shape="RECTANGLE"; l.data.size=3; l.data.size_y=1
 l.rotation_euler=(Vector((x,2,0))-l.location).to_track_quat("-Z","Y").to_euler()
# hero and opponents
hero,h=human("SOHEL_HERO",0,7,1.0,suit,True)
v1,e1=human("ATTACKER_ONE",-1.45,1.8,.94,enemy,False)
v2,e2=human("ATTACKER_TWO",1.55,2.6,.94,enemy,False)
# animate root movement and readable staged action
def keyloc(o,f,loc):o.location=loc;o.keyframe_insert(data_path="location",frame=f)
def keyrot(o,f,rot):o.rotation_euler=rot;o.keyframe_insert(data_path="rotation_euler",frame=f)
# Hero walks into frame, closes distance, pivots into punch, recovers and rescues
for f,loc in [(1,(0,7,0)),(55,(0,4.4,0)),(90,(0,3.25,0)),(130,(0,3.0,0)),(185,(.25,2.8,0)),(235,(.25,2.4,0)),(288,(.25,2.0,0))]:keyloc(hero,f,loc)
for f,rot in [(1,(0,0,0)),(88,(0,0,0)),(112,(0,0,-.3)),(150,(0,0,.2)),(190,(0,0,0)),(288,(0,0,0))]:keyrot(hero,f,rot)
# Walking cycle
for piv,amp in [(h["L"],.55),(h["R"],.55),(h["legL"],.5),(h["legR"],.5)]:
 sign=-1 if piv in [h["R"],h["legR"]] else 1
 for f,a in [(1,-amp),(13,amp),(25,-amp),(37,amp),(49,-amp),(61,amp),(73,-amp),(85,0),(288,0)]:
  piv.rotation_euler.x=a*sign;piv.keyframe_insert(data_path="rotation_euler",index=0,frame=f)
# attack choreography
for piv,vals in [(h["R"],[(88,0),(103,-1.15),(116,.15),(132,0)]),(h["R_elbow"],[(88,0),(103,-.65),(116,.1),(132,0)]),(h["L"],[(88,0),(103,.65),(116,0)]),(h["L_elbow"],[(88,0),(103,-.5),(116,0)])]:
 for f,a in vals:piv.rotation_euler.x=a;piv.keyframe_insert(data_path="rotation_euler",index=0,frame=f)
# attacker one recoils and drops out of frame
for f,loc in [(1,(-1.45,1.8,0)),(88,(-1.45,1.8,0)),(108,(-1.25,1.4,.1)),(135,(-1.1,1.1,-.45)),(170,(-1.1,1.1,-.8)),(288,(-1.1,1.1,-.8))]:keyloc(v1,f,loc)
for f,rot in [(1,(0,0,0)),(105,(0,0,0)),(135,(.6,0,-.45)),(170,(1.1,0,-.7)),(288,(1.1,0,-.7))]:keyrot(v1,f,rot)
# second attacker approaches then retreats
for f,loc in [(1,(1.55,2.6,0)),(100,(1.55,2.6,0)),(145,(1.15,2.1,0)),(180,(2.6,1.6,0)),(230,(3.4,1.1,0)),(288,(3.4,1.1,0))]:keyloc(v2,f,loc)
for f,a in [(1,0),(125,0),(160,.5),(210,1.0),(288,1.0)]:v2.rotation_euler.z=a;v2.keyframe_insert(data_path="rotation_euler",index=2,frame=f)
# Camera with cinematic reframing and depth of field
bpy.ops.object.camera_add(location=(0,-10,2.6)); cam=bpy.context.object; cam.name="CINEMATIC_CAMERA"; s.camera=cam
cam.data.lens=52; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=4.0
focus=bpy.data.objects.new("Hero face focus",None); s.collection.objects.link(focus); focus.parent=hero; focus.location=(0,0,2.2); cam.data.dof.focus_object=focus
for f,loc,target,lens in [(1,(0,-10,2.8),(0,5.4,1.4),48),(55,(0,-7.6,2.6),(0,3.9,1.4),52),(90,(-1.8,-6.3,2.2),(0,2.6,1.4),58),(122,(-2.5,-5.7,2.4),(0,2.4,1.5),62),(170,(1.6,-6.5,2.5),(.2,2.2,1.3),54),(235,(.8,-5.8,2.5),(.2,2.2,1.4),58),(288,(.8,-5.8,2.5),(.2,2.2,1.4),58)]:
 cam.location=loc; cam.keyframe_insert(data_path="location",frame=f); cam.data.lens=lens; cam.data.keyframe_insert(data_path="lens",frame=f)
 # target via quaternion
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler();cam.keyframe_insert(data_path="rotation_euler",frame=f)
# Dramatic key/rim lights
def area(n,loc,target,power,color,size):
 bpy.ops.object.light_add(type="AREA",location=loc);o=bpy.context.object;o.name=n;o.data.energy=power;o.data.color=color;o.data.shape="DISK";o.data.size=size
 o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
area("Cool cinematic key",(1,-4,5),(0,2,1.5),1500,(.42,.62,1),5)
area("Hot amber rim",(-4,4,4),(0,2,1.5),1900,(1,.19,.055),3)
area("Blue back edge",(4,5,5),(0,2,1.5),1600,(.12,.32,1),3)
area("Soft face fill",(0,-5,2.8),(0,2,2),500,(1,.72,.52),3)
# Visible haze with volumetric cube
fogmat=bpy.data.materials.new("Atmospheric haze");fogmat.use_nodes=True
nodes=fogmat.node_tree.nodes; nodes.clear();out=nodes.new("ShaderNodeOutputMaterial");vol=nodes.new("ShaderNodeVolumePrincipled");vol.inputs["Density"].default_value=.012;vol.inputs["Color"].default_value=(.22,.31,.48,1);fogmat.node_tree.links.new(vol.outputs["Volume"],out.inputs["Volume"])
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,3,3));fog=bpy.context.object;fog.name="Atmosphere";fog.dimensions=(13,19,6);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);fog.data.materials.append(fogmat);fog.display_type="WIRE"
# Fine cinematic grain via compositor
s.use_nodes=True;nt=s.node_tree;nt.nodes.clear();rl=nt.nodes.new("CompositorNodeRLayers");comp=nt.nodes.new("CompositorNodeComposite");nt.links.new(rl.outputs["Image"],comp.inputs["Image"])
# smooth animation curves
for ob in bpy.data.objects:
 if ob.animation_data and ob.animation_data.action:
  for fc in ob.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation="BEZIER"
s.frame_set(1)
os.makedirs(os.path.dirname(OUT) or ".",exist_ok=True)
print("Rendering 12-second PNG frame sequence:",FRAME_PATTERN)
bpy.ops.render.render(animation=True)
print("VIDEO_FRAMES_RENDER_COMPLETE",FRAME_PATTERN)
