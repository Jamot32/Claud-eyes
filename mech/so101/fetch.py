"""Download the official SO-ARM101 follower-arm STL files into ./stl/.

Source: github.com/TheRobotStudio/SO-ARM100, README "Printing the Parts" ->
Individual Part Files (Common Parts + Follower-Specific Parts), plus the
official pre-oriented full-plate follower files for reference.
Run: python mech/so101/fetch.py
"""
import pathlib
import urllib.parse
import urllib.request

REPO = "https://raw.githubusercontent.com/TheRobotStudio/SO-ARM100/main/"
FILES = [
    # Common parts (README: one of each per arm)
    "STL/SO101/Individual/Base_motor_holder_SO101.stl",
    "STL/SO101/Individual/Base_SO101.stl",
    "STL/SO101/Individual/Motor_holder_SO101_Base.stl",
    "STL/SO101/Individual/Motor_holder_SO101_Wrist.stl",
    "STL/SO101/Individual/Under_arm_SO101.stl",
    "STL/SO101/Individual/Upper_arm_SO101.stl",
    "STL/SO101/Individual/Rotation_Pitch_SO101.stl",
    "STL/SO101/Individual/Wrist_Roll_Pitch_SO101.stl",
    "STL/SO101/Individual/WaveShare_Mounting_Plate_SO101.stl",
    # Follower-specific parts
    "STL/SO101/Individual/Moving_Jaw_SO101.stl",
    "STL/SO101/Individual/Wrist_Roll_Follower_SO101.stl",
    # Official all-in-one follower plates (pre-oriented, z up)
    "STL/SO101/Follower/Ender_Follower_SO101.stl",
    "STL/SO101/Follower/Prusa_Follower_SO101.stl",
]

out = pathlib.Path(__file__).resolve().parent / "stl"
out.mkdir(exist_ok=True)
for f in FILES:
    dest = out / pathlib.Path(f).name
    if dest.exists() and dest.stat().st_size > 0:
        print("have", dest.name)
        continue
    url = REPO + urllib.parse.quote(f)
    with urllib.request.urlopen(url, timeout=60) as r:
        data = r.read()
    dest.write_bytes(data)
    print("got ", dest.name, len(data), "bytes")
