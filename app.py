from flask import Flask, jsonify, send_file, request
import subprocess, os

app = Flask(__name__)

SCRIPT = r'''
import bpy, math, random, sys
from mathutils import Vector

teks = sys.argv[sys.argv.index("--") + 1].lower() if "--" in sys.argv else "ngagupay"
random.seed(7)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()

def bahan(nama, warna, caang=0):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs[0].default_value = (*warna, 1)
    if caang:
        bsdf.inputs["Emission Color"].default_value = (*warna, 1)
        bsdf.inputs["Emission Strength"].default_value = caang
    return m

hideung = bahan("hideung", (0.01, 0.01, 0.01))
bodas = bahan("bodas", (1, 1, 1))
oranye = bahan("oranye", (1, 0.35, 0), 2)
koneng = bahan("koneng", (1, 0.8, 0), 2)

def tabung(kandel=0.05):
    bpy.ops.mesh.primitive_cylinder_add(radius=kandel, depth=1)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.data.materials.append(hideung)
    return o

def bal(r, mat=hideung):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r)
    o = bpy.context.object
    o.data.materials.append(mat)
    return o

ngaran = ["awak","leungeun_kenca1","leungeun_kenca2","leungeun_katuhu1","leungeun_katuhu2",
          "suku_kenca1","suku_kenca2","suku_katuhu1","suku_katuhu2","taneuh"]
bagean = {n: tabung(0.035 if n == "taneuh" else 0.05) for n in ngaran}
sendi = [bal(0.065) for _ in range(6)]

sirah = bal(0.28, bodas)
bpy.ops.mesh.primitive_torus_add(major_radius=0.28, minor_radius=0.022,
                                 rotation=(math.radians(90), 0, 0))
garis_sirah = bpy.context.object
garis_sirah.data.materials.append(hideung)
panon = [bal(0.035), bal(0.035)]
seuri = [tabung(0.018) for _ in range(6)]

seuneu = []
if "seuneu" in teks:
    for i in range(24):
        seuneu.append((bal(random.uniform(0.04, 0.1), oranye if i % 2 else koneng),
                       random.uniform(-1.2, 1.2), random.random()))

def pose(t):
    ayun = math.sin(t * math.pi * 4)
    cx, hip = 0.0, 0.9
    lk = (-0.55, 1.05); rk = (0.55, 1.05)
    suku_k, suku_r = (-0.42, 0.02), (0.42, 0.02)
    tuur_k, tuur_r = (-0.25, 0.45), (0.25, 0.45)
    if "ngagupay" in teks or "dadah" in teks:
        rk = (0.55 + 0.18 * ayun, 1.95)
    elif "lumpat" in teks or "lari" in teks:
        hip = 0.95 + 0.16 * abs(math.sin(t * math.pi * 6))
        s = math.sin(t * math.pi * 6)
        suku_k = (-0.15 + 0.45 * s, 0.25