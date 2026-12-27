from drylands import *
from store import *
from fit import gauge, checkroom

SITES = dict(
    camp=camp,
    road=road,
    house=estate,
    cell=prison,
    hall=palace,
    plenty=lambda: yard(True),
    famine=lambda: yard(False),
    gauge=lambda: gauge("Scale", [0, 0, 0]),
    fittings=checkroom,
)


def build(k):
    reset(381)
    if k in ITEMS:
        ITEMS[k](k, [0, 0, 0])
    else:
        SITES[k]()
    base = ROOT / "models"
    base.mkdir(exist_ok=True)
    save(base / (k + ".glb"), LAMPS)
    assert (base / (k + ".glb")).stat().st_size <= 30_000_000, k
    (base / (k + ".json")).write_text(json.dumps(dict(lamps=LAMPS), indent=2) + "\n")
    return parts


if __name__ == "__main__":
    import sys

    for k in sys.argv[1:] or list(SITES) + list(ITEMS):
        build(k)
