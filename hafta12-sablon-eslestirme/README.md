# Hafta 12 - Fikstürde ve bantta şablonla parça aramak (Python / OpenCV)

Hocanın verdiği template matching veri seti ile yapıldı. Kod `anil_fikstur_bant.py`, rapor `Anil_Akyil_fikstur_ve_bant_raporu.docx`. Veri `veri` klasöründe.

## Nasıl çalıştırılıyor
```
python anil_fikstur_bant.py
```
Sadece bazı görevleri çalıştırmak için numaralarını yazmak yeterli, ör. `python anil_fikstur_bant.py 4 5`.
Gerekenler: python 3, opencv-python, numpy. Çıktılar `cikti` klasörüne yazılır, sayılar `cikti/sonuclar.json` dosyasında.
Windows'ta yolda Türkçe karakter varsa `cv2.imread` dosyayı açamıyor, o yüzden bu klasörün içinden çalıştırın.

## Kodda neler yapıyorum
1. 6 yöntemle (`TM_SQDIFF` ... `TM_CCOEFF_NORMED`) fikstürde tek parça bulma ve skor haritaları
2. Eşik + `cv2.dnn.NMSBoxes` ile fikstür doluluk kontrolü (doğru / boş / ters-eğik-kusurlu), eşik 0.6 ve 0.8
3. Kendi `my_ssd` ve `my_ncc` fonksiyonlarım, OpenCV ile fark ve süre karşılaştırması
4. Konveyör videolarında x = 480 çizgisini geçen parçaları sayma, sayaçlı çıktı videoları
5. Zor videoda 0.5 - 0.9 eşik taraması ve fikstür şablonunun videoda denenmesi

## Bulduğum sayılar
| | Benim | Doğru cevap |
|---|---|---|
| fikstur_A (eşik 0.8) | 24 cebin 24'ü aynı | - |
| fikstur_B (eşik 0.8) | 24 cebin 23'ü aynı | - |
| konveyor_kolay (eşik 0.8) | 19 | 19 |
| konveyor_zor (eşik 0.8) | 14 | 14 |

## Takıldığım yerler
- fikstur_B'de 6 derece eğik takılmış parçayı yakalayamadım, skoru 0.879 ve doğru parçalara çok yakın.
- Videoda takip çok basit, bandın soldan sağa 6 piksel/kare gittiğini varsayıyor.
- Kendi SSD/NCC fonksiyonlarım döngüyle yazıldığı için OpenCV'den yüzlerce kat yavaş.
