"""Download the official SO-101 MuJoCo model (with wrist camera) into ./model/.

Source: github.com/TheRobotStudio/SO-ARM100, Simulation/SO101.
Run: python arm_mcp/fetch_model.py
"""
import json
import pathlib
import urllib.request

RAW = "https://raw.githubusercontent.com/TheRobotStudio/SO-ARM100/main/Simulation/SO101/"
API = "https://api.github.com/repos/TheRobotStudio/SO-ARM100/contents/Simulation/SO101/assets"

out = pathlib.Path(__file__).resolve().parent / "model"
(out / "assets").mkdir(parents=True, exist_ok=True)

with urllib.request.urlopen(API, timeout=60) as r:
    stls = ["assets/" + f["name"] for f in json.load(r) if f["name"].endswith(".stl")]

for f in ["so101_new_calib_camera.xml", "joints_properties.xml", *stls]:
    dest = out / f
    if dest.exists() and dest.stat().st_size > 0:
        print("have", f)
        continue
    with urllib.request.urlopen(RAW + f, timeout=120) as r:
        dest.write_bytes(r.read())
    print("got ", f, dest.stat().st_size, "bytes")
