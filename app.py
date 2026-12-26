from flask import Flask, jsonify
import subprocess

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"status": "ok", "message": "stickman blender api hirup"})

@app.route("/cek-blender")
def cek_blender():
    hasil = subprocess.run(
        ["blender", "--version"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return jsonify({"blender": hasil.stdout.splitlines()[0] if hasil.stdout else hasil.stderr})