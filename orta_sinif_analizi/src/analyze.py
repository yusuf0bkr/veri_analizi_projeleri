"""Ham veriden ülke-yıl ölçütlerini ve ülke eğilimlerini üretir."""
from pathlib import Path

import pandas as pd

from metrics import KEYS, summarise, theil_sen

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"

DEFINITIONS = {
    "mid_oecd": "OECD: medyanın %75-200'ü",
    "mid_pew": "Pew: medyanın %67-200'ü",
    "mid_dar": "Dar: medyanın %75-125'i",
    "mid_abs": "Mutlak: günde 17-100 $",
    "income_mid60": "Ortadaki %60'ın gelir payı",
}
# Eğilim hesaplanacak seri için alt sınırlar
MIN_SPAN, MIN_END, MIN_SURVEYS = 10, 2018, 4
# On yılda bu kadar puandan küçük değişim "yatay" sayılır
FLAT = 1.0
INCOME_GROUPS = {
    "High income": "Yüksek",
    "Upper middle income": "Üst-orta",
    "Lower middle income": "Alt-orta",
    "Low income": "Düşük",
}


def build_country_years() -> pd.DataFrame:
    bins = pd.read_csv(RAW / "world_100bin.csv")
    survey = pd.read_csv(RAW / "pip_survey.csv").rename(columns={"reporting_year": "year"})
    countries = pd.read_csv(RAW / "countries.csv")
    rows = [dict(zip(KEYS, key)) | summarise(g).to_dict() for key, g in bins.groupby(KEYS)]
    cols = KEYS + ["country_name", "region_name", "survey_comparability", "gini", "reporting_pop"]
    df = pd.DataFrame(rows).merge(survey[cols], on=KEYS, how="left", validate="1:1")
    df = df.merge(countries[["country_code", "incgroup"]], on="country_code", how="left")
    df["incgroup"] = df["incgroup"].map(INCOME_GROUPS)
    # Ulusal seriler; Arjantin'in anketi yalnızca kentleri kapsadığı için istisna
    return df[(df.reporting_level == "national") | (df.country_code == "ARG")].reset_index(drop=True)


def endpoint_change(values: pd.Series) -> float:
    """Son ve ilk gözlemlerin farkı; en az 6 anket varsa üçer anketin ortalaması."""
    k = 3 if len(values) >= 6 else 1
    return values.iloc[-k:].mean() - values.iloc[:k].mean()


def classify(trend: float, change: float) -> str:
    if abs(trend) < FLAT:
        return "yatay"
    if trend * change <= 0:  # eğim ile uçlar farklı yön gösteriyor
        return "belirsiz"
    return "genişledi" if trend > 0 else "daraldı"


def country_trends(df: pd.DataFrame, since: int = 0) -> pd.DataFrame:
    """Her ülkenin en uzun karşılaştırılabilir serisindeki eğilim (puan / 10 yıl)."""
    rows = []
    groups = ["country_code", "welfare_type", "survey_comparability"]
    for (code, welfare, _), g in df[df.year >= since].groupby(groups):
        g = g.sort_values("year")
        first, last = g.year.iloc[0], g.year.iloc[-1]
        if last - first < MIN_SPAN or last < MIN_END or len(g) < MIN_SURVEYS:
            continue
        row = {
            "country_code": code, "country_name": g.country_name.iloc[0],
            "region_name": g.region_name.iloc[0], "incgroup": g.incgroup.iloc[0],
            "welfare_type": welfare, "first_year": first, "last_year": last,
            "n_surveys": len(g), "pop": g.reporting_pop.iloc[-1],
            "first_mid_oecd": g.mid_oecd.iloc[0], "last_mid_oecd": g.mid_oecd.iloc[-1],
        }
        for col in DEFINITIONS:
            row[f"{col}_trend"] = theil_sen(g.year, g[col]) * 10
            row[f"{col}_class"] = classify(row[f"{col}_trend"], endpoint_change(g[col]))
        for col in ["low_oecd", "high_oecd", "mid_oecd"]:
            row[f"{col}_change"] = endpoint_change(g[col])
        rows.append(row)
    out = pd.DataFrame(rows)
    out["span"] = out.last_year - out.first_year
    out = out.sort_values(["span", "last_year"]).drop_duplicates("country_code", keep="last")
    return out.sort_values("mid_oecd_trend").reset_index(drop=True)


def class_counts(trends: pd.DataFrame) -> pd.DataFrame:
    order = ["daraldı", "belirsiz", "yatay", "genişledi"]
    return pd.DataFrame(
        {label: trends[f"{col}_class"].value_counts() for col, label in DEFINITIONS.items()}
    ).T.reindex(columns=order).fillna(0).astype(int)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = build_country_years()
    trends = country_trends(df)
    df.round(4).to_csv(OUT / "ulke_yil.csv", index=False)
    trends.round(4).to_csv(OUT / "ulke_egilim.csv", index=False)
    print(f"{len(df)} ülke-yıl, {trends.shape[0]} ülkede eğilim hesaplandı\n")
    print(class_counts(trends).to_string())


if __name__ == "__main__":
    main()
