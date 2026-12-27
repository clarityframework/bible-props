"""Decoded image tests. Ratios are fractions of full white or of screen area."""

from movie import *
from collections import deque
import csv


def write(file, keys, rows):
    with open("results/" + file + ".csv", "w", newline="") as stream:
        csv.writer(stream, lineterminator="\n").writerows([keys.split(), *rows])


def cycles(x, delta=0.1):
    # Hysteresis on area averages. Count full bright-dark-bright (or inverse) excursions.
    lo = x[0].copy()
    hi = x[0].copy()
    sign = np.zeros_like(lo)
    changes = []
    for value in x:
        up = (sign <= 0) & (value - lo >= delta)
        down = (sign >= 0) & (hi - value >= delta)
        hi = np.where(down, value, np.maximum(hi, value))
        lo = np.where(up, value, np.minimum(lo, value))
        sign = np.where(up, 1, np.where(down, -1, sign))
        changes.append(up | down)
    max_flips = max(np.sum(changes[i : i + FPS], axis=0).max() for i in range(len(changes) - FPS + 1))
    return int(max_flips) // 2


def stats(k):
    path = OUT / (k + ".mp4")
    info = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v",
                "-show_streams",
                "-show_entries",
                "frame=best_effort_timestamp_time",
                "-print_format",
                "json",
                str(path),
            ]
        )
    )
    stream = info["streams"][0]
    assert (stream["width"], stream["height"]) == (W, H)
    assert stream["avg_frame_rate"] == "24/1" and abs(float(stream["duration"]) - DURATION) < 1e-6
    pts = V([float(item["best_effort_timestamp_time"]) for item in info["frames"]])
    assert len(pts) == N and abs(pts - np.arange(N) / FPS).max() < 1e-6
    levels = np.arange(256, dtype="f") / 255
    lin_rgb = np.where(levels <= 0.04045, levels / 12.92, ((levels + 0.055) / 1.055) ** 2.4)
    samples = []
    rows = []
    past = None
    last = deque(maxlen=8)
    peaks = []
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-threads",
        "2",
        "-i",
        str(path),
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE) as proc:
        for j in range(N):
            rgb = np.frombuffer(proc.stdout.read(W * H * 3), dtype="u1").reshape(H, W, 3)
            r, g, b = [lin_rgb[rgb[..., n]] for n in range(3)]
            y = r * 0.2126 + g * 0.7152 + b * 0.0722
            # Independent measurements over full frame and 8 x 8 regions.
            samples.append(y.reshape(8, H // 8, 8, W // 8).mean((1, 3)))
            delta = y - past if past is not None else y * 0
            red = r - g - b
            hot = (r > 0.8 * (r + g + b)) & (red > 0.0625)
            d = np.where(delta >= 0.10, 1, np.where(delta <= -0.10, -1, 0)).astype("i1")
            if past is not None:
                d[(hot | prevhot) & (abs(red - prered) > 0.0625)] = np.sign(
                    (red - prered)[(hot | prevhot) & (abs(red - prered) > 0.0625)]
                )
            # A flash contains two opposite transitions on the same area.
            reverse = np.zeros_like(y, bool)
            for past_dir in last:
                reverse |= d * past_dir < 0
            one = float((last[-1] * d < 0).mean()) if last else 0.0
            area = float(reverse.mean())
            jump = max(abs(float(delta.mean())), float(np.abs(delta).mean()))
            rows.append(
                [
                    k,
                    j,
                    pts[j],
                    float(y.mean()),
                    jump,
                    float((d != 0).mean()),
                    area,
                    one,
                    float(rgb.mean() / 255),
                ]
            )
            last.append(d)
            past = y
            prered = red
            prevhot = hot
    assert proc.returncode == 0
    a = V([row[3:] for row in rows])
    c = max(cycles(V(samples)), cycles(a[:, 0, None]))
    jumps = np.count_nonzero((a[:, 1] >= 0.06) | (a[:, 4] >= 0.005))
    flashes = np.count_nonzero(a[:, 3] >= 0.005)
    ratios = []
    for i in (0, 5):
        means = a[:, i]
        # Test every window, including subsecond peaks.
        windows = np.lib.stride_tricks.sliding_window_view(means, FPS + 1)
        ratios.append(round(float(np.max(np.ptp(windows, axis=1) / windows.min(axis=1))), 7))
    summary = [
        k,
        len(rows),
        round(float(a[:, 1].max()), 7),
        round(float(a[:, 3].max()), 7),
        round(float(a[:, 4].max()), 7),
        *ratios,
        c,
        int(flashes),
        int(jumps),
    ]
    print(summary, flush=True)
    return summary, rows


if __name__ == "__main__":
    scores = []
    measures = []
    for k in sys.argv[1:] or films:
        a, b = stats(k)
        scores.append(a)
        measures.extend(b)
    write(
        "frames",
        "scene frame sec Y avg_abs_delta transition_pixels opposite_8frames opposite_1frame rgb_mean",
        measures,
    )
    write(
        "motion",
        "scene frames max_abs_delta opposite8 opposite1 max_Y_per_second max_RGB_per_second cycles_in_1s flashes jumps",
        scores,
    )
    assert all(s[-1] == 0 and s[-2] == 0 and s[-3] < 3 and max(s[5], s[6]) <= 0.10 for s in scores)
