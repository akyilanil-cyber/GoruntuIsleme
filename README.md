# Görüntü İşleme Dersi Ödevleri

Görüntü İşleme dersinin haftalık ödevleri (C++ / OpenCV, birkaçı Python). Her haftanın ödevleri kendi klasöründe (`hafta02` ... `hafta13`). Görev klasörlerinde kod, kısa bir README ve çıktı resimleri var.

Ödevleri hangi tarihte eklediğim commit geçmişinde görünüyor (Commits sayfası).

## Haftalar
| Hafta | Form konusu | Klasör |
|---|---|---|
| Hafta 2 | Quantizasyon ve Histogram | [hafta02-quantizasyon-histogram](hafta02-quantizasyon-histogram) |
| Hafta 3 | Uzamsal Filtreler | [hafta03-uzamsal-filtreler](hafta03-uzamsal-filtreler) |
| Hafta 4 | Kenar Tespit Filtreleri | [hafta04-kenar-tespit](hafta04-kenar-tespit) |
| Hafta 5 | Renk Uzayları | [hafta05-renk-uzaylari](hafta05-renk-uzaylari) |
| Hafta 6 | Hough Transform | [hafta06-hough-transform](hafta06-hough-transform) |
| Hafta 7 | FFT | [hafta07-fft](hafta07-fft) |
| Hafta 9 | Renkli Görüntüler | [hafta09-renkli-goruntuler](hafta09-renkli-goruntuler) |
| Hafta 10 | Stereo Eşleştirme | [hafta10-stereo](hafta10-stereo) |
| Hafta 12 | Şablon Eşleştirme | [hafta12-sablon-eslestirme](hafta12-sablon-eslestirme) |
| Hafta 13 | Öznitelik Vektörü Oluşturma | [hafta13-bolge-vektorleri](hafta13-bolge-vektorleri) |

## Hafta 2 - Quantizasyon ve Histogram
| Klasör | Konu |
|---|---|
| [hafta02-quantizasyon-histogram/Odev1](hafta02-quantizasyon-histogram/Odev1) | Farklı çözünürlüklerde yeniden boyutlandırma |
| [hafta02-quantizasyon-histogram/Odev2](hafta02-quantizasyon-histogram/Odev2) | K-Means ile renk nicemleme |
| [hafta02-quantizasyon-histogram/Odev3](hafta02-quantizasyon-histogram/Odev3) | Parçalı histogram (4 thread) |
| [hafta02-quantizasyon-histogram/Odev4](hafta02-quantizasyon-histogram/Odev4) | Doğrusal parlaklık / kontrast dönüşümü |

## Hafta 3 - Uzamsal Filtreler
| Klasör | Konu |
|---|---|
| [hafta03-uzamsal-filtreler/Odev2](hafta03-uzamsal-filtreler/Odev2) | Elle histogram eşitleme |
| [hafta03-uzamsal-filtreler/Odev3](hafta03-uzamsal-filtreler/Odev3) | CLAHE |
| [hafta03-uzamsal-filtreler/Odev4](hafta03-uzamsal-filtreler/Odev4) | 3x3 ortalama filtresi ile gürültü bastırma |

## Hafta 4 - Kenar Tespit Filtreleri
| Klasör | Konu |
|---|---|
| [hafta04-kenar-tespit/Odev1](hafta04-kenar-tespit/Odev1) | Prewitt [-1 0 1] filtresi (Gauss yumuşatma ile) |
| [hafta04-kenar-tespit/Odev2](hafta04-kenar-tespit/Odev2) | Prewitt [-1 -1 -1; 0 0 0; 1 1 1] filtresi |
| [hafta04-kenar-tespit/Odev3](hafta04-kenar-tespit/Odev3) | Yatay ve dikey Sobel filtreleri |
| [hafta04-kenar-tespit/Odev4](hafta04-kenar-tespit/Odev4) | Sobel ve Prewitt karşılaştırması ([Karsilastirma.md](hafta04-kenar-tespit/Odev4/Karsilastirma.md)) |
| [hafta04-kenar-tespit/Odev5](hafta04-kenar-tespit/Odev5) | 3x3 Laplacian ile kenar tespiti ([Karsilastirma.md](hafta04-kenar-tespit/Odev5/Karsilastirma.md)) |
| [hafta04-kenar-tespit/Odev6](hafta04-kenar-tespit/Odev6) | 7x7 Laplacian of Gaussian ([Rapor.md](hafta04-kenar-tespit/Odev6/Rapor.md)) |
| [hafta04-kenar-tespit/Odev7](hafta04-kenar-tespit/Odev7) | OpenCV Canny, süre ve doğruluk karşılaştırması |
| [hafta04-kenar-tespit/Canny](hafta04-kenar-tespit/Canny) | Haftalık ödev: Canny'nin sıfırdan yazılması ([Canny_Adimlari.md](hafta04-kenar-tespit/Canny/Canny_Adimlari.md)) |
| [hafta04-kenar-tespit/Colab_CUDA](hafta04-kenar-tespit/Colab_CUDA) | Google Colab'da CUDA destekli OpenCV kurulumu |
| [hafta04-kenar-tespit/Boyutlandirma](hafta04-kenar-tespit/Boyutlandirma) | Dizindeki görüntüleri 1024x768'e boyutlandırma |
| [hafta04-kenar-tespit/Ortak](hafta04-kenar-tespit/Ortak) | Hafta 4 projelerinin ortak kullandığı fonksiyonlar |

## Hafta 5 - Renk Uzayları
| Klasör | Konu |
|---|---|
| [hafta05-renk-uzaylari/Odev1](hafta05-renk-uzaylari/Odev1) | Kanal histogramları (calcHist) |
| [hafta05-renk-uzaylari/Odev2](hafta05-renk-uzaylari/Odev2) | Kendi calcHist fonksiyonu |
| [hafta05-renk-uzaylari/Odev3](hafta05-renk-uzaylari/Odev3) | RGB → gri dönüşümü ve hata değeri |
| [hafta05-renk-uzaylari/Odev4](hafta05-renk-uzaylari/Odev4) | Renk uzayı dönüşümleri (fonksiyon pointer'ları ile) |
| [hafta05-renk-uzaylari/CUDA](hafta05-renk-uzaylari/CUDA) | Haftalık ödev: tüm görevlerin CUDA ile gerçekleştirilmesi |

## Hafta 6 - Hough Transform
[hafta06-hough-transform](hafta06-hough-transform): HoughLines/HoughLinesP, kendi doğru ve çember Hough dönüşümüm, HoughCircles, eş merkezli çemberler, CUDA (T4). Görevlerin hepsi `hough.cpp` içinde, CUDA kısmı `hough_cuda.cu` içinde.

## Hafta 7 - FFT
[hafta07-fft](hafta07-fft): Elle yazdığım 1B/2B DFT, gürültü ekleme, Gauss/medyan filtreleri, LP/HP/BP/BR frekans filtreleri. Görevlerin hepsi `fft_odev.cpp` içinde.

## Hafta 9 - Renkli Görüntüler
[hafta09-renkli-goruntuler](hafta09-renkli-goruntuler): Python ile yaptım. Renk uzayları, ten tespiti, webcam, Hough ile trafik tabelası. Kod `odev.py`, rapor `odev_rapor.docx`.

## Hafta 10 - Stereo Eşleştirme
[hafta10-stereo](hafta10-stereo): Python ile yaptım. BM, SGBM, SAD/SSD/ZNCC ve kendi SGBM'im, Tsukuba çifti ile. Kod `stereo_odev.py`, rapor `stereo_rapor.docx`.

## Hafta 12 - Şablon Eşleştirme
[hafta12-sablon-eslestirme](hafta12-sablon-eslestirme): Python ile yaptım. matchTemplate'in 6 yöntemi, NMSBoxes ile fikstür kontrolü, kendi SSD/NCC fonksiyonlarım ve konveyör videosunda parça sayma. Kod `anil_fikstur_bant.py`, rapor `Anil_Akyil_fikstur_ve_bant_raporu.docx`.

## Hafta 13 - Öznitelik Vektörü Oluşturma
[hafta13-bolge-vektorleri](hafta13-bolge-vektorleri): Python ile yaptım. Resimden kestiğim bölgeyi renk, LBP, HOG ve birkaç başka sayı dizisine çevirip kendi yakınlık ölçütümle karşılaştırıyorum. Kod `anil_bolge_vektoru.py`, rapor `Anil_Akyil_bolge_vektoru_raporu.docx`.

## Çalıştırma
1. `GoruntuIsleme.slnx` dosyasını Visual Studio ile açın.
2. Çalıştırmak istediğiniz projeye sağ tıklayıp "Başlangıç projesi olarak ayarla" deyin. Platform **x64** olmalı.
3. Programlar resmi kendi klasöründen okuyor (`resim.jpg`), çalışma dizini proje klasörü.

CUDA projeleri (`hafta05-renk-uzaylari/CUDA`, `hafta04-kenar-tespit/Colab_CUDA`) NVIDIA ekran kartı istediği için çözüme eklemedim, nasıl derleneceği kendi README'lerinde yazıyor. Hafta 6 ve Hafta 7 kendi `derle.cmd` dosyalarıyla derleniyor.

## Gereksinimler
Visual Studio 2026, OpenCV 4.14.0 (`C:\opencv`)
