# Görüntü İşleme Dersi Ödevleri

Görüntü İşleme dersinin haftalık ödevleri (C++ / OpenCV, birkaçı Python). Her haftanın ödevleri kendi klasöründe (`Hafta2` ... `Hafta7`). Görev klasörlerinde kod, kısa bir README ve çıktı resimleri var.

Ödevleri hangi tarihte eklediğim commit geçmişinde görünüyor (Commits sayfası).

## Haftalar
| Hafta | Form konusu | Klasör |
|---|---|---|
| Hafta 2 | Quantizasyon ve Histogram | [Hafta2](Hafta2) |
| Hafta 3 | Uzamsal Filtreler | [Hafta3](Hafta3) |
| Hafta 4 | Kenar Tespit Filtreleri | [Hafta4](Hafta4) |
| Hafta 5 | Renk Uzayları | [Hafta5](Hafta5) |
| Hafta 6 | Hough Transform | [Hafta6](Hafta6) |
| Hafta 7 | FFT | [Hafta7](Hafta7) |

## Hafta 2 - Quantizasyon ve Histogram
| Klasör | Konu |
|---|---|
| [Hafta2/Odev1](Hafta2/Odev1) | Farklı çözünürlüklerde yeniden boyutlandırma |
| [Hafta2/Odev2](Hafta2/Odev2) | K-Means ile renk nicemleme |
| [Hafta2/Odev3](Hafta2/Odev3) | Parçalı histogram (4 thread) |
| [Hafta2/Odev4](Hafta2/Odev4) | Doğrusal parlaklık / kontrast dönüşümü |

## Hafta 3 - Uzamsal Filtreler
| Klasör | Konu |
|---|---|
| [Hafta3/Odev2](Hafta3/Odev2) | Elle histogram eşitleme |
| [Hafta3/Odev3](Hafta3/Odev3) | CLAHE |
| [Hafta3/Odev4](Hafta3/Odev4) | 3x3 ortalama filtresi ile gürültü bastırma |

## Hafta 4 - Kenar Tespit Filtreleri
| Klasör | Konu |
|---|---|
| [Hafta4/Odev1](Hafta4/Odev1) | Prewitt [-1 0 1] filtresi (Gauss yumuşatma ile) |
| [Hafta4/Odev2](Hafta4/Odev2) | Prewitt [-1 -1 -1; 0 0 0; 1 1 1] filtresi |
| [Hafta4/Odev3](Hafta4/Odev3) | Yatay ve dikey Sobel filtreleri |
| [Hafta4/Odev4](Hafta4/Odev4) | Sobel ve Prewitt karşılaştırması ([Karsilastirma.md](Hafta4/Odev4/Karsilastirma.md)) |
| [Hafta4/Odev5](Hafta4/Odev5) | 3x3 Laplacian ile kenar tespiti ([Karsilastirma.md](Hafta4/Odev5/Karsilastirma.md)) |
| [Hafta4/Odev6](Hafta4/Odev6) | 7x7 Laplacian of Gaussian ([Rapor.md](Hafta4/Odev6/Rapor.md)) |
| [Hafta4/Odev7](Hafta4/Odev7) | OpenCV Canny, süre ve doğruluk karşılaştırması |
| [Hafta4/Canny](Hafta4/Canny) | Haftalık ödev: Canny'nin sıfırdan yazılması ([Canny_Adimlari.md](Hafta4/Canny/Canny_Adimlari.md)) |
| [Hafta4/Colab_CUDA](Hafta4/Colab_CUDA) | Google Colab'da CUDA destekli OpenCV kurulumu |
| [Hafta4/Boyutlandirma](Hafta4/Boyutlandirma) | Dizindeki görüntüleri 1024x768'e boyutlandırma |
| [Hafta4/Ortak](Hafta4/Ortak) | Hafta 4 projelerinin ortak kullandığı fonksiyonlar |

## Hafta 5 - Renk Uzayları
| Klasör | Konu |
|---|---|
| [Hafta5/Odev1](Hafta5/Odev1) | Kanal histogramları (calcHist) |
| [Hafta5/Odev2](Hafta5/Odev2) | Kendi calcHist fonksiyonu |
| [Hafta5/Odev3](Hafta5/Odev3) | RGB → gri dönüşümü ve hata değeri |
| [Hafta5/Odev4](Hafta5/Odev4) | Renk uzayı dönüşümleri (fonksiyon pointer'ları ile) |
| [Hafta5/CUDA](Hafta5/CUDA) | Haftalık ödev: tüm görevlerin CUDA ile gerçekleştirilmesi |
| [Hafta5/Renkli_Goruntuler_Python](Hafta5/Renkli_Goruntuler_Python) | Python: renk uzayları, ten tespiti, webcam, Hough ile trafik tabelası |

## Hafta 6 - Hough Transform
[Hafta6](Hafta6): HoughLines/HoughLinesP, kendi doğru ve çember Hough dönüşümüm, HoughCircles, eş merkezli çemberler, CUDA (T4). Görevlerin hepsi `hough.cpp` içinde, CUDA kısmı `hough_cuda.cu` içinde.

## Hafta 7 - FFT
[Hafta7](Hafta7): Elle yazdığım 1B/2B DFT, gürültü ekleme, Gauss/medyan filtreleri, LP/HP/BP/BR frekans filtreleri. Görevlerin hepsi `fft_odev.cpp` içinde.

## Diğer
| Klasör | Konu |
|---|---|
| [Stereo_Eslestirme_Python](Stereo_Eslestirme_Python) | Stereo eşleştirme: BM, SGBM, SAD/SSD/ZNCC, kendi SGBM (Python) |

## Çalıştırma
1. `GoruntuIsleme.slnx` dosyasını Visual Studio ile açın.
2. Çalıştırmak istediğiniz projeye sağ tıklayıp "Başlangıç projesi olarak ayarla" deyin. Platform **x64** olmalı.
3. Programlar resmi kendi klasöründen okuyor (`resim.jpg`), çalışma dizini proje klasörü.

CUDA projeleri (`Hafta5/CUDA`, `Hafta4/Colab_CUDA`) NVIDIA ekran kartı istediği için çözüme eklemedim, nasıl derleneceği kendi README'lerinde yazıyor. Hafta 6 ve Hafta 7 kendi `derle.cmd` dosyalarıyla derleniyor.

## Gereksinimler
Visual Studio 2026, OpenCV 4.14.0 (`C:\opencv`)
