from ground import Set
from procession import muster


def make(kind="march", clock=0, seed=70, count=None):
    if not 0 <= clock <= 10:
        raise ValueError("Seconds outside 0..10")
    if kind not in PARTS:
        raise ValueError(kind)
    s = Set(kind, seed, 2 if kind in ("march", "siege") else 1)
    s.clock = clock
    if kind in ("march", "flight"):
        s.track()
        s.shots = (
            [
                (
                    [-65, -16.1, 6.89],
                    [-34.5, 0, 1.16],
                    49,
                    0.002,
                    "dust",
                    "旗を追う五列の隊列",
                ),
                (
                    [-35, -10.2, 3.38],
                    [-19, 0, 1.42],
                    34,
                    0.003,
                    "dust",
                    "砂煙の上に続く槍先",
                ),
            ]
            if kind == "march"
            else [
                (
                    [-11, -11, 1.13],
                    [-7, 1, 1.38],
                    51,
                    0.006,
                    "flight",
                    "低い太陽、袋を背負う人、子ども",
                ),
                (
                    [5, -6.5, 1.36],
                    [-0.4, -0.3, 1],
                    49,
                    0.009,
                    "flight",
                    "荷と杖のある列",
                ),
            ]
        )
    else:
        from sites import build

        build(s)
    if kind in COUNTS:
        n = COUNTS[kind] if count is None else count
        if type(n) != int or not 0 <= n <= COUNTS[kind]:
            raise ValueError("Figure count")
        muster(s, kind, clock, n)
    return s


COUNTS = {"march": 500, "flight": 49, "ranks": 24, "runners": 24}
PARTS = {
    "siege": "丘から見る包囲",
    "march": "砂煙の行進",
    "street": "残された通り",
    "ranks": "壁を過ぎる兵の影",
    "runners": "急ぐ人たちの影",
    "flight": "荷を背負う列",
    "square": "夜明け前の処刑場",
    "ashes": "夜明けの空の広場",
}
from functools import lru_cache


@lru_cache(maxsize=1)
def _base(kind):
    from frame import batch

    return batch(make(kind, count=0))


def ground(kind, x, y):
    """Return the surveyed static surface at the horizontal coordinates in metres."""
    from view import trace

    a, index = trace(_base(kind), [[[x, y, 80], [x, y, -80]]])[0]
    if index < 0:
        raise ValueError("outside this set")
    return float(80 - a)
