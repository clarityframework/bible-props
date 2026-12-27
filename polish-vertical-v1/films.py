from pathlib import Path
from stage import make
import cv2
import sys
import time

for name in sys.argv[1:] or ["tomb", "candle"]:
    stage = make(name)
    folder = Path("work/film") / name
    folder.mkdir(exist_ok=True, parents=True)
    start = time.perf_counter()
    for i in range(120):
        frame = stage.frame(i, 1080, 4, 3)
        assert cv2.imwrite(
            str(folder / f"{i:03}.png"), frame[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]
        )
        if i % 24 == 23:
            print(name, i + 1, round(time.perf_counter() - start, 1), flush=True)
