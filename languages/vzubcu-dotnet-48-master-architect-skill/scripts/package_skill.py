"""Build a deterministic portable skill ZIP and SHA-256 checksum."""
import argparse
import hashlib
import re
from pathlib import Path
import zipfile
from sync_bundles import ROOT,CANONICAL,NAME,bundle_files
from validate_skill import validate

def package(out):
    validate()
    version=(ROOT/"VERSION").read_text().strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+",version):
        raise ValueError("Invalid VERSION")
    out.mkdir(parents=True,exist_ok=True)
    archive=out/(NAME+"-"+version+".zip")
    entries={NAME+"/"+p.as_posix():v.read_bytes() for p,v in bundle_files(CANONICAL).items()}
    entries[NAME+"/VERSION"]=(version+"\n").encode()
    entries[NAME+"/LICENSE"]=(ROOT/"LICENSE").read_bytes()
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,data in sorted(entries.items()):
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_bytes((digest+"  "+archive.name+"\n").encode("ascii"))
    return archive,digest
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=ROOT/"dist")
    a=p.parse_args()
    archive,digest=package(a.out)
    print(archive,digest)
if __name__=="__main__":
    main()
