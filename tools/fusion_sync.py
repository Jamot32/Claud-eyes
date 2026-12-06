"""Sync this repo with the Claud-eyes project in Autodesk Fusion.

push  : rebuild script-owned parts, upload changed STEP/STL files to the Fusion
        project folder "repo" (view only in Fusion; the scripts own them).
pull  : export designs from the Fusion project folder "fusion" (Fusion owns them)
        into mech/fusion/ as .step + .f3d, ready to commit.
status: check that Fusion and its MCP server are reachable.

Talks to Fusion's built-in local MCP server (Preferences > General > API >
Fusion MCP Server), so it needs Fusion open on this machine. Free: no cloud API.
Standard library only; the rebuild step uses the project venv if it is found.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = os.environ.get("FUSION_MCP_URL", "http://127.0.0.1:27182/mcp")
PROJECT = "Claud-eyes"
STATE = ROOT / ".fusion_sync" / "state.json"
PART_SCRIPTS = ["camera_mount.py", "clearance_coupon.py", "cable_clip.py"]


class FusionMCP:
    def __init__(self, url=URL):
        self.url, self.sid, self.n = url, None, 0
        self._post({"method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "fusion_sync", "version": "1"}}})
        self._post({"method": "notifications/initialized"}, notify=True)

    def _post(self, msg, notify=False):
        msg = {"jsonrpc": "2.0", **msg}
        if not notify:
            self.n += 1
            msg["id"] = self.n
        req = urllib.request.Request(self.url, data=json.dumps(msg).encode(), headers={
            "Content-Type": "application/json", "Accept": "application/json, text/event-stream",
            **({"Mcp-Session-Id": self.sid} if self.sid else {})})
        with urllib.request.urlopen(req, timeout=600) as r:
            self.sid = self.sid or r.headers.get("Mcp-Session-Id")
            body = r.read().decode()
        return json.loads(body) if body else None

    def run_script(self, script, read_only=False):
        res = self._post({"method": "tools/call", "params": {"name": "fusion_mcp_execute", "arguments": {
            "featureType": "script", "object": {"script": script, "readOnly": read_only}}}})
        if "error" in res:
            raise RuntimeError(res["error"])
        out = json.loads(res["result"]["content"][0]["text"])
        if not out.get("success"):
            raise RuntimeError(out)
        return out.get("message", "")


def connect():
    try:
        return FusionMCP()
    except OSError as e:
        print(f"fusion_sync: Fusion MCP not reachable at {URL} ({e}); is Fusion open with its MCP server on? Skipping.")
        return None


# Fusion-side helpers, prepended to every script sent to Fusion.
FUSION_LIB = f"""
import adsk.core, adsk.fusion, json
PROJECT = {PROJECT!r}
def project():
    hub = adsk.core.Application.get().data.activeHub
    for i in range(hub.dataProjects.count):
        if hub.dataProjects.item(i).name == PROJECT:
            return hub.dataProjects.item(i)
    return hub.dataProjects.add(PROJECT)
def folder(name):
    root = project().rootFolder
    for i in range(root.dataFolders.count):
        if root.dataFolders.item(i).name == name:
            return root.dataFolders.item(i)
    return root.dataFolders.add(name)
def files(f):
    return [f.dataFiles.item(i) for i in range(f.dataFiles.count)]
"""


def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {"pushed": {}, "pulled": {}}


def save_state(s):
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(s, indent=1))


def venv_python():
    for p in [ROOT.parent / "Claud-eyes-venv" / "bin" / "python",
              ROOT.parent / "Claud-eyes-venv" / "Scripts" / "python.exe",
              ROOT.parent.parent / "Claud-eyes-venv" / "Scripts" / "python.exe"]:
        if p.exists():
            return str(p)
    return os.environ.get("CLAUD_EYES_PYTHON")


def build():
    py = venv_python()
    if not py:
        print("fusion_sync: no venv python found; using existing mech/out files")
        return
    for s in PART_SCRIPTS:
        r = subprocess.run([py, str(ROOT / "mech" / s)], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            print(f"fusion_sync: build failed for {s}, not uploading it\n{r.stdout[-800:]}{r.stderr[-800:]}")


def repo_parts():
    parts = sorted((ROOT / "mech" / "out").glob("*.step"))
    parts += sorted((ROOT / "mech" / "so101" / "stl").glob("*SO101*.stl"))
    return [p for p in parts if not p.name.startswith(("Prusa_", "Ender_"))]


def sha(p):
    data = p.read_bytes()
    if p.suffix.lower() == ".step":  # STEP headers carry a timestamp; ignore it
        data = re.sub(rb"FILE_NAME\(.*?\);", b"", data, count=1, flags=re.S)
    return hashlib.sha256(data).hexdigest()


def push(fx, rebuild=True):
    if rebuild:
        build()
    state = load_state()
    in_fusion = set(json.loads(fx.run_script(FUSION_LIB + """
def run(_context: str):
    print(json.dumps([f.name for f in files(folder("repo"))]))
""").strip().splitlines()[-1]))
    # changed locally, or missing in Fusion (an upload can fail after we started it)
    changed = [p for p in repo_parts() if state["pushed"].get(p.name) != sha(p) or p.stem not in in_fusion]
    if not changed:
        print("fusion_sync push: nothing changed")
        return
    script = FUSION_LIB + f"""
PATHS = {json.dumps([p.as_posix() for p in changed])}
def run(_context: str):
    dest = folder("repo")
    names = [p.split("/")[-1].rsplit(".", 1)[0] for p in PATHS]
    # Re-uploading the same name makes a duplicate, not a new version, so drop
    # the old copy first. Only ever touch the "repo" folder.
    blocked = set()
    for f in files(dest):
        if f.name in names:
            try:
                f.deleteMe()
            except RuntimeError:  # e.g. the previous upload is still processing
                blocked.add(f.name)
    done = []
    for p, n in zip(PATHS, names):
        if n not in blocked:
            dest.uploadFile(p)  # returns at once; never wait here, it blocks Fusion
            done.append(p)
    print(json.dumps(done))
"""
    done = set(json.loads(fx.run_script(script).strip().splitlines()[-1]))
    for p in changed:
        if p.as_posix() in done:
            state["pushed"][p.name] = sha(p)
    save_state(state)
    skipped = [p.name for p in changed if p.as_posix() not in done]
    print(f"fusion_sync push: uploaded {len(done)} file(s)" + (f"; still processing in Fusion, retry later: {', '.join(skipped)}" if skipped else ""))


def pull(fx):
    out_dir = ROOT / "mech" / "fusion"
    out_dir.mkdir(parents=True, exist_ok=True)
    state = load_state()
    script = FUSION_LIB + f"""
OUT = {out_dir.as_posix()!r}
SEEN = {json.dumps(state["pulled"])}
def run(_context: str):
    app = adsk.core.Application.get()
    done = []
    for f in files(folder("fusion")):
        if f.fileExtension != "f3d" or SEEN.get(f.name) == f.versionNumber:
            continue
        doc = app.documents.open(f, False)
        try:
            design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
            em = design.exportManager
            em.execute(em.createSTEPExportOptions(f"{{OUT}}/{{f.name}}.step"))
            em.execute(em.createFusionArchiveExportOptions(f"{{OUT}}/{{f.name}}.f3d"))
            done.append([f.name, f.versionNumber])
        finally:
            doc.close(False)
    print(json.dumps(done))
"""
    done = json.loads(fx.run_script(script).strip().splitlines()[-1] or "[]")
    for name, ver in done:
        state["pulled"][name] = ver
    save_state(state)
    print(f"fusion_sync pull: exported {len(done)} design(s) to mech/fusion/: " + ", ".join(n for n, _ in done) if done
          else "fusion_sync pull: nothing new in the Fusion 'fusion' folder")


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "status"
    if cmd not in ("push", "pull", "sync", "status"):
        sys.exit(__doc__)
    fx = connect()
    if not fx:
        return 0  # never block git
    if cmd == "status":
        print("fusion_sync: Fusion MCP reachable")
    if cmd in ("push", "sync"):
        push(fx, rebuild="--no-build" not in argv)
    if cmd in ("pull", "sync"):
        pull(fx)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
