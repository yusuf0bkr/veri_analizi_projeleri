"""Ham veriyi Dünya Bankası'ndan indirir (yaklaşık 27 MB). Var olan dosyayı atlar."""
from pathlib import Path
from urllib.request import urlopen

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
PIP_VERSION = "20260922_2021_01_02_PROD"
API = "https://api.worldbank.org/pip/v1"

SOURCES = {
    # Her ülke-yıl anketi için 100 yüzdelik dilim (2021 SAGP)
    "world_100bin.csv": "https://datacatalogfiles.worldbank.org/ddh-published/0063646/DR0090357/world_100bin.csv",
    # Anket bilgileri: karşılaştırılabilirlik dönemi, Gini, nüfus
    "pip_survey.csv": f"{API}/pip?country=all&year=all&povline=3&fill_gaps=false&version={PIP_VERSION}&format=csv",
    # Bölge ve gelir grubu
    "countries.csv": f"{API}/aux?table=countries&version={PIP_VERSION}&format=csv",
}


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        path = RAW / name
        if path.exists():
            print(f"atlandı   {name}")
            continue
        with urlopen(url, timeout=300) as response:
            path.write_bytes(response.read())
        print(f"indirildi {name} ({path.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
