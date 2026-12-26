# Orta sınıf gerçekten kayboluyor mu?

**Hangi ülkelerde, hangi tanıma göre?** Dünya Bankası'nın hane anketlerine dayanan gelir dağılımı verisiyle 77 ülke ve beş farklı tanım üzerinden bir inceleme.

**Kısa yanıt:** Çoğu ülkede hayır. OECD tanımına göre 77 ülkenin 12'sinde orta sınıf daraldı, 41'inde genişledi, 23'ünde belirgin bir değişim yok, 1'inde yön belirsiz. Daralan 12 ülkenin 9'u yüksek gelirli: ABD, Almanya, İsveç, Danimarka ve Norveç bunların arasında.

![Tanıma göre ülke sayıları](figures/1_tanima_gore.png)

## Bulgular

### 1. Daralma daha çok zengin ülkelerin hikâyesi

Yüksek gelirli 38 ülkenin 9'unda orta sınıf daraldı. Üst-orta gelirli 23 ülkenin hiçbirinde daralma yok, 20'sinde genişleme var. Latin Amerika'da genişleme yaygın, ama düşük bir düzeyden başlıyor.

![Ülke sıralaması](figures/2_ulke_siralamasi.png)

### 2. Orta sınıf daralırken genellikle hem alt hem üst grup büyüyor

ABD ve Malta'da artış daha çok üst grupta, Almanya, Norveç ve Pakistan'da alt grupta. Estonya'da ise yalnızca alt grup büyüdü.

![Alt ve üst grup](figures/3_nereye_kaydi.png)

### 3. Tanım değişince anlam da değişiyor

Mutlak tanıma (kişi başı günde 17-100 $) göre daralan ülke sayısı 18'e çıkıyor. Ancak bunların 16'sında insanlar çoğunlukla **100 $ sınırının üstüne çıktığı** için orta sınıf küçülüyor. Yalnızca Yunanistan ve Guatemala'da neden, 17 $'ın altına düşenlerin artması.

### 4. Başlangıç yılı da sonucu değiştiriyor

Birleşik Krallık 1994'ten bu yana "genişleyen" ülkeler arasında. Oysa asıl düşüş 1980'lerde yaşanmış: pay 1968'de %66 iken 1993'te %56'ya inmiş. ABD'de ise düşüş 1980'lerden beri kademeli biçimde sürüyor.

![Uzun dönem](figures/4_uzun_donem.png)

## Türkiye

![Türkiye](figures/5_turkiye.png)

- **Göreli orta sınıf yerinde saydı.** OECD tanımına göre payı 2002'de %48,8, 2019'da %47,6 (tüketim anketi). Arada %51,7'ye çıktığı 2010'dan sonra geriledi. Gelir anketinde 2017'de %48,0, 2023'te %48,2.
- **Ortadaki %60'ın pastadaki payı azaldı.** 2010'da %48,9 iken 2019'da %46,6 (tüketim); gelir anketinde 2017'de %45,2, 2023'te %44,8. Türkiye bu ölçüte göre daralan beş ülkeden biri.
- **Mutlak orta sınıf büyüdü.** Günde 17-100 $ aralığındakilerin payı 2002'de %15, 2019'da %45 (tüketim).
- **2023 rakamına dikkat.** Gelir anketinde mutlak pay bir yılda %56'dan %70'e, reel medyan gelir de yaklaşık %39 artmış görünüyor. Yüksek enflasyon döneminde bu hesap, kullanılan fiyat endeksine ve gelirin hangi aylara ait sayıldığına çok duyarlı. Bu sıçrama tek başına bir refah artışı kanıtı sayılmamalı. Göreli ölçütler fiyat endeksinden etkilenmez.

## Yöntem

| Tanım | Orta sınıf kimdir? | Dayanak |
|---|---|---|
| OECD | Geliri medyanın %75'i ile %200'ü arasında olanlar | [OECD (2019)](https://www.oecd.org/en/publications/under-pressure-the-squeezed-middle-class_689afed1-en.html) |
| Pew | Medyanın üçte ikisi ile iki katı arası | [Pew (2024)](https://www.pewresearch.org/race-and-ethnicity/2024/05/31/the-state-of-the-american-middle-class/) |
| Dar | Medyanın %75'i ile %125'i arası | Literatürdeki dar "medyan çevresi" bandı |
| Mutlak | Kişi başı günde 17-100 $ (2021 satın alma gücü) | Alt sınır: [Dünya Bankası, Latin Amerika](https://worldbank.github.io/LACST-FY27/poverty-update/en/). Üst sınır bu projenin seçimi |
| Gelir payı | Sıralamada ortadaki %60'ın toplam gelirden aldığı pay | Eşik gerektirmez |

1. Her ülke-yıl için 100 yüzdelik dilimden, belirli bir gelir sınırının altındaki nüfus hesaplanır.
2. Dünya Bankası'nın "karşılaştırılabilir" saydığı anketler tek seri kabul edilir. Yöntem değişikliklerinin üzerinden eğilim hesaplanmaz.
3. Her ülkenin en uzun serisi alınır. Koşul: en az 10 yıl, en az 4 anket, son anket 2018 veya sonrası.
4. Eğilim Theil-Sen yöntemiyle (bütün yıl çiftlerinin medyan eğimi) hesaplanır. On yılda 1 puandan küçük değişim "yatay" sayılır. Eğim ile serinin iki ucu farklı yön gösteriyorsa sonuç "belirsiz"dir.

### Sonuç ne kadar sağlam?

- **Doğrulama:** 10 ülke-yılda hesaplanan paylar Dünya Bankası API'sinin mikroveriden verdiği sonuçla karşılaştırıldı. En büyük fark 0,12 puan (`src/validate.py`).
- **Ortak dönem:** Yalnızca 2005 sonrası alındığında 72 ülkenin 11'i daralıyor, 39'u genişliyor. Tablo aynı kalıyor.
- **"Yatay" eşiği:** Eşik 0,5 puan olursa 14 daralan ve 48 genişleyen, 2 puan olursa 4 daralan ve 26 genişleyen ülke var. Yön korunuyor, ama değişimlerin çoğu küçük.
- **Mutlak üst sınır:** 100 $ yerine 130 $ alınırsa daralan ülke sayısı 18'den 12'ye iniyor.

## Sınırlar

- Veri **kişi başı** gelirdir. OECD ve Pew hane büyüklüğüne göre düzeltilmiş gelir kullanır; bu yüzden buradaki düzeyler onların yayımladığı rakamlarla birebir aynı olmaz.
- Bazı ülkelerde gelir, bazılarında tüketim ölçülür. Tüketim daha eşit dağılır, bu yüzden ülkelerin **düzeyleri değil, yönleri** karşılaştırılmalı.
- Ülkelerin dönemleri farklıdır ve anketlerin örnekleme hatası hesaba katılmamıştır. 1 puana yakın değişimler kesin sayılmamalı.
- Hane anketleri en zenginleri eksik yakalar.
- **Çin ve Hindistan 77 ülke arasında yok.** Çin'in son karşılaştırılabilir serisi 9 yıllık (2013-2022; orta sınıf payı %48,7'den %54,0'a çıkmış). Hindistan'ın son iki anketi önceki yıllarla karşılaştırılabilir değil.
- Gelir, orta sınıfın yalnızca bir boyutudur. Servet, konut maliyeti, iş güvencesi ve eğitim bu analizin dışında.
- Paylar farklı yılların kesitleridir, aynı kişiler izlenmez.

## Çalıştırma

```bash
pip install -r requirements.txt
python src/download.py   # ham veri, yaklaşık 27 MB
python src/analyze.py    # data/processed/
python src/plots.py      # figures/
python src/validate.py   # Dünya Bankası API'siyle karşılaştırma
pytest tests
```

Adım adım anlatım ve ülke karşılaştırma aracı: [`notebooks/orta_sinif.ipynb`](notebooks/orta_sinif.ipynb)

## Veri kaynağı

Dünya Bankası, [Poverty and Inequality Platform](https://pip.worldbank.org), 22 Eylül 2026 sürümü, 2021 SAGP. [Yüzdelik dilim dosyası](https://datacatalog.worldbank.org/search/dataset/0063646) CC BY 4.0 lisanslıdır.
