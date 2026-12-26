from flask import Flask, jsonify, send_file
import subprocess, os

app = Flask(__name__)

SCRIPT = '''
import bpy
from mathutils import Vector
import math

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()

def bahan(nama, warna):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (*warna, 1)
    return m

hideung = bahan("hideung", (0.02, 0.02, 0.02))
bodas = bahan("bodas", (1, 1, 1))

def garis(a, b, kandel=0.045):
    a, b = Vector(a), Vector(b)
    tengah = (a + b) / 2
    bpy.ops.mesh.primitive_cylinder_add(radius=kandel, depth=(b - a).length, location=tengah)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(b - a)
    o.data.materials.append(hideung)

# awak
garis((0, 0, 1.55), (0, 0, 0.85))
# leungeun, nu katuhu ngacung
garis((0, 0, 1.4), (-0.55, 0, 1.05))
garis((0, 0, 1.4), (0.45, 0, 1.85))
# suku
garis((0, 0, 0.85), (-0.4, 0, 0))
garis((0, 0, 0.85), (0.4, 0, 0))
# sirah
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(0, 0, 1.9))
sirah = bpy.context.object
sirah.data.materials.append(bodas)
# panon
for x in (-0.1, 0.1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=(x, -0.26, 1.97))
    bpy.context.object.data.materials.append(hideung)

bpy.ops.object.camera_add(location=(0, -6, 1.1), rotation=(math.radians(90), 0, 0))
bpy.context.scene.camera = bpy.context.object
bpy.ops.object.light_add(type="SUN", location=(2, -3, 5))

s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 8
s.cycles.use_denoising = False
s.cycles.device = "CPU"
s.render.resolution_x = 360
s.render.resolution_y = 640
s.render.filepath = "/tmp/stickman.png"
s.world = bpy.data.worlds.new("dunya")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
bpy.ops.render.render(write_still=True)
'''

@app.route("/")
def home():
    return jsonify({"status": "ok", "message": "stickman blender api hirup"})

@app.route("/cek-blender")
def cek_blender():
    hasil = subprocess.run(["blender", "--version"], capture_output=True, text=True, timeout=30)
    return jsonify({"blender": hasil.stdout.splitlines()[0] if hasil.stdout else hasil.stderr})

@app.route("/gambar")
def gambar():
    with open("/tmp/scene.py", "w") as f:
        f.write(SCRIPT)
    hasil = subprocess.run(
        ["blender", "-b", "--factory-startup", "--python", "/tmp/scene.py"],
        capture_output=True, text=True, timeout=300,
    )
    if not os.path.exists("/tmp/stickman.png"):
        return jsonify({"error": hasil.stdout[-2000:], "stderr": hasil.stderr[-2000:]}), 500
    return send_file("/tmp/stickman.png", mimetype="image/png")