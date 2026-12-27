import sys, time

sys.path.insert(0, "src")
from stage import *

if __name__ == "__main__":
    r, w = map(int, sys.argv[1:3])
    folder = Path(sys.argv[3])
    folder.mkdir(parents=True, exist_ok=True)
    for i in list(map(int, sys.argv[4:])) or range(1, 21):
        start = time.time()
        s = make(i, r)
        a, counts = draw(s, 48, w, 1 if w < 900 else 3, 4 if w < 900 else 9)
        Image.fromarray(a).save(folder / f"{i:02}.jpg", quality=94, subsampling=0)
        print(i, *counts, np.round(a.mean(), 2), round(time.time() - start, 2), flush=True)
