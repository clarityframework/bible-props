"""Make the inspection packet from the full-size exposures."""

from render import SHOTS, NEAR, HOURS, directory
from PIL import Image
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
import io
import os
import json


def main():
    os.chdir(Path(__file__).resolve().parent)
    images = (
        [f"{h}_{k}" for k in SHOTS for h in HOURS]
        + ["near_" + k for k in NEAR]
        + ["scale_steps", "scale_portal"]
    )
    source = Path("out")
    timing = json.loads((source / "seconds.json").read_text())
    assert set(timing) == {k + ".jpg" for k in images if not k.startswith("scale_")}
    (directory("reports") / "seconds.json").write_text(json.dumps(timing, indent=2) + "\n")
    data = io.BytesIO()
    with ZipFile(data, "w", compression=ZIP_DEFLATED) as z:
        for name in images:
            p = source / (name + ".jpg")
            with Image.open(p) as img:
                assert img.size == (1920, 1080)
                img.verify()
            assert p.stat().st_size < 1000000
            z.write(p, p.name)
        for name in [
            "README.md",
            "直し方.md",
            "SOURCES.md",
            "弱い所.md",
            "検査.md",
            "reports/seconds.json",
            "reports/tests.json",
            "assets/places.json",
            "assets/layout.json",
        ]:
            z.write(name)
    assert data.tell() <= 25000000
    path = directory("preview") / "governor-court-1c-v1.zip"
    path.write_bytes(data.getvalue())
    print(path.name, path.stat().st_size)


if __name__ == "__main__":
    main()
