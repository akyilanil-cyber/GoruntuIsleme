# Hafta 4 - Ortak Dosyalar

Bu klasör kendi başına çalışan bir proje değildir. Hafta 4 kenar tespiti ödevlerinin (`Hafta4_Odev1` - `Hafta4_Odev7`) ortak kullandığı dosyaları içerir.

| Dosya | İçeriği |
|---|---|
| `kenar_ortak.hpp` | Ortak fonksiyonlar: Prewitt, Sobel, 3x3 Laplacian ve 7x7 LoG çekirdekleri, gradyan büyüklüğü, sıfır geçişi, sentetik test görüntüsü, doğruluk ve süre ölçümü |
| `OpenCV_Release.props` | Visual Studio için OpenCV 4.14.0 yol ve kütüphane ayarı (`C:\opencv`, x64). OpenCV başka bir yerdeyse yollar değiştirilmelidir. |

Ödev projeleri bu dosyalara göreli yol ile bağlanır, bu yüzden klasör yerinden oynatılmamalıdır.
