# Planlayıcı

Telefonda, tablette ve bilgisayarda açılan, internetsiz çalışan planlayıcı uygulaması.
Yazdıkların yalnızca kendi cihazında saklanır: hesap yok, sunucu yok, takip yok.

**Adres:** https://merttaluc.github.io/planlayici/

| Günlük sayfa | Aylık takvim |
|---|---|
| ![](gorseller/uygulama-gun.png) | ![](gorseller/uygulama-ay.png) |

## Kurmak
Adresi bir kez açman yeterli, sonra internetsiz de çalışır.

- **Bilgisayar (Chrome / Edge):** adres çubuğunun sağındaki *yükle* simgesi › **Yükle**.
  Masaüstünde ve başlat menüsünde ayrı bir program olarak açılır.
- **iPhone / iPad (Safari):** Paylaş › **Ana Ekrana Ekle**
- **Android (Chrome):** menü (⋮) › **Uygulamayı yükle**

Yazılar cihazlar arasında kendiliğinden eşitlenmez. Ayarlar › **Yedeği indir** ile alıp
diğer cihazda **Yedeği yükle** ile taşıyabilirsin. Telefon değiştirmeden ya da tarayıcı
verisini silmeden önce yedek al.

## İçinde neler var?
- **Ana sayfa:** bugünün öncelikleri, 12 ayın aylık / haftalık / alışkanlık / bütçe düğmeleri, yaklaşan özel günler
- **Kenar sekmeleri:** sağda aylar; solda Bugün, Yıl, Hedefler, Alışkanlık, Ruh hali, Finans, Sağlık, Listeler, Notlar, Ayarlar
  (telefonda üstte ve altta kayan şeritler)
- **Gün:** öncelikler, ruh hali, su takibi, uyku, şükran, 06:00–23:00 saat planı, yapılacaklar, notlar
- **Hafta:** 7 gün (yazdığın not aylık takvimde de görünür), haftanın odağı, öncelikler, alışkanlık işaretleme
- **Ay:** takvimde notlar, resmi tatiller, ruh hali ve yapılacak sayısı; önemliler, hedefler, yapılacaklar
- **Alışkanlık:** 10 alışkanlık × ayın günleri, otomatik sayım, ruh hali satırı
- **Yıllık ruh hali:** günlük sayfada seçtiğin ruh hali yıl tablosunu kendiliğinden boyar
- **Bütçe:** gelir, gider, birikim; toplamlar ve kategori dağılımı kendiliğinden hesaplanır; yıllık özet
- **Sağlık:** bilgiler, randevular, ilaçlar, kilo grafiği, egzersiz
- **Listeler:** film, dizi, kitap, podcast (yıldızlı puan), gezilecek yerler, alışveriş, istek, ödev/sınav, borç
- **Notlar**, **yıllık hedefler**, **vizyon ve kendime mektup**, **özel günler**
- **Ayarlar:** 8 renk, yıl seçimi, yedek indir / yükle, PDF sürümleri

Dini bayram tarihleri (2026–2028) takvim tahminidir.

## Dosyalar
- `index.html`, `stil.css`, `uygulama.js`: uygulama (bütün ekranlar `uygulama.js` içinde)
- `sw.js`: internetsiz önbellek. Dosyalar değişince içindeki `CACHE` sürüm adını artır
- `manifest.webmanifest`, `ikon-*.png`: ana ekran simgesi ve uygulama bilgisi
- `fontlar/`: Poppins yazı tipi (SIL Open Font License, `fontlar/OFL.txt`)

Bilgisayarda denemek için:

    python3 -m http.server 8000
    # tarayıcıda: http://localhost:8000/

---

# 2027 PDF Planlayıcı (GoodNotes / Notability için)

Kalemle yazmayı sevenler için tablette yatay açılan, bağlantılı (tıklanabilir) PDF.
Türkçe, 515 sayfa, 8 renk. `pdf/` klasöründen bir renk seç ve GoodNotes, Notability,
Noteshelf, Samsung Notes, Xodo, Flexcil ya da PDF Expert ile aç.
GoodNotes'ta bağlantılar için okuma moduna geç ya da parmağınla dokun.

![Renkler](gorseller/onizleme-renkler.png)

- **Kapak** ve **İçindekiler:** her bölüme tek dokunuşla gidilir
- **Kenar sekmeleri:** sağda içindekiler ve 12 ay; solda 2027, Hedefler, Alışkanlık, Finans, Sağlık, Projeler, Okul/İş, Hobiler, Şablonlar, Notlar
- **Yıllık:** takvim, özel günler, hedefler, vizyon panosu, yılın özeti, kendime mektup, doğum günleri, okuma listesi
- **Aylık (12 ay):** aylık plan (güne dokun: günlük sayfa, H düğmesi: haftalık sayfa), alışkanlık takibi, bütçe
- **Haftalık (53 hafta)** ve **günlük (365 gün)** sayfalar
- **Takipçiler:** ruh hali, alışkanlık, uyku, 30/100 gün, okuma, bütçe, harcama, birikim, borç, sağlık, egzersiz, kilo, yemek planı
- **Hedef ve proje sayfaları**, **okul ve iş** sayfaları, **hobiler**, **şablonlar** ve 10 not sayfası

| Aylık | Haftalık | Günlük |
|---|---|---|
| ![](gorseller/onizleme-aylik.png) | ![](gorseller/onizleme-haftalik.png) | ![](gorseller/onizleme-gunluk.png) |

PDF'leri yeniden üretmek ya da değiştirmek için:

    pip install reportlab
    python3 olustur.py                 # 8 rengin hepsi
    python3 olustur.py --renk mint     # tek renk

Renkler `TEMALAR`, tatiller `OZEL` sözlüğündedir.
