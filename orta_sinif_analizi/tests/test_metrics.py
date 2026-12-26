import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from analyze import classify  # noqa: E402
from metrics import share_below, summarise, theil_sen  # noqa: E402


def uniform_group() -> pd.DataFrame:
    """Geliri 0-100 arasında düzgün dağılmış nüfus: medyan 50."""
    p = np.arange(1, 101)
    mean = p - 0.5
    return pd.DataFrame({
        "percentile": p, "welfare_share": mean / mean.sum(),
        "quantile": np.where(p < 100, p, np.nan).astype(float),
    })


def test_share_below_interpolates_and_clips():
    thr = np.arange(1, 100, dtype=float)
    assert share_below(thr, 37.5) == pytest.approx(37.5)
    assert share_below(thr, 1e9) == 99
    assert share_below(thr, 0) == 1


def test_uniform_distribution():
    out = summarise(uniform_group())
    assert out.low_oecd == pytest.approx(37.5)
    assert out.mid_dar == pytest.approx(25)  # 37,5 ile 62,5 arası
    assert out.income_mid60 == pytest.approx(60)
    assert out.low_oecd + out.mid_oecd + out.high_oecd == pytest.approx(100)


def test_row_order_does_not_matter():
    g = uniform_group()
    pd.testing.assert_series_equal(summarise(g), summarise(g.sample(frac=1, random_state=0)))


def test_theil_sen_resists_outlier():
    years = np.arange(2000, 2011)
    values = 0.5 * (years - 2000.0)
    values[5] = 100
    assert theil_sen(years, values) == pytest.approx(0.5)


@pytest.mark.parametrize("trend, change, expected", [
    (-2, -3, "daraldı"), (2, 3, "genişledi"), (0.4, 5, "yatay"), (-2, 1, "belirsiz"),
])
def test_classify(trend, change, expected):
    assert classify(trend, change) == expected
