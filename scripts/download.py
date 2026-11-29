import hashlib
import json
import shutil
import time
import urllib.request
import zipfile

from common import ROOT, directory

URL = "https://physionet.org/files/cgmacros/1.0.0/CGMacros_dateshifted365.zip"
ARCHIVE_SHA256 = "05c8b0e6f1a2757050aced55ce4bf6ab2ac9b30f2fd8ca193056812d9c621d4d"


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_raw():
    manifest = ROOT / "metadata/checksums.sha256"
    if not manifest.exists():
        return False
    for line in manifest.read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        path = ROOT / name
        if not path.is_file() or sha256(path) != expected:
            return False
        path.chmod(0o444)
    return True


def main():
    if verify_raw():
        print("Raw files verified (SHA-256); using existing data.", flush=True)
        return
    cache = directory("data/cache")
    archive = cache / "CGMacros_dateshifted365.zip"
    if not archive.exists() or sha256(archive) != ARCHIVE_SHA256:
        partial = archive.with_suffix(".part")
        for attempt in range(3):
            try:
                print("Downloading official CGMacros archive (657 MB)...", flush=True)
                with urllib.request.urlopen(URL, timeout=120) as response, partial.open("wb") as out:
                    shutil.copyfileobj(response, out, length=1024 * 1024)
                if sha256(partial) != ARCHIVE_SHA256:
                    raise ValueError("The archive does not match the publisher's SHA-256.")
                partial.replace(archive)
                break
            except (OSError, ValueError):
                partial.unlink(missing_ok=True)
                if attempt == 2:
                    raise
                time.sleep(2)
    raw = directory("data/raw")
    members = []
    with zipfile.ZipFile(archive) as zipped:
        for name in sorted(zipped.namelist()):
            filename = name.rsplit("/", 1)[-1]
            if filename == "bio.csv" or (filename.startswith("CGMacros-") and filename.endswith(".csv")):
                dest = raw / filename
                if dest.exists():
                    dest.chmod(0o644)
                dest.write_bytes(zipped.read(name))
                dest.chmod(0o444)
                members.append(name)
    if len(members) != 46:
        raise ValueError(f"Expected 45 participant files and bio.csv; found {len(members)}.")
    if (ROOT / "metadata/checksums.sha256").exists() and not verify_raw():
        raise ValueError("Extracted raw-file checksums differ from the recorded manifest.")
    directory("results")
    (ROOT / "results/acquisition.json").write_text(json.dumps({
        "url": URL, "archive_sha256": ARCHIVE_SHA256, "members": members
    }, indent=2) + "\n")
    print(f"Verified archive; extracted {len(members)} read-only CSV files.", flush=True)


if __name__ == "__main__":
    main()
