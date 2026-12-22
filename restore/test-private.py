"""Exercise the offline reader with generated data only, never the user's files."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import hashlib
import json
import subprocess


def digest(b):
    return hashlib.sha256(b).hexdigest()


def csv(rows):
    return ("\r\n".join(rows)+"\r\n").encode("utf-8-sig")


def sample(folder):
    payload = {}
    for scope, count in (("refs",3),("options",2),("past/issues",5)):
        for i in range(count):
            name = ("sample.txt" if i == 0 and scope != "past/issues"
                    else (".gitignore" if i==1 else f"샘플_{i}.bin"))
            if i>1 and i%2:
                name = "자료/"+name
            payload[scope+"/"+name] = (scope+" "+str(i)).encode()+b"\x00\xff"+(b"A"*400)
    payload["prefs/help.md"] = b"fixture"
    rows = ["path,size,sha,kind,status"]
    with ZipFile(folder/"backup.zip","x") as archive:
        archive.writestr("test-root/",b"")
        archive.writestr("test-root/check.txt",b"fixture")
        for i,(name,data) in enumerate(payload.items()):
            archive.writestr("test-root/"+name,data,ZIP_DEFLATED if i%2 else ZIP_STORED)
            rows.append(f"{name},{len(data)},{digest(data)},test,포함")
    omitted=["path,type,status,reason"]
    for i in range(2):
        name=f"past/issues/skip{i}.json"
        rows.append(f"{name},0,{digest(b'')},test,보호 제외")
        omitted.append(f"{name},test,보호 제외,fixture")
    (folder/"inventory.csv").write_bytes(csv(rows))
    (folder/"omissions.csv").write_bytes(csv(omitted))
    names=["backup.zip","inventory.csv","omissions.csv"]
    hashes=[digest((folder/n).read_bytes()) for n in names]
    (folder/"sums.txt").write_text("".join(f"{h}  {n}\n" for h,n in zip(hashes,names)),encoding="utf-8")
    return payload


def verify_export(folder, expected, full):
    with ZipFile(folder/("full.zip" if full else "core.zip")) as exported:
        if exported.testzip() or len(set(exported.namelist())) != len(exported.namelist()):
            raise ValueError("Corrupt or duplicate output")
        original={p[9:]:exported.read(p) for p in exported.namelist() if p.startswith("original/")}
        want={p:b for p,b in expected.items() if full or not p.startswith("past/issues/")}
        if original != want or len(exported.namelist()) != len(want)+13:
            raise ValueError("Unexpected output file set or bytes")
        report=json.loads(exported.read("verification.json"))
        if not report["crc_checked"] or report["exported"]!=len(want) or report["history_included"]!=full:
            raise ValueError("Wrong report")
        if json.loads(exported.read("setup/private/settings.json"))["delivery"]["send_email"]:
            raise ValueError("Review mode should not enable email")
        print("Synthetic export verified:",len(original),"originals,",len(exported.namelist()),"total files")


if __name__=="__main__":
    with TemporaryDirectory() as name:
        folder=Path(name)
        payload=sample(folder)
        subprocess.run(["node",str(Path(__file__).with_suffix(".js")),str(folder)],check=True,timeout=120)
        for full in (False,True):
            verify_export(folder,payload,full)
