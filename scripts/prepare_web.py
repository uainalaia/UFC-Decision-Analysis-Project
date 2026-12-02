"""Prepare only public web assets, without copying local assistant or signing files."""

import hashlib
import json
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
destination = ROOT / "public"
destination.mkdir(exist_ok=True)
research = ROOT / "web/research/data"
manifest_source = ROOT / "data/manifests/snapshot.json"
# In deployments the pinned manifest ships beside the model; raw archives stay out of Git.
if not manifest_source.exists():
    manifest_source = ROOT / "web/snapshot.json"
manifest = json.loads(manifest_source.read_text(encoding="utf-8"))
(research / "raw").mkdir(parents=True, exist_ok=True)
(research / "manifests").mkdir(parents=True, exist_ok=True)
for entry in manifest["files"]:
    target = research / "raw" / entry["file"]
    if not target.exists():
        request = urllib.request.Request(entry["url"], headers={"User-Agent": "MMA-Decision-Lab"})
        with urllib.request.urlopen(request, timeout=90) as response:
            target.write_bytes(response.read())
    if hashlib.sha256(target.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError("Research archive integrity check failed")
(research / "manifests/snapshot.json").write_text(json.dumps(manifest), encoding="utf-8")
for name in ("index.html", "brand.svg", "app.css", "app.js", "components.js", "analysis-view.js"):
    shutil.copy2(ROOT / "web" / name, destination / name)
shutil.copytree(ROOT / "web/images", destination / "images", dirs_exist_ok=True)
shutil.copytree(ROOT / "app/static/fonts", destination / "fonts", dirs_exist_ok=True)
shutil.copytree(ROOT / "app/static/fonts", destination / "app/static/fonts", dirs_exist_ok=True)
print("Public web assets prepared")
