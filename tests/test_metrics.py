import pytest

from content_flywheel import metrics


def test_ranks_average_ties():
    assert metrics.ranks([10, 20, 20, 5]) == [2.0, 3.5, 3.5, 1.0]


def test_spearman_matches_scipy_value_with_ties():
    # scipy.stats.spearmanr([3,1,4,1,5,9,2,6], [2,7,1,8,2,8,1,8]) = 0.19885368120992467
    x = [3, 1, 4, 1, 5, 9, 2, 6]
    y = [2, 7, 1, 8, 2, 8, 1, 8]
    assert metrics.spearman(x, y) == pytest.approx(0.19885368120992467, rel=1e-12)


def test_spearman_edge_cases():
    assert metrics.spearman([1, 2, 3, 4], [10, 20, 30, 1000]) == pytest.approx(1.0)
    assert metrics.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert metrics.spearman([1, 1, 1], [1, 2, 3]) is None
    assert metrics.spearman([1, 2], [1, 2]) is None


def test_log_error_and_direction():
    assert metrics.log_error(999, 9999) == pytest.approx(1.0)
    assert metrics.direction(0.3) == "under"
    assert metrics.direction(-0.3) == "over"
    assert metrics.direction(0.01) == "on"


def test_streak_counts_same_direction_misses_at_the_end():
    assert metrics.streak([0.2, -0.3, -0.2, -0.4]) == ("over", 3)
    assert metrics.streak([-0.3, 0.2]) == ("under", 1)
    assert metrics.streak([-0.3, 0.0]) == ("on", 0)
    assert metrics.streak([]) == ("on", 0)


def test_brier():
    assert metrics.brier([1.0, 0.0], [1, 0]) == 0.0
    assert metrics.brier([0.5, 0.5], [1, 0]) == 0.25
    assert metrics.brier([], []) is None


def test_beat_running_median():
    assert metrics.beat_running_median([100, 200, 50, 300]) == [None, 1, 0, 1]


def test_concordance():
    assert metrics.concordance([1, 2, 3], [10, 20, 30]) == 1.0
    assert metrics.concordance([1, 2, 3], [30, 20, 10]) == 0.0
    assert metrics.concordance([1, 1], [1, 2]) is None


def test_bootstrap_prefers_the_better_score():
    actual = list(range(20))
    good = [a + (i % 3) for i, a in enumerate(actual)]
    noisy = [a * ((-1) ** i) for i, a in enumerate(actual)]
    assert metrics.bootstrap_win_rate(noisy, good, actual, draws=300) > 0.95
    assert metrics.bootstrap_win_rate(good, noisy, actual, draws=300) < 0.05
