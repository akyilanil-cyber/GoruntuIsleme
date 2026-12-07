# Hafta 9 - Renkli Görüntüler (Python / OpenCV)

Bu ödev Python ile yapıldı (diğer klasörler C++). Kodun hepsi `odev.py` dosyasında, rapor `odev_rapor.docx`.

## Çalıştırma
```
python odev.py                    # soru 2-5 (bmp, 8k, renk uzayları, ten tespiti)
python odev.py webcam             # webcam hareket + ten tespiti (q ile çıkış, s ile kaydet)
python odev.py tabela tabelalar   # trafik tabelası (Kaggle veri seti klasörü verilmeli)
```
Gerekenler: python 3, opencv-python, numpy, python-docx (sadece rapor için).

## İçindekiler
- Renk uzayları: RGB, gray, HSV, HSI (formülle elle yazıldı), YUV, YCbCr, Lab
- 1000x1000 renkli ve gri bmp boyut farkı (3 kat)
- 8K resimde numpy ile piksel / 2 ve döngü ile süre karşılaştırması
- Ten tespiti: RGB, YCbCr, HSV eşikleri, ten olmayan yerler kırmızı
- Webcam: ardışık kare farkı ile hareketli alan (ROI), ROI içinde ten tespiti
- Hough Transform: kırmızı çemberli trafik tabelaları. RGB, HSV ve Lab'de ayrı ayrı kırmızı maske + HoughCircles, sonuçlar raporda

## Sonuçlar (kısaca)
Veri setinde 2614 resim var. Çember bulunan resim sayısı: RGB 1000, HSV 1003, Lab 980. Parametreleri örnek bir kümede deneyerek seçtim (en küçük yarıçap görüntünün %5'i, param2 = 25, halka kırmızı oranı %20). Kalabalık arka planda yanlış çember bulabiliyor, elips olan tabelaları kaçırıyor. Ayrıntılar raporda.

`cikti` klasöründe örnek çıktılar var (bmp dosyaları yer kaplamasın diye png yapıldı). Webcam videosu ve veri seti repoya konmadı.
