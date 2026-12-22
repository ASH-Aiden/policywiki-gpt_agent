"""Check a downloaded KIAT repository without accessing Gmail or the network.

Python 3.10+. --snapshot reconstructs the masked reference plugin for comparison.
--preflight runs the actual HWPX/PDF checks, using existing dependencies only.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = ROOT / "kiat-policy-agent"
PLUGIN = BASE / "plugins/kiat-policy-publication"
SKILLS = PLUGIN / "skills"
SELECT = SKILLS / "kiat-select-topics/scripts"
TYPESET = SKILLS / "kiat-typeset-hwpx"
RENDER = SKILLS / "kiat-render-pdf"
ARCHIVE = "5eac130f989255028d7feee9d0cadb5515e93daa7574a6bdca93390921862662"
NOTO = "cba0f7668c053d6bf66816b8823ea14a2d0ca1d6753912ff982123693780ae59"

def require(ok, description):
    if not ok:
        raise ValueError(description)

def read(path):
    return path.read_text(encoding="utf-8")

def obj(path):
    return json.loads(read(path))

def safe(root, name):
    parts = PurePosixPath(name).parts
    require(parts and ".." not in parts and not PurePosixPath(name).is_absolute()
            and "\\" not in name and ":" not in name, "Invalid path: "+name)
    dest = (root / name).resolve()
    require(dest.is_relative_to(root.resolve()), "Escaping path: "+name)
    return dest

def check_lock():
    lock = obj(HERE / "files.lock.json")
    for name, row in lock["files"].items():
        path = safe(ROOT, name)
        raw = path.read_bytes()
        data = b"blob %d\0" % len(raw) + raw
        require(len(raw) == row["bytes"] and hashlib.sha1(data, usedforsecurity=False).hexdigest() == row["git_blob"],
                "Download mismatch: "+name+" (check line endings and revision)")
        if name.endswith(".json"):
            json.loads(raw)
        if name.endswith(".py"):
            compile(raw, str(path), "exec")
    print("Verified Git blobs:", len(lock["files"]), "(lock file itself excluded)")

def check_bundle():
    profile = obj(BASE / "config/agent.json")
    docs = {key:read(safe(ROOT,name)) for key,name in profile["source_paths"].items()}
    body = read(HERE / "data.js").strip()
    prefix = "const KIAT_DATA = "
    require(body.startswith(prefix) and body.endswith(";"), "Malformed data.js")
    require(json.loads(body[len(prefix):-1]) == {"profile":profile, "docs":docs}, "Stale setup kit")
    skills = sorted(p.parent.name for p in SKILLS.glob("*/SKILL.md"))
    require(len(skills) == 13 and skills == sorted(profile["skills"]), "Skill mismatch")
    require(sorted(obj(HERE / "personal-interfaces.json")) == skills, "Interface inventory")
    for folder in (ROOT,BASE):
        entry = obj(folder / ".agents/plugins/marketplace.json")["plugins"][0]
        require(safe(folder, entry["source"]["path"]) == PLUGIN and entry["name"] == PLUGIN.name, "Marketplace path")
    for name in ("plugin.json",".codex-plugin/plugin.json"):
        plugin = obj(PLUGIN / name)
        require(plugin["name"] == PLUGIN.name and plugin["version"] == profile["marketplace"]["version"], name)
    require("gmail" in obj(PLUGIN / ".app.json")["apps"], "Gmail reference")
    baseline = json.loads(docs["settings"])
    require(baseline["mode"] == "review" and not baseline["schedule"]["enabled"]
            and not any(baseline["delivery"].values()), "Unexpected delivery defaults")
    print("Verified 13 skills, both marketplaces, manifests and browser data")

def check_template():
    template = TYPESET / "assets/KIAT_PolicyBrief_template.hwpx"
    with ZipFile(template) as z:
        names = z.namelist()
        require(z.testzip() is None and len(names) == len(set(names)), "HWPX CRC or duplicate entry")
        require("Contents/header.xml" in names and "Contents/section3.xml" in names, "Missing HWPX sections")
        xml = [n for n in names if n.endswith((".xml",".hpf"))]
        for name in xml:
            ET.fromstring(z.read(name))
        print("HWPX verified:",len(names),"entries,",len(xml),"XML/HPF")
    for f in (TYPESET / "assets/fonts").iterdir():
        if f.is_file():
            require(f.read_bytes() == (RENDER / "assets/fonts" / f.name).read_bytes(), "Font pair "+f.name)
    for name in ("hwpx2pdf.py","pdf_references.py"):
        require((TYPESET / "scripts" / name).read_bytes() == (RENDER / "scripts" / name).read_bytes(), name)

def reconstruct():
    overlay = obj(HERE / "operating-source.json")
    files = {}
    for entry in overlay["files"]:
        path,kind = entry["path"],entry["kind"]
        source = safe(PLUGIN, path)
        require(path not in files, "Repeated path "+path)
        if kind == "xz":
            packed = Path(str(source)+".xz").read_bytes()
            require(hashlib.sha256(packed).hexdigest()==ARCHIVE, "Damaged Noto archive")
            data = lzma.decompress(packed)
            require(hashlib.sha256(data).hexdigest()==NOTO, "Noto restoration failed")
        elif kind == "overlay":
            original = source.read_bytes().decode("utf-8").split("\n")
            parts = []
            for block in entry["lines"]:
                if isinstance(block, str):
                    parts.append(block)
                else:
                    first,stop=block
                    require(0 <= first < stop <= len(original), "Invalid source slice "+path)
                    parts.append("\n".join(original[first:stop]))
            data = "\n".join(parts).encode("utf-8")
        else:
            require(kind in {"same","asset","redacted_template"}, "Unexpected kind "+kind)
            data = source.read_bytes()
        if kind not in {"overlay","redacted_template"}:
            require(len(data)==entry["source_bytes"], "Size mismatch "+path)
        if path.endswith(".py"):
            compile(data, path, "exec")
        if path.endswith(".json"):
            json.loads(data)
        files[path] = data
    require(len(files)==68, "Expected 68 reference files")
    print("Reconstructed 68 reference paths including two Noto OTFs. Account fields and sample imprint remain masked.")
    return files

def run(*args, cwd=ROOT):
    cmd = [sys.executable,"-B","-X","utf8",*map(str,args)]
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,encoding="utf-8",timeout=180)
    if result.returncode:
        raise RuntimeError(result.stdout+"\n"+result.stderr)
    return result

def check_rules():
    result = run("-m","unittest","discover","-s",".","-p","test_cloud_issue.py",cwd=SELECT)
    print(result.stderr.strip())
    require("Ran 0 tests" not in result.stderr, "No tests found")
    check = run(SELECT / "cloud_issue.py",BASE / "examples/gmail-sent.synthetic.json",
                "--expected-mailbox","editor@example.invalid")
    out = json.loads(check.stdout)
    require(out["current_primary_review_satisfied"] and out["candidates"][0]["status"]=="exclude_duplicate",
            "Synthetic Gmail case failed")
    print("Synthetic Gmail check passed: formal DOI duplicate excluded")

def snapshot(files):
    folder = BASE / "private/masked-reference"
    folder.mkdir(parents=True, exist_ok=False)
    with ZipFile(folder / "reference-1.0.4-MASKED.zip","x",compression=ZIP_DEFLATED) as archive:
        for key,value in files.items():
            archive.writestr(key,value)
    with ZipFile(TYPESET / "assets/KIAT_PolicyBrief_template.hwpx") as template:
        for item in template.infolist():
            if not item.is_dir():
                dest = safe(folder / "template",item.filename)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(template.read(item))
    print("Reference only, do not enable as a second sender:",folder)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot",action="store_true",help="Write masked reference and extracted HWPX in private/")
    parser.add_argument("--preflight",action="store_true",help="Check both real PDF renderer paths")
    opt=parser.parse_args()
    check_lock()
    check_bundle()
    check_template()
    files = reconstruct()
    check_rules()
    if opt.preflight:
        for root in (TYPESET,RENDER):
            result = run(TYPESET / "scripts/cloud_pipeline.py","--check-only","--render-root",root)
            report = json.loads(result.stdout)["preflight"]
            require(report["ready"] and report["font_file_count"]==7,"Renderer unavailable: "+root.name)
            print(root.name,"ready, fonts:",report["font_file_count"])
    if opt.snapshot:
        snapshot(files)
    print("Offline checks only. No live connector, delivery, rendering or visual acceptance tested.")

if __name__ == "__main__":
    main()
