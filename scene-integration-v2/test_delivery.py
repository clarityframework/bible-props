"""Cross-check the offline album, camera records, manifest provenance and quality tables."""

from pathlib import Path
import csv, json
from zipfile import ZipFile
from PIL import Image


def table(p):
    with open(p) as f:
        return list(csv.DictReader(f))


def data(p):
    return json.loads(Path(p).read_text())


def test():
    cards = {d["branch"]: d for d in map(data, Path("cards").glob("*.json"))}
    assert len(cards) == 14
    rows = table("使った部品.csv")
    for row in rows:
        card = cards[row["branch"]]
        assert card["commit"] == row["commit"] and card["repository"] == row["repository"]
    eras = table("results/時代.csv")
    hist = [data(f"history/round{r}.json") for r in [1, 2]]
    for i in range(1, 21):
        d = data(f"scenes/{i:02}.json")
        assert d["era"] == eras[i - 1]["区分"]
        assert all(h[str(i)].get("view", d["view"]) == d["view"] for h in hist)
        seq = [r for r in rows if int(r["番号"]) == i]
        assert set(r["kind"] for r in seq) >= {"place", "act"}
        assert len([r for r in seq if r["kind"] == "person"]) == 2 or any(r["kind"] == "pair" for r in seq)
        for p in ["original", "round1", "round2", "round3"]:
            with Image.open(f"{p}/{i:02}.jpg") as a:
                if p != "original":
                    assert a.size == (1152, 648)
                a.verify()
    for r in [1, 2, 3]:
        reviews = table(f"round{r}/review.csv")
        assert len(reviews) == 20 and len(table(f"round{r}/contacts.csv")) == 20
        for row in reviews:
            assert [int(row[k]) for k in ["tracked_people", "frames", "snapshots"]] == [2, 121, 5]
            assert min(int(row[k]) for k in ["visible_pixels_A", "visible_pixels_B"]) > 0
            if r == 3:
                assert all(
                    int(row[k]) == 0
                    for k in [
                        "possible_unsupported_groups",
                        "coplanar_pairs",
                        "motion_flags",
                        "deep_collision",
                        "unchecked",
                    ]
                )
    z = Path("preview/twenty.zip")
    assert z.stat().st_size <= 25_000_000
    with ZipFile(z) as files:
        assert len(files.namelist()) == 44 and files.testzip() is None
        for i in range(1, 21):
            for name, r in [("first", 1), ("third", 3)]:
                assert files.read(f"{name}/{i:02}.jpg") == Path(f"round{r}/{i:02}.jpg").read_bytes()
        assert files.read("index.html") == Path("src/album.html").read_bytes()
        assert len(table("results/frames.csv")) == 360
        video = table("results/motion.csv")
        assert [r["scene"] for r in video] == ["03", "11", "18"]
        for row in video:
            assert [int(row[k]) for k in ["frames", "flashes", "jumps"]] == [120, 0, 0]
            name = row["scene"] + ".mp4"
            assert files.getinfo(name).file_size > 0
            if (Path("work") / name).exists():
                assert files.read(name) == (Path("work") / name).read_bytes()
    print("14 inputs, 20 cameras, 80 pictures, 3 movies, 44 archive entries")


if __name__ == "__main__":
    test()
