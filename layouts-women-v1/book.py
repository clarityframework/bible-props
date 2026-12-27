"""Freeze the editable studies, including non-selected variants."""

import json, csv
from pathlib import Path
from design import layout, brief
from measure import measure
from picks import choices


def dump(path, obj):
    Path(path).write_text(
        json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )


def card(d):
    n = d["scene"]
    c = d["camera"]
    return dict(
        name="women-" + n,
        kind="act",
        ja=d["name"],
        words=[d["name"], d["subject"], *sorted({x["asset"] for x in d["objects"] if x["is_subject"]})],
        module="read.py",
        call=f"get('{n}')",
        world="bible",
        hours=[d["hour"]],
        views=[
            dict(eye=c["eye_m"], look=c["look_m"], lens=c["lens_mm"], hour=d["hour"], says=d["subject"])
        ],
        light=dict(
            sun=d["light"]["toward_sun"], lamps=[d["light"]["lamp_m"]] if "lamp_m" in d["light"] else []
        ),
        never=["特定の史跡や人物の容貌の復元には使えない", "動作の実測値を含まない"],
        **{"from": "MIT / 資料.md • 構図の資料.md"},
    )


def build():
    out = []
    Path("checks").mkdir(exist_ok=True)
    with open("checks/views.csv", "w", encoding="utf8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            "code height lens sector foreground_pct subject_pct edge_delta_y95 text_fraction gradient gray_sd overlap_px".split()
        )
        for i in range(1, len(brief) + 1):
            for j in range(5):
                d = layout(i, j)
                key = d["code"]
                d.update(
                    scene=key[:-1],
                    selected=key in choices,
                    reason=choices.get(key),
                    hour="night"
                    if i == 6
                    else ("dusk" if i in (7, 11) and d["light"]["sun_altitude_deg"] < 12 else "day"),
                )
                measure(d)
                q = d["text_area"]
                v = d["view_test"]
                c = d["camera"]
                writer.writerow(
                    [
                        key,
                        c["height_class"],
                        c["lens_mm"],
                        d["light"]["direction_sector_deg"],
                        v["foreground_pct"],
                        v["subject_pct"],
                        v["edge_delta_y95"],
                        q["area"],
                        q["gradient_mean"],
                        q["sigma_y"],
                        q["overlaps_px"],
                    ]
                )
                if d["selected"]:
                    part = card(d)
                    dump(part["name"] + ".part.json", part)
                out.append(d)
    dump(
        "layouts.json",
        dict(
            version=1,
            units="m",
            up="+Z",
            floor_m=0,
            yaw="degrees, +X toward +Y",
            screen="left top, right and down",
            layouts=out,
        ),
    )


if __name__ == "__main__":
    build()
