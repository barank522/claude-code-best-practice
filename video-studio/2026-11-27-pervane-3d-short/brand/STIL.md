# Makine Dairesi kapak stili

Her bölüm aynı şablonu kullanır. Değişen yalnızca bölüm numarası, başlık, tek satırlık soru ve ortadaki ikon.

## Görünüm

- Zemin: lacivert `#0B1626`, üstünde ince mühendislik ızgarası (30 px ince, 150 px kalın çizgi).
- Üst: `MAKİNE DAİRESİ` aralıklı sarı etiket ve sağa uzanan sarı çizgi.
- Bölüm numarası: iki haneli, içi boş sarı kontur (`09`), yanında gri `/30`.
- Orta: konunun sarı çizgi ikonu; etrafında gri çember, turuncu ölçekli dış halka ve nişangâh.
- Başlık: tek kelime ya da kısa ad, büyük harf, beyaz Inter Black.
- Soru: tek satır, sarı Inter Bold. Videonun cevapladığı soru.
- Alt: 30 noktalı seri ilerlemesi (yayınlanan bölümler dolu) ve `@gemininsirri`.
- Renkler: sarı `#FFC22E`, turuncu `#E0845F`, beyaz, gri `#96AAC4`. Yazı tipi: Inter.
- Bütün yazı profil ızgarasının gördüğü orta 1080x1350 alanın içinde kalır.

## Yeni bölüm kapağı

```bash
python3 cover.py --no 10 --title "BASKI YATAĞI" --question "Gemiyi asıl iten nokta neresi?" --icon <ikon> --out kapak.jpg
```

Çıktı: `kapak.jpg` (Reels kapağı, 1080x1920) ve `kapak_profil_1080x1350.jpg` (ızgara önizlemesi).
Yeni konu için `cover.py` içindeki `ICONS` sözlüğüne bir çizgi ikon fonksiyonu eklenir; ikon yoksa çerçeve boş kalır.
