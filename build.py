import json
from pathlib import Path
import shutil
from zipfile import ZipFile, ZIP_DEFLATED

from check import run

root = Path(__file__).resolve().parent
dist = root / "dist"
dist.mkdir(exist_ok=True)
runs = {mode: run(root / "example" / f"{mode}.json") for mode in ("replace", "dual")}
if [e["code"] for e in runs["replace"]["events"]] != [0, 0, 1] or not runs["dual"]["passed"]:
    raise RuntimeError("Fixture outcome changed. Inspect the contracts before building the replay.")
template = (root / "site.template.html").read_text(encoding="utf-8-sig")
payload = json.dumps(runs).replace("<", "\\u003c")
(dist / "index.html").write_text(template.replace("__RECORDINGS__", payload), encoding="utf-8")
shutil.copy2(root / "og.png", dist / "og.png")
with ZipFile(dist / "backread-kit.zip", "w", ZIP_DEFLATED) as kit:
    for path in [root / "check.py", root / "README.md", root / "compose.yaml",
                 *sorted((root / "example").glob("*.py")), *sorted((root / "example").glob("*.json"))]:
        kit.write(path, path.relative_to(root))
