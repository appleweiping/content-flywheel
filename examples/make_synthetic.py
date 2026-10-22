"""Generate examples/synthetic_posts.csv: a made-up creator, not real channel data.

The simulated creator posts weekly for 30 weeks. Early on they are over-optimistic
(predictions about 2x too high) and their 80% bands are too narrow; both improve
over time, which is what the report is supposed to show. `score` is the rubric
total at prediction time; `score_v2` is the same posts re-scored with a slightly
better rubric, for trying `flywheel gate`.

    python examples/make_synthetic.py
"""

import csv
import math
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from content_flywheel.log import COLUMNS  # noqa: E402

N_POSTS = 30


def main() -> None:
    rng = random.Random(2026)
    start = datetime(2026, 4, 6, 18, 0)
    rows = []
    actual_logs = []
    for i in range(N_POSTS):
        progress = i / (N_POSTS - 1)
        quality = rng.gauss(0, 1)
        log_actual = 3.9 + 0.35 * quality + rng.gauss(0, 0.15)
        actual = round(10**log_actual)

        perceived = quality + rng.gauss(0, 0.9)  # the creator's read of the post
        optimism = 0.35 * (1 - progress) + 0.03  # log10: x2.2 at the start, ~x1.1 at the end
        log_pred = 3.9 + 0.3 * perceived + optimism
        pred = round(10**log_pred, -2)
        half_width = 0.12 + 0.18 * progress  # bands start too narrow
        low, high = round(pred / 10**half_width, -2), round(pred * 10**half_width, -2)

        if actual_logs:
            running_median = sorted(actual_logs)[len(actual_logs) // 2]
            p_hit = 1 / (1 + math.exp(-2.5 * (log_pred - optimism - math.log10(running_median))))
            p_hit = round(min(max(p_hit, 0.05), 0.95), 2)
        else:
            p_hit = ""
        actual_logs.append(actual)

        score = round(min(max(5.5 + 1.1 * (quality + rng.gauss(0, 1.0)), 0), 10), 1)
        score_v2 = round(min(max(5.5 + 1.1 * (quality + rng.gauss(0, 0.55)), 0), 10), 1)
        when = start + timedelta(weeks=i)
        rows.append(
            {
                "post_id": f"demo-{i + 1:02d}",
                "platform": "video",
                "title": f"Synthetic post {i + 1}",
                "predicted_at": when.isoformat(timespec="minutes"),
                "score": score,
                "pred_views": int(pred),
                "views_low": int(low),
                "views_high": int(high),
                "p_hit": p_hit,
                "pred_likes": int(round(pred * 0.045, -1)),
                "actual_at": (when + timedelta(days=3)).isoformat(timespec="minutes"),
                "actual_views": actual,
                "actual_likes": int(round(actual * 0.045 * math.exp(rng.gauss(0, 0.25)))),
                "notes": "synthetic",
                "score_v2": score_v2,
            }
        )
    out = Path(__file__).with_name("synthetic_posts.csv")
    with open(out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS + ["score_v2"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic posts to {out}")


if __name__ == "__main__":
    main()
