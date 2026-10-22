import csv
from pathlib import Path

import pytest

from content_flywheel import log
from content_flywheel.cli import main
from content_flywheel.report import analyze, to_text

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "synthetic_posts.csv"


def test_predict_then_actual(tmp_path):
    path = tmp_path / "posts.csv"
    log.init(path)
    log.add_prediction(path, "ep1", pred_views="12000", views_low="6000", views_high="30000", p_hit="0.6")
    row = log.add_actual(path, "ep1", actual_views="20000")
    assert row["pred_views"] == "12000"
    assert row["actual_views"] == "20000"
    assert row["predicted_at"] and row["actual_at"]


def test_predictions_cannot_be_rewritten(tmp_path):
    path = tmp_path / "posts.csv"
    log.init(path)
    log.add_prediction(path, "ep1", pred_views="1000")
    with pytest.raises(log.LogError, match="already in the log"):
        log.add_prediction(path, "ep1", pred_views="5000")
    with pytest.raises(log.LogError, match="cannot be changed"):
        log.add_actual(path, "ep1", actual_views="900", pred_views="900")


def test_actuals_need_a_prediction_and_replace_flag(tmp_path):
    path = tmp_path / "posts.csv"
    log.init(path)
    with pytest.raises(log.LogError, match="no prediction"):
        log.add_actual(path, "ghost", actual_views="10")
    log.add_prediction(path, "ep1", pred_views="1000")
    log.add_actual(path, "ep1", actual_views="900")
    with pytest.raises(log.LogError, match="--replace"):
        log.add_actual(path, "ep1", actual_views="950")
    assert log.add_actual(path, "ep1", replace=True, actual_views="950")["actual_views"] == "950"


def test_bad_input_is_rejected(tmp_path):
    path = tmp_path / "posts.csv"
    log.init(path)
    with pytest.raises(log.LogError, match="probability"):
        log.add_prediction(path, "ep1", pred_views="1000", p_hit="60")
    with pytest.raises(log.LogError, match="must be a number"):
        log.add_prediction(path, "ep2", pred_views="lots")
    with pytest.raises(log.LogError, match="already exists"):
        log.init(path)


def test_extra_columns_survive_a_rewrite(tmp_path):
    path = tmp_path / "posts.csv"
    path.write_text("post_id,pred_views,actual_views,my_tag\nold,100,120,keep-me\n", encoding="utf-8")
    log.add_prediction(path, "new", pred_views="200")
    with open(path, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows[0]["my_tag"] == "keep-me"
    assert rows[1]["post_id"] == "new"


def test_report_on_the_synthetic_example():
    _, rows = log.read(EXAMPLE)
    result = analyze(rows)
    assert result["scored"] == 30
    assert result["band_total"] == 30
    assert result["bets"] == 29
    assert result["bias"] < 0  # the simulated creator is over-optimistic
    assert 0 < result["spearman_prediction"] < 1
    text = to_text(result, "synthetic_posts.csv")
    assert "Spearman" in text and "typical miss" in text and "Over time" in text


def test_report_with_nothing_scored_yet(tmp_path):
    path = tmp_path / "posts.csv"
    log.init(path)
    log.add_prediction(path, "ep1", pred_views="1000")
    _, rows = log.read(path)
    text = to_text(analyze(rows))
    assert "1 waiting for numbers" in text
    assert "Nothing to score yet" in text


def test_cli_end_to_end(tmp_path, capsys):
    path = str(tmp_path / "posts.csv")
    assert main(["init", path]) == 0
    for i, (pred, actual) in enumerate([(1000, 800), (5000, 2000), (2000, 2500), (800, 700), (3000, 1000)]):
        assert main(["predict", path, f"ep{i}", "--views", str(pred), "--low", str(pred // 2),
                     "--high", str(pred * 2), "--score", str(5 + i)]) == 0
        assert main(["actual", path, f"ep{i}", "--views", str(actual)]) == 0
    capsys.readouterr()
    assert main(["report", path]) == 0
    out = capsys.readouterr().out
    assert "5 with real views" in out
    assert "Only 5 posts so far" in out
    assert main(["actual", path, "ep0", "--views", "1"]) == 2
    assert "--replace" in capsys.readouterr().err


def test_gate_on_the_synthetic_example(capsys):
    assert main(["gate", str(EXAMPLE), "--new", "score_v2"]) == 0
    out = capsys.readouterr().out
    assert "30 posts" in out
    assert "bootstrap" in out


def test_report_png(tmp_path):
    pytest.importorskip("matplotlib")
    png = tmp_path / "chart.png"
    assert main(["report", str(EXAMPLE), "--png", str(png)]) == 0
    assert png.stat().st_size > 20_000
