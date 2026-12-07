# Hafta 7 - FFT / DFT Ödevi

## Kapsam
Ödevde istenen on görev C++17 ile `fft_odev.cpp` dosyasında yapıldı. 1B DFT ve ters DFT doğrudan toplamla, 2B DFT satır ve sütun dönüşümleriyle elle yazıldı. Hazır dönüşümler (OpenCV, NumPy) yalnızca doğruluk kontrolünde referans olarak kullanıldı.

Yapılanlar: sinüs vektörü oluşturma, gürültü ekleme, Gauss ve medyan filtreleri, 1B DFT / IDFT ve spektrum, 2B DFT / IDFT, düşük geçiren (LP), yüksek geçiren (HP), band geçiren (BP) ve band durduran (BR) frekans filtreleri, MSE / ZNCC / PSNR karşılaştırmaları. Yöntem ve yorumlar `FFT_Odevi_Rapor.pdf` içindedir.

## Derleme ve çalıştırma
- Windows: `derle.cmd` (OpenCV `C:\opencv`, Visual Studio 18 Community yollarına göre yazıldı, farklıysa değiştirilmeli).
- Linux: `g++ -O2 -std=c++17 fft_odev.cpp -o fft_odev $(pkg-config --cflags --libs opencv4)` sonra `./fft_odev`
- Giriş fotoğrafı `girdiler/building.jpg` (OpenCV örnek verisi). Çalışma dizini bu klasör olmalıdır.
- Bağımsız kontrol: NumPy kurulu Python ile `python dogrula.py`

## Parametreler
- Sinyaller: N=1024, fs=1024 Hz. Sinyal 1: 50 Hz, A=12, faz π/6. Sinyal 2: 30 Hz, A=5, faz -π/4.
- Gürültü oranı q=0.25, tohumlar 101 ve 202.
- Görüntü: 128x128 double. Gauss gürültüsü sigma=20 (tohum 303), tuz-biber q=0.1 (tohum 404).
- Maskeler: LP D<=12, HP D>12, BP 6<=D<=22, BR bandın tümleyeni.

## Çıktılar (sonuclar/)
- `.csv`: sinyaller, katsayılar, spektrumlar, metrikler.
- `.png`: yalnızca gösterim için (HP/BP sonuçlarına +128 eklenip 0..255'e kırpıldı). Spektrumlar ortak `log(1+|F|)` ölçeğindedir, DC merkezdedir.
- `.bin`: float64 little-endian ham matrisler. `*_kompleks.bin` şekli [128,128,2] (son eksen reel/sanal), diğerleri [128,128]. MSE/ZNCC/PSNR bu kırpılmamış matrisler üzerinden hesaplanır.
- `test.txt`: birim test sonuçları.
