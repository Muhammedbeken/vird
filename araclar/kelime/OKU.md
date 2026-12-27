# Büyük yazı verisi (www/data/kelime.json)
Diyanet mushaf sayfalarındaki satırların kelime sınırlarını çıkarır; yazıya dokunmaz. Uygulamada kullanılmaz, yalnızca veriyi yeniden üretmek içindir.
Sıra: hizala → dp → guven → satir → ara → durak → durak2 → uret → yaz → son (denetim). Bağımsız denetim: `CIK=denet.pkl python3 uret.py`, sonra denet4, denet5, denet6, kirm. Karşılaştırma metni: npm `quran-json` 3.1.2, yalnızca kelime sayımı için.
`kirmizi.pkl` ve `durak_kelime.pkl` gözle denetlenmiş işaret kararlarını tutar.
