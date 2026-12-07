# Hafta 6 - Hough Dönüşümü

## Kapsam
Hough dönüşümü ödevinin tüm görevleri tek dosyada (`hough.cpp`) yapıldı. CUDA kısmı ayrı (`hough_cuda.cu`).

| Görev | Çıktılar (sonuclar/) |
|---|---|
| 1. Canny → median → HoughLines / HoughLinesP | `01_*` |
| 2. Kendi doğru Hough dönüşümü, oylama matrisi | `02_*` |
| 3. Canny → median → HoughCircles | `03_*` |
| 4. Kendi çember Hough dönüşümü (3B oylama) | `04_*` |
| 5. Ortak merkezli (eş merkezli) çemberler | `05_*` |
| Fotoğraf üzerinde denemeler (building.jpg, smarties.png) | `foto_*` |
| CUDA ile doğru Hough (Tesla T4, Colab) | `gpu-sonuclar/` |

Ayrıntılı açıklama, yöntem ve yorumlar `Hough_Odevi_Rapor.pdf` içindedir.

## Derleme ve çalıştırma
- Windows: `derle.cmd` (OpenCV `C:\opencv`, Visual Studio 18 Community yollarına göre yazıldı, farklıysa değiştirilmeli).
- Linux: `g++ -O2 -std=c++17 hough.cpp -o hough $(pkg-config --cflags --libs opencv4)` sonra `./hough`
- CMake: `cmake -S . -B build; cmake --build build`
- Program girdileri `girdiler` klasöründen okur, çalışma dizini bu klasör olmalıdır.

CUDA (Tesla T4):
```
nvcc -O2 --fmad=false -std=c++17 -arch=sm_75 hough_cuda.cu -o hough_cuda
```
Başka bir ekran kartında `sm_75` yerine uygun compute capability yazılır. `Hough_CUDA.ipynb` aynı testleri Colab'da (Çalışma zamanı > T4 GPU) tek hücrede çalıştırır. Gerçek GPU günlüğü `gpu-sonuclar/gpu_test.txt` dosyasındadır.

## Notlar
- Oy matrisi dosyaları (`*.bin`) boyutları büyük olduğu için bu repoya konmadı. Oy görüntüleri `log(1+A)` ile ölçeklenmiş PNG olarak `sonuclar` içindedir. Örnek oy adımları `*_oylama_ornegi.csv` dosyalarındadır.
- `building.jpg` ve `smarties.png` OpenCV örnek verilerindendir: https://github.com/opencv/opencv/tree/4.x/samples/data
- Kontrollü deney görüntüleri `hough.cpp` tarafından üretilir.
