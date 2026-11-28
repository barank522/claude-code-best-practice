# Makine Dairesi seri stili

Seçilen kapak: bölümün kendi 3D karesi + üç satırlık kanca. Açıklama metni de aynı kalıpla yazılır.

## Kapak

- Zemin: bölümün tam ekran 3D render'ından konunun büyük ve net göründüğü bir kare (videonun açılış kancasındaki kare iyi çalışır).
- Üst ve alt koyulaştırılır; özne ortada parlak kalır.
- Üstte sarı `MAKİNE DAİRESİ · 9/30`.
- Altta üç satır kanca, büyük harf, Inter Black, siyah kontur: 1. satır beyaz, 2. satır sarı `#FFC22E`, 3. satır beyaz soru.
- Bütün yazı profil ızgarasının gördüğü orta 1080x1350 alanın içinde kalır.

```bash
python3 cover_frame.py --frame ../frames_tall/00090.png --no 9 --hook "BİNLERCE TON|TEK PERVANE|NASIL İTİYOR?" --out kapak.jpg
```

Çıktı: `kapak.jpg` (Reels kapağı, 1080x1920) ve `kapak_profil_1080x1350.jpg` (ızgara önizlemesi).

## Açıklama metni kalıbı

1. İlk satır (125 karakterden kısa): videonun sonundaki soru + "Tahminini yorumlara yaz." Aranacak ana kelime bu satırda geçer.
2. Kısa bağlam cümlesi: konu ve kaç adımda anlatıldığı.
3. Bir ya da iki kısa paragraf: adımların özeti; aranacak terimler doğal cümle içinde.
4. `Gemi makine dairesi serisi, bölüm N/30.`
5. En fazla 5 hashtag, en altta: `#gemi #denizcilik #<konu> #makinedairesi #mühendislik`.

Tek çağrı (yorum), link yok, emoji yok, bölüm adına vaat yok.

## Alternatifler

`cover.py` (blueprint poster) ve `styles.py` (10 stil) ihtiyaç olursa diye duruyor.
