"""Yüzdelik dilim verisinden orta sınıf ölçütlerini hesaplayan saf fonksiyonlar."""
from __future__ import annotations

import numpy as np
import pandas as pd

KEYS = ["country_code", "year", "reporting_level", "welfare_type"]

# Göreli tanımlar: medyan gelirin katı olarak (alt, üst) sınır
RELATIVE_DEFS = {
    "oecd": (0.75, 2.00),  # OECD (2019)
    "pew": (2 / 3, 2.00),  # Pew Research Center
    "dar": (0.75, 1.25),  # Thurow'un dar "medyan çevresi" tanımı
}
# Mutlak tanım: kişi başı günlük dolar, 2021 SAGP (Dünya Bankası, Latin Amerika)
ABSOLUTE_DEF = (17.0, 100.0)


def share_below(thresholds: np.ndarray, z: float) -> float:
    """Geliri z'nin altında kalan nüfusun yüzdesi.

    `thresholds`: 1.-99. yüzdeliklerin üst gelir sınırları (artan sırada).
    Yüzdelikler arasında doğrusal enterpolasyon yapılır. En alt ve en üst
    %1'lik dilimin içi gözlenmediği için sonuç [1, 99] aralığına kırpılır.
    """
    return float(np.interp(z, thresholds, np.arange(1, len(thresholds) + 1)))


def summarise(group: pd.DataFrame) -> pd.Series:
    """Tek bir ülke-yıl dağılımı (100 satır) için bütün ölçütler."""
    group = group.sort_values("percentile")
    thr = group["quantile"].to_numpy()[:99]
    share = group["welfare_share"].to_numpy()
    share = share / share.sum() * 100
    median = thr[49]

    out = {"median": median}
    for name, (lo, hi) in RELATIVE_DEFS.items():
        out[f"mid_{name}"] = share_below(thr, hi * median) - share_below(thr, lo * median)
    out["low_oecd"] = share_below(thr, 0.75 * median)
    out["high_oecd"] = 100 - share_below(thr, 2.0 * median)
    out["mid_abs"] = share_below(thr, ABSOLUTE_DEF[1]) - share_below(thr, ABSOLUTE_DEF[0])
    out["high_abs"] = 100 - share_below(thr, ABSOLUTE_DEF[1])
    # Eşik gerektirmeyen ölçüt: ortadaki %60'ın toplam gelirden aldığı pay
    out["income_mid60"] = share[20:80].sum()
    out["income_top20"] = share[80:].sum()
    out["income_top10"] = share[90:].sum()
    return pd.Series(out)


def theil_sen(years, values) -> float:
    """Yıl başına medyan eğim; tek tek aykırı yıllara dayanıklıdır."""
    x, y = np.asarray(years, float), np.asarray(values, float)
    i, j = np.triu_indices(len(x), k=1)
    keep = x[i] != x[j]
    return float(np.median((y[j] - y[i])[keep] / (x[j] - x[i])[keep]))
