"""flywheel: log blind predictions for your posts and see how calibrated you are."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__, log, metrics
from .report import analyze, plot, to_text


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="flywheel", description=__doc__)
    p.add_argument("--version", action="version", version=f"flywheel {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("init", help="create an empty prediction log")
    s.add_argument("log", help="path of the CSV to create")

    s = sub.add_parser("predict", help="record a prediction before you publish")
    s.add_argument("log")
    s.add_argument("post_id", help="any short unique name, e.g. 2026-10-22-ep12")
    s.add_argument("--views", required=True, help="your best guess for views at T+3")
    s.add_argument("--low", help="low end of the range you are 80%% sure about")
    s.add_argument("--high", help="high end of that range")
    s.add_argument("--likes", help="your guess for likes")
    s.add_argument("--score", help="rubric total for this post")
    s.add_argument("--p-hit", help="probability (0-1) that it beats the median of your earlier posts")
    s.add_argument("--platform", default="")
    s.add_argument("--title", default="")
    s.add_argument("--notes", default="")

    s = sub.add_parser("actual", help="record the real numbers (e.g. three days after publishing)")
    s.add_argument("log")
    s.add_argument("post_id")
    s.add_argument("--views", required=True)
    s.add_argument("--likes")
    s.add_argument("--replace", action="store_true", help="overwrite numbers entered earlier")

    s = sub.add_parser("report", help="print calibration numbers, optionally save a chart")
    s.add_argument("log")
    s.add_argument("--metric", default="views", help="views (default) or likes")
    s.add_argument("--block", type=int, help="posts per row in the 'over time' table")
    s.add_argument("--png", help="save a calibration chart here (needs matplotlib)")

    s = sub.add_parser("gate", help="does a new rubric rank your past posts better than the old one?")
    s.add_argument("log")
    s.add_argument("--old", default="score", help="column with the current rubric total (default: score)")
    s.add_argument("--new", required=True, help="column with the past posts re-scored by the new rubric")
    s.add_argument("--metric", default="views")
    return p


def gate(path: str, old: str, new: str, metric: str) -> str:
    _, rows = log.read(path)
    usable = []
    for r in rows:
        values = [log.number(r.get(c, ""), c) for c in (old, new, f"actual_{metric}")]
        if None not in values:
            usable.append(values)
    if len(usable) < 5:
        raise log.LogError(f"need at least 5 posts scored by both rubrics with real {metric}, found {len(usable)}")
    s_old = metrics.spearman([u[0] for u in usable], [u[2] for u in usable])
    s_new = metrics.spearman([u[1] for u in usable], [u[2] for u in usable])
    c_old = metrics.concordance([u[0] for u in usable], [u[2] for u in usable])
    c_new = metrics.concordance([u[1] for u in usable], [u[2] for u in usable])
    win = metrics.bootstrap_win_rate([u[0] for u in usable], [u[1] for u in usable], [u[2] for u in usable])

    def fmt(x):
        return "n/a" if x is None else f"{x:+.2f}"

    lines = [
        f"{len(usable)} posts with both scores and real {metric}",
        f"  {old:<12} Spearman {fmt(s_old)}   pairs in the right order {c_old or 0:.0%}",
        f"  {new:<12} Spearman {fmt(s_new)}   pairs in the right order {c_new or 0:.0%}",
        f"  {new} ranks better in {win or 0:.0%} of 2000 bootstrap resamples of these posts",
    ]
    if win is not None and win >= 0.8:
        lines.append(f"Adopt {new}: it orders your past posts better, and not just by luck of a few posts.")
    elif s_new is not None and s_old is not None and s_new > s_old:
        lines.append(f"Keep {old} for now: {new} looks better but the edge could be noise. Re-check after more posts.")
    else:
        lines.append(f"Keep {old}: {new} does not order your past posts better.")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "init":
            log.init(args.log)
            print(f"Created {args.log}. Next: flywheel predict {args.log} <post-id> --views N --low N --high N")
        elif args.command == "predict":
            log.add_prediction(
                args.log,
                args.post_id,
                pred_views=args.views,
                views_low=args.low,
                views_high=args.high,
                pred_likes=args.likes,
                score=args.score,
                p_hit=args.p_hit,
                platform=args.platform,
                title=args.title,
                notes=args.notes,
            )
            print(f"Logged prediction for {args.post_id}. Add the real numbers later with `flywheel actual`.")
        elif args.command == "actual":
            row = log.add_actual(
                args.log, args.post_id, replace=args.replace, actual_views=args.views, actual_likes=args.likes
            )
            err = metrics.log_error(float(row["pred_views"]), float(row["actual_views"]))
            print(f"{args.post_id}: predicted {row['pred_views']}, got {row['actual_views']} views "
                  f"({metrics.direction(err)}-predicted, log10 error {err:+.2f})")
        elif args.command == "report":
            _, rows = log.read(args.log)
            result = analyze(rows, args.metric, args.block)
            print(to_text(result, Path(args.log).name), end="")
            if args.png:
                plot(result, args.png, Path(args.log).name)
                print(f"Chart saved to {args.png}")
        elif args.command == "gate":
            print(gate(args.log, args.old, args.new, args.metric), end="")
    except (log.LogError, OSError, ValueError) as error:
        print(f"flywheel: error: {error}", file=sys.stderr)
        return 2
    except ImportError:
        print("flywheel: error: --png needs matplotlib (pip install matplotlib)", file=sys.stderr)
        return 2
    return 0
