"""Calibration numbers for a log of predicted vs. actual post performance.

Pure Python on purpose: a creator's log has tens or hundreds of rows.
"""

from __future__ import annotations

import math
import random
from statistics import fmean, median


def ranks(values: list[float]) -> list[float]:
    """Ranks starting at 1; ties get the average of the ranks they span."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        average = (i + j) / 2 + 1
        for k in range(i, j + 1):
            result[order[k]] = average
        i = j + 1
    return result


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) != len(y) or len(x) < 3:
        return None
    mx, my = fmean(x), fmean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0 or syy == 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def spearman(x: list[float], y: list[float]) -> float | None:
    """Spearman rank correlation (Pearson on tie-averaged ranks). None below 3 points."""
    return pearson(ranks(x), ranks(y))


def log_error(predicted: float, actual: float) -> float:
    """log10(actual + 1) - log10(predicted + 1). +0.3 means the post did 2x better than you said."""
    return math.log10(actual + 1) - math.log10(predicted + 1)


def direction(error: float, tolerance: float = 0.05) -> str:
    """'under' if you under-predicted, 'over' if you over-predicted, 'on' within ~12%."""
    if error > tolerance:
        return "under"
    if error < -tolerance:
        return "over"
    return "on"


def streak(errors: list[float], tolerance: float = 0.05) -> tuple[str, int]:
    """Direction and length of the run of same-direction misses at the end of the log."""
    if not errors:
        return "on", 0
    last = direction(errors[-1], tolerance)
    if last == "on":
        return "on", 0
    count = 0
    for e in reversed(errors):
        if direction(e, tolerance) != last:
            break
        count += 1
    return last, count


def brier(probabilities: list[float], outcomes: list[int]) -> float | None:
    if not probabilities:
        return None
    return fmean((p - o) ** 2 for p, o in zip(probabilities, outcomes))


def beat_running_median(actuals: list[float]) -> list[int | None]:
    """For each post: 1 if it beat the median of all earlier posts, 0 if not, None for the first."""
    out: list[int | None] = []
    for i, value in enumerate(actuals):
        out.append(None if i == 0 else int(value > median(actuals[:i])))
    return out


def concordance(score: list[float], actual: list[float]) -> float | None:
    """Share of post pairs that the score orders the same way as the actual numbers (ties skipped)."""
    agree = total = 0
    for i in range(len(score)):
        for j in range(i + 1, len(score)):
            ds, da = score[i] - score[j], actual[i] - actual[j]
            if ds == 0 or da == 0:
                continue
            total += 1
            agree += (ds > 0) == (da > 0)
    return agree / total if total else None


def bootstrap_win_rate(
    old: list[float], new: list[float], actual: list[float], draws: int = 2000, seed: int = 0
) -> float | None:
    """Share of bootstrap resamples (of posts) in which `new` has the higher Spearman with `actual`."""
    rng = random.Random(seed)
    n = len(actual)
    wins = valid = 0
    for _ in range(draws):
        idx = [rng.randrange(n) for _ in range(n)]
        a = [actual[i] for i in idx]
        s_old = spearman([old[i] for i in idx], a)
        s_new = spearman([new[i] for i in idx], a)
        if s_old is None or s_new is None:
            continue
        valid += 1
        wins += s_new > s_old
    return wins / valid if valid else None
