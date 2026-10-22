"""The prediction log: a plain CSV, one row per post, appended to over time."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

COLUMNS = [
    "post_id",
    "platform",
    "title",
    "predicted_at",
    "score",
    "pred_views",
    "views_low",
    "views_high",
    "p_hit",
    "pred_likes",
    "actual_at",
    "actual_views",
    "actual_likes",
    "notes",
]
PREDICTION_FIELDS = {"score", "pred_views", "views_low", "views_high", "p_hit", "pred_likes"}


class LogError(ValueError):
    pass


def now() -> str:
    return datetime.now().isoformat(timespec="minutes")


def read(path: str | Path) -> tuple[list[str], list[dict[str, str]]]:
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "post_id" not in reader.fieldnames:
            raise LogError(f"{path} has no post_id column; create a log with `flywheel init`")
        rows = [{k: (v or "").strip() for k, v in row.items() if k is not None} for row in reader]
    return list(reader.fieldnames), rows


def write(path: str | Path, header: list[str], rows: list[dict[str, str]]) -> None:
    tmp = Path(path).with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=header, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def init(path: str | Path) -> None:
    if Path(path).exists():
        raise LogError(f"{path} already exists")
    write(path, COLUMNS, [])


def number(text: str, name: str) -> float | None:
    if text == "":
        return None
    try:
        return float(text.replace(",", "").replace("_", ""))
    except ValueError:
        raise LogError(f"{name} must be a number, got {text!r}") from None


def add_prediction(path: str | Path, post_id: str, **fields: str) -> dict[str, str]:
    """Append a prediction. Refuses to touch a post that is already in the log."""
    header, rows = read(path)
    if any(r["post_id"] == post_id for r in rows):
        raise LogError(
            f"{post_id} is already in the log. Predictions are not edited after the fact; "
            "add a new row (e.g. with a -redo suffix) if you really made a second prediction."
        )
    for name in ("pred_views", "views_low", "views_high", "p_hit", "score", "pred_likes"):
        if fields.get(name) not in (None, ""):
            number(str(fields[name]), name)
    p_hit = fields.get("p_hit")
    if p_hit not in (None, "") and not 0 <= float(p_hit) <= 1:
        raise LogError("p_hit is a probability between 0 and 1")
    row = {c: "" for c in header}
    row.update({k: str(v) for k, v in fields.items() if v is not None})
    row["post_id"] = post_id
    row["predicted_at"] = now()
    for key in row:
        if key not in header:
            header.append(key)
    rows.append(row)
    write(path, header, rows)
    return row


def add_actual(path: str | Path, post_id: str, replace: bool = False, **fields: str) -> dict[str, str]:
    """Fill in the real numbers for a post. Never changes the prediction columns."""
    header, rows = read(path)
    matches = [r for r in rows if r["post_id"] == post_id]
    if not matches:
        raise LogError(f"{post_id} has no prediction in the log; predict before you publish")
    row = matches[0]
    if row.get("actual_views") and not replace:
        raise LogError(f"{post_id} already has actual numbers; pass --replace to overwrite them")
    for key, value in fields.items():
        if value is None:
            continue
        if key in PREDICTION_FIELDS:
            raise LogError(f"{key} is part of the prediction and cannot be changed")
        number(str(value), key)
        row[key] = str(value)
        if key not in header:
            header.append(key)
    row["actual_at"] = now()
    write(path, header, rows)
    return row
