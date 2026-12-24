import bpy, math, os
from mathutils import Vector

OUT=os.environ.get("ACTION_CINEMA_OUT","/content/action_cinema.mp4")
FPS=24
FRAMES=240
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine="BLENDER_EEVEE"
s.render.resolution_x=480; s.render.resolution_y=854; s.render.resolution_percentage=100
s.render.fps=FPS; s.frame_start=1; s.frame_end=FRAMES
s.render.image_settings.file_format="FFMPEG"; s.render.ffmpeg.format="MPEG4"; s.render.ffmpeg.codec="H264"; s.render.filepath=OUT
s.world.color=(0.012,0.018,0.03)
def mat(n,c,metal=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=.42
 return m
suit=mat("Dark action suit",(.025,.045,.075),.25); skin=mat("Skin",(.48,.22,.12)); black=mat("Boots",(.006,.009,.016),.1); groundmat=mat("Wet street",(.018,.028,.045),.1); red=mat("Red detail",(.65,.025,.015),.2)
def ball(n,loc,scale,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=loc); o=bpy.context.object; o.name=n; o.scale=scale; o.data.materials.append(ma)
 for p in o.data.polygons:p.use_smooth=True
 return o
def rod(n,a,b,r,ma):
 a,b=Vector(a),Vector(b); mid=(a+b)/2
 bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=(b-a).length,location=mid); o=bpy.context.object; o.name=n; o.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler(); o.data.materials.append(ma); return o
bpy.ops.mesh.primitive_plane_add(size=100); bpy.context.object.data.materials.append(groundmat)
for x in [-3.2,3.2]:
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,2,2.8)); w=bpy.context.object; w.scale=(.15,10,2.8); w.data.materials.append(black)
root=bpy.data.objects.new("HERO_ROOT",None); s.collection.objects.link(root)
def parent(o):o.parent=root;return o
parent(ball("Torso",(0,0,1.55),(.39,.24,.57),suit))
parent(ball("Pelvis",(0,0,1.0),(.32,.22,.23),suit))
parent(ball("Head",(0,0,2.32),(.22,.21,.28),skin))
parent(ball("Hair",(0,.01,2.49),(.23,.22,.12),black))
parent(ball("Chest mark",(0,-.24,1.7),(.085,.025,.07),red))
armL=parent(rod("Left arm",(-.4,0,1.88),(-.58,0,1.25),.12,suit))
armR=parent(rod("Right arm",(.4,0,1.88),(.58,0,1.25),.12,suit))
legL=parent(rod("Left leg",(-.16,0,.92),(-.2,0,.18),.15,suit))
legR=parent(rod("Right leg",(.16,0,.92),(.2,0,.18),.15,suit))
parent(ball("Left boot",(-.2,-.08,.12),(.18,.27,.1),black)); parent(ball("Right boot",(.2,-.08,.12),(.18,.27,.1),black))
for f,y in [(1,4),(96,1.1),(120,.65),(240,.65)]:
 root.location=(0,y,0); root.keyframe_insert(data_path="location",frame=f)
for f,z in [(1,0),(12,.08),(24,0),(36,.08),(48,0),(60,.08),(72,0),(96,0)]:
 root.location.z=z; root.keyframe_insert(data_path="location",index=2,frame=f)
for ob,amp in [(armL,.45),(armR,.45),(legL,.4),(legR,.4)]:
 for f,v in [(1,-amp),(12,amp),(24,-amp),(36,amp),(48,-amp),(60,amp),(72,-amp),(96,0),(120,0)]:
  ob.rotation_euler.x=v if ob in (armL,legL) else -v; ob.keyframe_insert(data_path="rotation_euler",index=0,frame=f)
for f,v in [(120,0),(135,-1.15),(148,.15),(165,0)]:
 armR.rotation_euler.y=v; armR.keyframe_insert(data_path="rotation_euler",index=1,frame=f)
bpy.ops.object.camera_add(location=(0,-8.5,2.25)); cam=bpy.context.object
cam.rotation_euler=(Vector((0,.8,1.25))-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.lens=48; s.camera=cam
def light(n,loc,power,col,size):
 bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object; l.name=n; l.data.energy=power; l.data.color=col; l.data.shape="DISK"; l.data.size=size
 l.rotation_euler=(Vector((0,0,1.2))-l.location).to_track_quat("-Z","Y").to_euler()
light("Cool key",(2,-3,5),900,(.42,.58,1),4); light("Warm rim",(-3,2,3.5),1100,(1,.18,.07),3); light("Top light",(0,1,6),500,(.3,.45,1),3)
s.view_settings.view_transform="Standard"; s.view_settings.look="Medium High Contrast"
for ob in bpy.data.objects:
 if ob.animation_data and ob.animation_data.action:
  for fc in ob.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation="BEZIER"
s.frame_set(1); os.makedirs(os.path.dirname(OUT) or ".",exist_ok=True)
print("Rendering:",OUT); bpy.ops.render.render(animation=True); print("DONE:",OUT)
