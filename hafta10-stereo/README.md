# Hafta 10 - Stereo Eşleştirme (Python / OpenCV)

Tsukuba stereo çifti ile yapıldı. Kod `stereo_odev.py`, rapor `stereo_rapor.docx`. Veri `tsukuba` klasöründe.

## Çalıştırma
```
python stereo_odev.py
```
Gerekenler: python 3, opencv-python, numpy. Çıktılar `cikti_stereo` klasörüne yazılır.

## İçindekiler
1. OpenCV StereoBM ve StereoSGBM ile disparite haritası
2. Kendi yazdığım blok eşleştirme (maliyet hacmi, boxFilter ile)
3. SAD, SSD ve ZNCC maliyet fonksiyonları (fonksiyon parametresi olarak verildi) ve karşılaştırma
4. Kendi SGBM kodum: 8 yönde yol maliyeti, P1 ve P2 cezaları, medyan filtre. P2 için birkaç değer denendi
5. Haftalık ödev: kenar noktalarında seyrek stereo (Canny + patch eşleştirme)

Hata oranı gerçek disparite haritasına göre hesaplandı (fark 2 pikselden büyükse hatalı, soldaki ilk 32 sütun sayılmadı).

## Notlar
- Kendi SGBM'im ile OpenCV'nin SGBM'i parametreleri tam aynı olmadığı için karşılaştırma tam adil değil.
- Seyrek yöntem bu denemede optimize boxFilter yöntemden hızlı çıkmadı. Rapor da bunu yazıyor.
