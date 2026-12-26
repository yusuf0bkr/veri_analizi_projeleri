"""Yüzdeliklerden hesaplanan payları Dünya Bankası'nın API'siyle karşılaştırır.

API, verilen bir gelir sınırının altındaki nüfusu mikroveriden hesaplar. Aynı
sınırları (medyanın %75'i ve %200'ü) API'ye sorup farkı ölçeriz.
"""
import io
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen

import pandas as pd

from analyze import OUT
from download import API, PIP_VERSION

SAMPLE = [("TUR", 2019, "consumption"), ("TUR", 2023, "income"), ("USA", 2002, "income"),
          ("USA", 2024, "income"), ("SWE", 2023, "income"), ("DEU", 1991, "income"),
          ("DEU", 2022, "income"), ("BOL", 2024, "income"), ("IDN", 2025, "consumption"),
          ("PAK", 2024, "consumption")]


def headcount(code: str, year: int, welfare: str, line: float) -> float:
    url = (f"{API}/pip?country={code}&year={year}&povline={line:.3f}&welfare_type={welfare}"
           f"&reporting_level=national&version={PIP_VERSION}&format=csv")
    with urlopen(url, timeout=60) as response:
        return pd.read_csv(io.BytesIO(response.read())).headcount.iloc[0] * 100


def check(case: tuple) -> dict:
    code, year, welfare = case
    df = pd.read_csv(OUT / "ulke_yil.csv")
    row = df[(df.country_code == code) & (df.year == year) & (df.welfare_type == welfare)].iloc[0]
    api = headcount(*case, 2 * row["median"]) - headcount(*case, 0.75 * row["median"])
    return {"ülke": code, "yıl": year, "bu proje": round(row.mid_oecd, 2), "API": round(api, 2),
            "fark": round(row.mid_oecd - api, 2)}


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        result = pd.DataFrame(pool.map(check, SAMPLE))
    print(result.to_string(index=False))
    worst = result["fark"].abs().max()
    print(f"\nEn büyük fark: {worst} puan")
    assert worst < 0.5, "Yüzdelik yaklaşımı API'den beklenenden fazla sapıyor"
