from pathlib import Path
from stage import make
from src.chart import compose
import cv2
import sys
import time

for name in sys.argv[1:] or ["sea", "ascent"]:
    stage = make(name)
    folder = Path("work/film") / name
    folder.mkdir(exist_ok=True, parents=True)
    start = time.perf_counter()
    for i in range(120):
        pano = stage.draw(3, 9, i)
        frame = compose(name, pano, 3, i)
        assert cv2.imwrite(
            str(folder / f"{i:03}.png"), frame[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]
        )
        if i % 24 == 23:
            print(name, i + 1, round(time.perf_counter() - start, 1), flush=True)
