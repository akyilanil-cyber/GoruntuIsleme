# Hafta 13 - Resimden kestiğim parçayı sayılara çevirip karşılaştırmak (Python / OpenCV)

Resimden bir bölge (ROI) kesiyorum, o bölgeyi bir sayı dizisine (öznitelik vektörü) çeviriyorum, sonra iki dizinin ne kadar yakın olduğunu kendi yazdığım ölçütle hesaplıyorum. Kod `anil_bolge_vektoru.py`, rapor `Anil_Akyil_bolge_vektoru_raporu.docx`.

Resimler `veri` klasöründe: `fruits.jpg`, `baboon.jpg`, `building.jpg` (4. haftada kullandıklarım) ve 10. haftadaki tsukuba çiftinden iki kare. Üç resimden 96x96'lık 12 bölge seçtim, hangileri olduğu `cikti/roi_secimi.jpg`'de görünüyor.

## Nasıl çalıştırılıyor
Bu klasörün içinden:
```
python anil_bolge_vektoru.py
```
İstediğin iki bölgeyi karşılaştırmak için (her resimden sonra x y genişlik yükseklik):
```
python anil_bolge_vektoru.py karsilastir veri/fruits.jpg 135 150 96 96 veri/building.jpg 100 488 96 96
```
Gerekenler: python 3, opencv-python, numpy. Çıktılar `cikti` klasörüne yazılır. 12 bölgenin vektörleri `cikti/vektorler/*.csv` dosyalarında (her satırda bölge adı ve sayılar).

## 1) Bölgenin renklerini 48 sayıya indirdim
`renk_vektoru`: bölgeyi HSV'ye çeviriyorum, her kanalı 16 kutuya bölüp piksel sayıyorum (`np.bincount` ile, `cv2.calcHist` kullanmadan), üçünü yan yana koyup toplamı 1 yapıyorum. Aynısının BGR hali de var (`renk_bgr`), ikisini karşılaştırdım.

## 2) Doku ve kenar için LBP, HOG ve yanına koyduklarım
Bölgeyi önce 64x64 griye çeviriyorum, böylece bölgenin boyu ne olursa olsun vektörün boyu aynı kalıyor.

| Vektör | Boy | Ne yapıyor | Kim yazdı |
|---|---|---|---|
| `lbp` | 256 | her pikseli 8 komşusuyla karşılaştırıp kod üretiyor, kodların histogramı | ben |
| `hog` | 1764 | 8x8 hücrelerde 9 yönlü gradyan histogramı, 2x2 bloklarda normalize (L2-Hys) | ben |
| `glcm` | 16 | gri seviye eş oluşum matrisi, 4 yönde kontrast, enerji, homojenlik, korelasyon | ben |
| `moment` | 9 | her renk kanalının ortalaması, standart sapması, çarpıklığı | ben |
| `sift` | 128 | bölgenin ortasına tek nokta koyup SIFT tarifi alıyorum | OpenCV |
| `birlesik` | 2068 | renk (HSV) + LBP + HOG yan yana, her parçanın toplamı 1/3 | ben |

HOG'um sade bir sürüm: hücreler arasında yumuşatma ve blok içinde Gauss ağırlığı yok.

Birleşik vektörde her parçanın toplamı 1/3. Böylece benim ölçütümde ve Manhattan'da üç parça en fazla aynı kadar etki edebiliyor; Öklid ve kosinüste ise renk ağır basıyor (rakamı aşağıda).

## 3) İki dizi ne kadar yakın: kendi ölçütüm
```
yakinlik(a, b) = 1 - toplam( (a-b)^2 / (|a|+|b|) ) / toplam( |a|+|b| )
```
1 ise iki vektör aynı. Histogramlarda hiç ortak dolu kutu yoksa 0 çıkıyor (momentler gibi eksi olabilen vektörlerde ters işaretli sayılar da 0'a götürüyor). Ki-kare uzaklığından yola çıktım; toplamı 1 olan histogramlarda benim uzaklığım OpenCV'deki `HISTCMP_CHISQR_ALT` değerinin dörtte biri oluyor, yani yepyeni bir ölçü değil, ki-karenin 0-1 arasında okunan hali. Farkın karesini o iki sayının büyüklüğüne bölünce küçük kutulardaki farklar da sayılıyor: 0.01 ile 0.03 arasındaki fark, 0.30 ile 0.32 arasındaki farktan daha önemli oluyor. Her terim en fazla `|a|+|b|` olabildiği için sonuç 0'ın altına inmiyor. İkisi de 0 olan elemanları atlıyorum.

Elle örnek: a = (0.5, 0.3, 0.2), b = (0.4, 0.4, 0.2). Terimler 0.01/0.9 + 0.01/0.7 + 0 = 0.0254, payda 2, yakınlık = 1 - 0.0127 = **0.987**.

Karşılaştırmak için aynı koda Öklid, Manhattan, kosinüs ve histogram kesişimini de yazdım.

## Bulduğum sayılar

### Bozulmuş bölge kendi aslını bulabiliyor mu
12 bölgenin her birini 7 şekilde bozdum (parlaklık +40, kontrast x0.7, gürültü, bulanıklık, sağa ve aşağı 12'şer piksel kaydırma, 15 derece döndürme, 1.2 kat büyütme), 84 sorgu çıktı. Her sorgu için 12 asıl bölge içinden en yakın olanı arıyorum.

| Vektör | Benim | Öklid | Manhattan | Kosinüs | Kesişim |
|---|---|---|---|---|---|
| renk_bgr | 75 | 73 | 75 | 74 | 75 |
| renk_hsv | 79 | 77 | 80 | 79 | 80 |
| lbp | 70 | 71 | 68 | 71 | 68 |
| hog | 76 | 77 | 79 | 77 | 78 |
| glcm | 55 | 59 | 61 | 57 | - |
| moment | 78 | 78 | 78 | 78 | - |
| sift | 82 | 82 | 82 | 82 | 82 |
| birlesik | 83 | 78 | 84 | 80 | 84 |

Benim ölçütüm her yerde en iyisi değil. Sekiz vektörün toplamında 672 sorgunun Manhattan 607'sini, benimki ve kosinüs 598'ini, Öklid 595'ini doğru buldu. En çok GLCM'de geride kalıyor. Birleşik vektörde 83 ile Manhattan'ın (84) bir altında, Öklid (78) ve kosinüsten (80) iyi. Aradaki farkı renk kısmının ağırlığı açıklıyor: 66 bölge çiftinde Öklid uzaklığının karesinin ortalama %92.9'u renkten, %6.8'i LBP'den, sadece %0.3'ü HOG'dan geliyor.

Bozma türüne göre (benim ölçütüm, 12 üzerinden):

| Vektör | parlaklık | kontrast | gürültü | bulanık | kaydırma | döndürme | ölçek |
|---|---|---|---|---|---|---|---|
| renk_bgr | 3 | 12 | 12 | 12 | 12 | 12 | 12 |
| renk_hsv | 7 | 12 | 12 | 12 | 12 | 12 | 12 |
| lbp | 12 | 12 | 5 | 6 | 12 | 12 | 11 |
| hog | 12 | 12 | 11 | 12 | 5 | 12 | 12 |
| glcm | 11 | 4 | 6 | 4 | 10 | 11 | 9 |
| moment | 8 | 11 | 12 | 12 | 12 | 12 | 11 |
| sift | 12 | 12 | 12 | 12 | 10 | 12 | 12 |
| birlesik | 11 | 12 | 12 | 12 | 12 | 12 | 12 |

- Renk histogramını parlaklık bozuyor. BGR'de bütün kanallar kayıyor, HSV'de ton (H) yerinde kaldığı için daha iyi.
- LBP, pikseller 255'te kırpılmadıkça parlaklık ve kontrasttan pek etkilenmiyor. Bina cephesinde +40 yapınca gri piksellerin %72'si 255 oldu ve yakınlık 0.591'e indi (yine de kendini buldu). Gürültü ve bulanıklıkta komşu karşılaştırmaları değiştiği için zorlanıyor.
- GLCM komşu piksellerin gri farklarına baktığı için kontrastı kısmak, bulanıklaştırmak ve gürültü eklemek değerlerini doğrudan değiştiriyor (12'de 4, 4 ve 6).
- HOG kaydırmada zorlanıyor çünkü her sayı bölgenin belli bir yerine bağlı.
- Üçünü birleştirince biri zorlandığında diğerleri idare ediyor (84'te 83).
- Yine de SIFT tek başına 82 buluyor. Bu bölgelerde birleşiğin 2068 sayısı, SIFT'in 128 sayısından pek fazlasını vermedi.

### Süre ve ayırma
Süreler tek bölge için 100 tekrarın ortalaması (bilgisayara göre değişir). Son iki sütun benim ölçütümün ortalaması: "aynı bölge" bozulmuş halin kendi aslıyla, "farklı bölge" diğer 11 asılla yakınlığı.

| Vektör | Boy | Süre (ms) | Aynı bölge | Farklı bölge |
|---|---|---|---|---|
| renk_bgr | 48 | 0.091 | 0.897 | 0.429 |
| renk_hsv | 48 | 0.110 | 0.918 | 0.405 |
| lbp | 256 | 0.098 | 0.951 | 0.850 |
| hog | 1764 | 0.633 | 0.944 | 0.811 |
| glcm | 16 | 0.793 | 0.997 | 0.970 |
| moment | 9 | 0.655 | 0.990 | 0.802 |
| sift | 128 | 0.123 | 0.970 | 0.722 |
| birlesik | 2068 | 0.826 | 0.938 | 0.689 |

Her vektörün yakınlıkları başka aralıkta, o yüzden hepsine tek bir "aynı/farklı" eşiği konmuyor. Mesela portakalı 5 piksel sağa 5 piksel aşağı kaydırınca HOG 0.916 veriyor, alakasız bir çim bölgesi de 0.885; aynı iki denemede HSV histogramı 0.998 ve 0.127.

### İki ayrı kameradan aynı nesne
Tsukuba'nın soldaki ve sağdaki karesinden 6 nesne kestim (`cikti/roi_stereo.png`). Sağdaki yerlerini `cv2.matchTemplate` ile bir kere bulup koda elle yazdım, gözle de baktım. Sağdaki her bölge soldaki 6 bölge içinden kendini arıyor: GLCM dışındaki bütün vektörler her ölçüyle 6/6, GLCM ise benim ölçütümle 5/6 (kutuyu sahnedeki kamerayla karıştırdı). Birleşik vektörde sol-sağ yakınlığı 0.917 (lamba kolunun arkasında kalan kutu) ile 0.980 (büst) arasında. 6 aday arasından seçmek kolay bir test, bunu büyütmüyorum.

## Yazdıklarımı nasıl kontrol ettim
Kod her çalıştığında bunları da yazdırıyor (`cikti/ekran_ciktisi.txt`):
- renk histogramım `cv2.calcHist` ile aynı (fark 0)
- LBP, HOG hücreleri, GLCM ve momentler, düz döngüyle yazdığım ikinci halleriyle aynı (fark en fazla 1e-13 civarı)
- yukarıdaki elle örnek kodda da 0.987 çıkıyor
- 3x3'lük LBP örneği 241 veriyor (1+16+32+64+128)
- yatay kenarda HOG oyunun tamamı 90 derece kutusuna gidiyor
- Öklid ve Manhattan `cv2.norm` ile, kesişim `cv2.compareHist` ile aynı
- toplamı 1 olan histogramlarda benim uzaklığım `HISTCMP_CHISQR_ALT / 4` ediyor
- kendisiyle 1, simetrik, hiç ortak dolu kutusu olmayan iki vektörde 0

## Takıldığım yerler
- İlk halde ölçütün içinde vektörleri önce toplamı 1 olacak şekilde bölüyordum. GLCM ve momentlerde sayıların büyüklüğü kaybolduğu için 84'te 51 ve 75 doğru çıkıyordu. Bölmeyi kaldırınca 55 ve 78 oldu, histogramlarda bir şey değişmedi.
- Düz renkli bir bölgede gradyan olmadığı için HOG kısmı tamamen 0 kalıyor, birleşik vektör o zaman sadece renk ve LBP'ye bakıyor.
- Denemeler aynı resimden bozarak üretildi, gerçek hayatta (başka ışık, başka açı) bu kadar iyi çıkmayabilir.
- Döndürmeyi sadece 15 derece denedim, daha büyük açılar için bir şey söyleyemem.
- `cv2.imread` yolda Türkçe harf olunca dosyayı açamıyor, `np.fromfile` + `cv2.imdecode` ile okudum.
