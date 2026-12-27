"""Recover the original observation stills from a prior gallery, before repacking it."""

from pathlib import Path
from zipfile import ZipFile
import sys

ROOT = Path(__file__).resolve().parent
if __name__ == "__main__":
    archive = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "preview/polish-visions-v1.zip"
    with ZipFile(archive) as z:
        for n, key in enumerate(("doors", "deep", "wheels", "glass", "valley", "city")):
            for version, member in [(1, f"blind/{2 * n}.jpg"), (2, f"second/{n}.jpg")]:
                out = ROOT / f"work/v{version}/{key}.jpg"
                out.parent.mkdir(parents=True, exist_ok=True)
                data = z.read(member)
                if out.exists() and data != out.read_bytes():
                    raise FileExistsError(out)
                out.write_bytes(data)
        print("Recovered 12 observation images")
