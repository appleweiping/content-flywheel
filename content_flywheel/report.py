"""Turn the log into calibration numbers, a text report and an optional chart."""

from __future__ import annotations

from pathlib import Path

from . import metrics
from .log import number


def _pairs(rows: list[dict[str, str]], metric: str) -> list[dict]:
    """Rows that have both a prediction and an actual value for `metric`, in log order."""
    out = []
    for row in rows:
        pred = number(row.get(f"pred_{metric}", ""), f"pred_{metric}")
        actual = number(row.get(f"actual_{metric}", ""), f"actual_{metric}")
        if pred is None or actual is None:
            continue
        out.append(
            {
                "post_id": row["post_id"],
                "pred": pred,
                "actual": actual,
                "low": number(row.get(f"{metric}_low", ""), f"{metric}_low"),
                "high": number(row.get(f"{metric}_high", ""), f"{metric}_high"),
                "score": number(row.get("score", ""), "score"),
                "p_hit": number(row.get("p_hit", ""), "p_hit") if metric == "views" else None,
                "error": metrics.log_error(pred, actual),
            }
        )
    return out


def analyze(rows: list[dict[str, str]], metric: str = "views", block: int | None = None) -> dict:
    pairs = _pairs(rows, metric)
    pending = sum(1 for r in rows if r.get(f"pred_{metric}") and not r.get(f"actual_{metric}"))
    result: dict = {"metric": metric, "posts": len(rows), "scored": len(pairs), "pending": pending}
    if not pairs:
        return result
    errors = [p["error"] for p in pairs]
    actual = [p["actual"] for p in pairs]
    result["spearman_prediction"] = metrics.spearman([p["pred"] for p in pairs], actual)
    with_score = [p for p in pairs if p["score"] is not None]
    result["spearman_score"] = (
        metrics.spearman([p["score"] for p in with_score], [p["actual"] for p in with_score])
        if len(with_score) >= 3
        else None
    )
    result["typical_miss"] = sum(abs(e) for e in errors) / len(errors)
    result["bias"] = sum(errors) / len(errors)
    banded = [p for p in pairs if p["low"] is not None and p["high"] is not None]
    result["band_total"] = len(banded)
    result["band_hits"] = sum(p["low"] <= p["actual"] <= p["high"] for p in banded)
    # Hit bets: did the post beat the median of everything you posted before it?
    beat = metrics.beat_running_median(actual)
    bets = [(p["p_hit"], b) for p, b in zip(pairs, beat) if p["p_hit"] is not None and b is not None]
    result["bets"] = len(bets)
    result["brier"] = metrics.brier([p for p, _ in bets], [b for _, b in bets])
    result["streak"] = metrics.streak(errors)
    size = block or max(3, min(10, -(-len(pairs) // 5)))  # about five rows
    blocks = []
    for start in range(0, len(pairs), size):
        chunk = pairs[start : start + size]
        chunk_band = [p for p in chunk if p["low"] is not None and p["high"] is not None]
        blocks.append(
            {
                "first": start + 1,
                "last": start + len(chunk),
                "typical_miss": sum(abs(p["error"]) for p in chunk) / len(chunk),
                "bias": sum(p["error"] for p in chunk) / len(chunk),
                "band_hits": sum(p["low"] <= p["actual"] <= p["high"] for p in chunk_band),
                "band_total": len(chunk_band),
            }
        )
    result["blocks"] = blocks
    result["pairs"] = pairs
    return result


def _factor(log_err: float) -> str:
    return f"x{10 ** abs(log_err):.1f}"


def _corr(value: float | None) -> str:
    return "n/a (need 3+ posts)" if value is None else f"{value:+.2f}"


def to_text(result: dict, source: str = "log", band: float = 0.8) -> str:
    m = result["metric"]
    lines = [f"{source}: {result['posts']} posts, {result['scored']} with real {m}, {result['pending']} waiting for numbers"]
    if not result["scored"]:
        lines.append("Nothing to score yet: add real numbers with `flywheel actual`.")
        return "\n".join(lines) + "\n"
    lines += [
        "",
        "Ranking (1 = perfect order, 0 = no better than random)",
        f"  {'your predicted ' + m + ' vs actual':<34} Spearman {_corr(result['spearman_prediction'])}",
        f"  {'rubric score vs actual ' + m:<34} Spearman {_corr(result['spearman_score'])}",
        "",
        f"Size of the miss (log10 of {m}; 0.30 means off by 2x)",
        f"  typical miss   {result['typical_miss']:.2f}  ({_factor(result['typical_miss'])})",
    ]
    bias = result["bias"]
    if abs(bias) < 0.05:
        lines.append(f"  bias           {bias:+.2f}  (no consistent lean)")
    else:
        lean = "under-predict" if bias > 0 else "over-predict"
        lines.append(f"  bias           {bias:+.2f}  (you {lean} by {_factor(bias)} on average)")
    if result["band_total"]:
        share = result["band_hits"] / result["band_total"]
        lines.append(
            f"  {band:.0%} band       {result['band_hits']} of {result['band_total']} posts inside ({share:.0%}; "
            f"a calibrated band holds about {band:.0%})"
        )
    if result["bets"]:
        lines.append(
            f"  hit bets       Brier {result['brier']:.3f} over {result['bets']} posts "
            "(0 is perfect, always saying 50% scores 0.250)"
        )
    lines += ["", "Over time", "  posts     typical miss   bias    in band"]
    for b in result["blocks"]:
        band_text = f"{b['band_hits']}/{b['band_total']}" if b["band_total"] else "-"
        lines.append(
            f"  {b['first']:>3}-{b['last']:<4}  {b['typical_miss']:.2f} ({_factor(b['typical_miss'])})"
            f"     {b['bias']:+.2f}   {band_text}"
        )
    way, count = result["streak"]
    lines.append("")
    if count >= 3:
        lines.append(
            f"Last {count} posts: you {way}-predicted every time. That is the signal to change the rubric; "
            "score the past posts with the new version and check it with `flywheel gate`."
        )
    elif count == 1:
        lines.append(f"The last post was {way}-predicted; not a pattern yet (3 in a row is).")
    elif count:
        lines.append(f"The last 2 posts were {way}-predicted; one more in the same direction makes a pattern.")
    else:
        lines.append("Last post was within about 12% of the prediction.")
    if result["scored"] < 10:
        lines.append(f"Only {result['scored']} posts so far: treat every number above as a rough first read.")
    return "\n".join(lines) + "\n"


def plot(result: dict, path: str | Path, title: str = "") -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pairs = result.get("pairs") or []
    if not pairs:
        raise ValueError("no posts with real numbers to plot")
    m = result["metric"]
    colours = {"under": "#2166ac", "over": "#b2182b", "on": "#4d4d4d"}
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=150)

    for p in pairs:
        c = colours[metrics.direction(p["error"])]
        if p["low"] is not None and p["high"] is not None:
            left.plot([p["actual"], p["actual"]], [p["low"], p["high"]], color=c, alpha=0.3, linewidth=2)
        left.plot(p["actual"], p["pred"], "o", color=c, markersize=4)
    lo = min(min(p["pred"], p["actual"], p["low"] or p["pred"]) for p in pairs)
    hi = max(max(p["pred"], p["actual"], p["high"] or p["pred"]) for p in pairs)
    lo, hi = max(lo * 0.7, 1), hi * 1.4
    left.plot([lo, hi], [lo, hi], color="black", linewidth=0.8)
    left.set_xscale("log")
    left.set_yscale("log")
    left.set_xlim(lo, hi)
    left.set_ylim(lo, hi)
    left.set_xlabel(f"actual {m}")
    left.set_ylabel(f"predicted {m} (bar = your band)")
    left.set_title("Predicted vs actual (on the line = right)", fontsize=9)

    x = list(range(1, len(pairs) + 1))
    errs = [p["error"] for p in pairs]
    right.axhline(0, color="black", linewidth=0.8)
    right.bar(x, errs, color=[colours[metrics.direction(e)] for e in errs], width=0.8)
    window = 5
    if len(errs) >= window:
        rolling = [sum(abs(e) for e in errs[i - window + 1 : i + 1]) / window for i in range(window - 1, len(errs))]
        right.plot(x[window - 1 :], rolling, color="#e08214", linewidth=2, label=f"typical miss, last {window} posts")
        right.legend(fontsize=8, loc="upper right")
    right.set_xlabel("post number (log order)")
    right.set_ylabel(f"log10 error (+ = did better than predicted)")
    right.set_title("Miss per post: blue under-predicted, red over-predicted", fontsize=9)
    if title:
        fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
