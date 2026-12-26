from flask import Flask, jsonify, send_file, request
import subprocess, os, threading
app = Flask(__name__)
keur = {"jalan": False, "error": ""}

SCRIPT = r'''
import bpy, math, random, sys
from mathutils import Vector
teks = sys.argv[sys.argv.index("--")+1].lower()
random.seed(7)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
def bahan(w):
    m = bpy.data.materials.new("m"); m.diffuse_color = (*w, 1); return m
hideung, bodas = bahan((0,0,0)), bahan((1,1,1))
oranye, koneng = bahan((1,0.35,0)), bahan((1,0.8,0))
def tabung(k=0.05, mat=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=k, depth=1)
    o = bpy.context.object; o.rotation_mode = "QUATERNION"
    o.data.materials.append(mat or hideung); return o
def bal(r, mat=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r)
    o = bpy.context.object; o.data.materials.append(mat or hideung); return o
bagean = [tabung() for _ in range(9)] + [tabung(0.035)]
sirah = bal(0.28, bodas)
bpy.ops.mesh.primitive_torus_add(major_radius=0.28, minor_radius=0.022, rotation=(math.radians(90),0,0))
garis = bpy.context.object; garis.data.materials.append(hideung)
panon = [bal(0.035), bal(0.035)]
seuri = [tabung(0.018) for _ in range(6)]
seuneu = [(bal(random.uniform(0.04,0.1), oranye if i%2 else koneng), random.uniform(-1.2,1.2), random.random()) for i in range(20)] if "seuneu" in teks else []
def pose(t):
    ayun = math.sin(t*math.pi*4); cx, hip = 0.0, 0.9
    lk, rk = (-0.55,1.05), (0.55,1.05)
    sk, sr = (-0.42,0.02), (0.42,0.02); tk, tr = (-0.25,0.45), (0.25,0.45)
    if "lumpat" in teks or "lari" in teks:
        s = math.sin(t*math.pi*6); hip = 0.95+0.16*abs(s)
        sk = (-0.15+0.45*s, 0.25+0.2*max(0,-s)); sr = (0.15-0.45*s, 0.25+0.2*max(0,s))
        tk = (-0.2+0.3*s,0.55); tr = (0.2-0.3*s,0.55)
        lk = (-0.5,1.15+0.25*s); rk = (0.5,1.15-0.25*s)
    elif "nari" in teks or "joget" in teks:
        cx = 0.22*ayun; hip = 0.88+0.07*abs(ayun)
        lk = (-0.6,1.75+0.2*ayun); rk = (0.6,1.75-0.2*ayun)
    elif "gelut" in teks or "tinju" in teks:
        rk = (0.85 if math.sin(t*math.pi*6)>0 else 0.35, 1.45); lk = (-0.35,1.45)
        sk, sr = (-0.5,0.02), (0.5,0.02)
    else:
        rk = (0.55+0.18*ayun, 1.95)
    taktak = (cx, hip+0.62); cangkeng = (cx, hip)
    def tengah(a,b): return ((a[0]+b[0])/2, (a[1]+b[1])/2-0.08)
    lk2, rk2 = (cx+lk[0], lk[1]+hip-0.9), (cx+rk[0], rk[1]+hip-0.9)
    tk2, tr2 = (cx+tk[0], tk[1]+hip-0.9), (cx+tr[0], tr[1]+hip-0.9)
    garis2 = [(cangkeng,taktak),(taktak,tengah(taktak,lk2)),(tengah(taktak,lk2),lk2),
              (taktak,tengah(taktak,rk2)),(tengah(taktak,rk2),rk2),
              (cangkeng,tk2),(tk2,(cx+sk[0],sk[1])),(cangkeng,tr2),(tr2,(cx+sr[0],sr[1])),
              ((-1.3,0),(1.3,0))]
    return garis2, (cx, hip+0.95)
def pasang(o,a,b,y=0):
    a,b = Vector((a[0],y,a[1])), Vector((b[0],y,b[1]))
    o.location = (a+b)/2
    o.rotation_quaternion = Vector((0,0,1)).rotation_difference(b-a)
    o.scale = (1,1,(b-a).length)
s = bpy.context.scene; s.frame_start, s.frame_end = 1, 72
for f in range(1,73):
    s.frame_set(f); titik, hulu = pose((f-1)/72)
    for o,(a,b) in zip(bagean,titik):
        pasang(o,a,b)
        for p in ("location","rotation_quaternion","scale"): o.keyframe_insert(p, frame=f)
    sirah.location = (hulu[0],0,hulu[1]); garis.location = sirah.location
    for o in (sirah,garis): o.keyframe_insert("location", frame=f)
    for o,dx in zip(panon,(-0.1,0.1)):
        o.location = (hulu[0]+dx,-0.26,hulu[1]+0.07); o.keyframe_insert("location", frame=f)
    for i,o in enumerate(seuri):
        a1,a2 = math.radians(210+i*20), math.radians(230+i*20)
        pasang(o,(hulu[0]+0.13*math.cos(a1),hulu[1]+0.13*math.sin(a1)+0.03),
                 (hulu[0]+0.13*math.cos(a2),hulu[1]+0.13*math.sin(a2)+0.03),-0.27)
        for p in ("location","rotation_quaternion","scale"): o.keyframe_insert(p, frame=f)
    for o,x,fase in seuneu:
        o.location = (x,0.3,(((f/72)+fase)%1)*2.2); o.keyframe_insert("location", frame=f)
bpy.ops.object.camera_add(location=(0,-6,1.05), rotation=(math.radians(90),0,0))
s.camera = bpy.context.object
latar = (1,1,1)
for n,w in [("biru",(0.35,0.65,1)),("beureum",(1,0.3,0.3)),("koneng",(1,0.85,0.2)),("hideung",(0.05,0.05,0.08)),("hejo",(0.4,0.9,0.45))]:
    if n in teks: latar = w
s.render.engine = "BLENDER_WORKBENCH"
s.display.shading.light = "FLAT"; s.display.shading.color_type = "MATERIAL"
s.display.shading.background_type = "VIEWPORT"; s.display.shading.background_color = latar
s.render.resolution_x, s.render.resolution_y, s.render.fps = 360, 640, 24
s.render.image_settings.file_format = "FFMPEG"
s.render.ffmpeg.format, s.render.ffmpeg.codec = "MPEG4", "H264"
s.render.filepath = "/tmp/video.mp4"
bpy.ops.render.render(animation=True)
'''

def gawe(teks):
    keur["jalan"], keur["error"] = True, ""
    open("/tmp/scene.py","w").write(SCRIPT)
    if os.path.exists("/tmp/video.mp4"): os.remove("/tmp/video.mp4")
    h = subprocess.run(["blender","-b","--factory-startup","--python","/tmp/scene.py","--",teks],
                       capture_output=True, text=True, timeout=900)
    if not os.path.exists("/tmp/video.mp4")  or os.path.getsize("/tmp/video.mp4") < 10000: keur["error"] = h.stdout[-1500:] + h.stderr[-500:]
    keur["jalan"] = False

@app.route("/")
def home(): return jsonify({"status":"ok","contoh":"/video?teks=ngagupay"})

@app.route("/video")
def video():
    if not keur["jalan"]:
        threading.Thread(target=gawe, args=(request.args.get("teks","ngagupay"),), daemon=True).start()
    return '<meta http-equiv="refresh" content="5;url=/hasil">Keur ngarender bro, antosan...'

@app.route("/hasil")
def hasil():
    if keur["jalan"]:
        return '<meta http-equiv="refresh" content="5">Keur ngarender keneh bro, antosan...'
    if keur["error"]: return jsonify({"error":keur["error"]}), 500
    return send_file("/tmp/video.mp4", mimetype="video/mp4")

@app.route("/info")
def info():
    return jsonify({f: os.path.getsize("/tmp/"+f) for f in os.listdir("/tmp")})