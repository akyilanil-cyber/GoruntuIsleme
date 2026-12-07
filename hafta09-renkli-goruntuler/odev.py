"""
Goruntu Isleme - Odev: Renkli Goruntuler
Kullanim:
    python odev.py                  -> 2,3,4,5. sorular
    python odev.py webcam           -> haftalik gorev 1
    python odev.py tabela klasor    -> haftalik gorev 2
"""
import os
import sys
import time

# logitech kamerada acilis cok yavas oluyordu (90 sn), bu ayar cozuyor
# cv2 den once yazilmasi lazim
os.environ["OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS"] = "0"

import cv2
import numpy as np

CIKTI = "cikti"
os.makedirs(CIKTI, exist_ok=True)


def boyut(yol):
    return os.path.getsize(yol) / 1024  # KB


# Soru 2: 1000x1000 renkli bmp ac, gri yap, kaydet, boyutlari karsilastir
def soru2(kaynak="yuzler.jpg"):
    img = cv2.imread(kaynak)
    img = cv2.resize(img, (1000, 1000))
    renkli_yol = os.path.join(CIKTI, "renkli_1000.bmp")
    cv2.imwrite(renkli_yol, img)

    bmp = cv2.imread(renkli_yol)
    gri = cv2.cvtColor(bmp, cv2.COLOR_BGR2GRAY)
    gri_yol = os.path.join(CIKTI, "gri_1000.bmp")
    cv2.imwrite(gri_yol, gri)

    print("[Soru 2]")
    print("  Renkli:", bmp.shape, "->", round(boyut(renkli_yol), 1), "KB")
    print("  Gri   :", gri.shape, "->", round(boyut(gri_yol), 1), "KB")
    print("  Oran  :", round(boyut(renkli_yol) / boyut(gri_yol), 2), "(3 kanal / 1 kanl)")

    cv2.imshow("Renkli", bmp)
    cv2.imshow("Gri", gri)
    cv2.waitKey(1500)
    cv2.destroyAllWindows()


# Soru 3: 8K (7680x4320) 3 kanalli resim, her pikseli 2'ye bol, sureyi olc
def soru3():
    yol = os.path.join(CIKTI, "8k.bmp")
    rastgele = np.random.randint(0, 256, (4320, 7680, 3), dtype=np.uint8)
    cv2.imwrite(yol, rastgele)

    img = cv2.imread(yol)

    t0 = time.perf_counter()
    yeni = img // 2
    t1 = time.perf_counter()
    cv2.imwrite(os.path.join(CIKTI, "8k_yarim.bmp"), yeni)

    print("[Soru 3]")
    print("  Boyut:", img.shape, "dosya:", round(boyut(yol) / 1024, 1), "MB")
    print("  Numpy ile bolme suresi:", round((t1 - t0) * 1000, 2), "ms")

    # karsilastirma icin dongu ile (sadece kucuk bir kisim, hepsi cok uzun surer
    kucuk = img[:200, :200].copy()
    t0 = time.perf_counter()
    for y in range(200):
        for x in range(200):
            for c in range(3):
                kucuk[y, x, c] = kucuk[y, x, c] // 2
    t1 = time.perf_counter()
    tahmin = (t1 - t0) * (4320 * 7680) / (200 * 200)
    print("  Dongu ile 200x200:", round(t1 - t0, 3), "s, tum 8K icin tahmini ~", round(tahmin), "s")


# Soru 4: farkli renk uzaylarina donusum
def rgb_to_hsi(bgr):
    # opencv de HSI yok, formuldn yazdim
    bgr = bgr.astype(np.float64) / 255.0
    b, g, r = bgr[..., 0], bgr[..., 1], bgr[..., 2]
    i = (r + g + b) / 3.0
    s = 1 - np.minimum(np.minimum(r, g), b) / (i + 1e-8)
    pay = 0.5 * ((r - g) + (r - b))
    payda = np.sqrt((r - g) ** 2 + (r - b) * (g - b)) + 1e-8
    teta = np.arccos(np.clip(pay / payda, -1, 1))
    h = np.where(b <= g, teta, 2 * np.pi - teta) / (2 * np.pi)
    return (np.dstack([h, s, i]) * 255).astype(np.uint8)


def soru4(kaynak="yuzler.jpg"):
    img = cv2.imread(kaynak)
    donusumler = {
        "hsv": cv2.cvtColor(img, cv2.COLOR_BGR2HSV),
        "hsi": rgb_to_hsi(img),
        "yuv": cv2.cvtColor(img, cv2.COLOR_BGR2YUV),
        "lab": cv2.cvtColor(img, cv2.COLOR_BGR2LAB),
    }
    print("[Soru 4]")
    for ad, sonuc in donusumler.items():
        yol = os.path.join(CIKTI, "yuzler_" + ad + ".bmp")
        cv2.imwrite(yol, sonuc)
        print("  kaydedildi:", yol)


# Soru 5: ten tespiti, ten olmayan yerler kirmizi
def ten_rgb(img):
    b, g, r = [img[..., i].astype(int) for i in range(3)]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    return (r > 95) & (g > 40) & (b > 20) & ((mx - mn) > 15) & \
           (np.abs(r - g) > 15) & (r > g) & (r > b)


def ten_ycbcr(img):
    ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    return cv2.inRange(ycrcb, (0, 133, 77), (255, 173, 127)) > 0


def ten_hsv(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    return cv2.inRange(hsv, (0, 30, 60), (25, 170, 255)) > 0


def kirmizi_yap(img, maske):
    sonuc = img.copy()
    sonuc[~maske] = (0, 0, 255)
    return sonuc


def soru5(kaynak="yuzler.jpg"):
    img = cv2.imread(kaynak)
    print("[Soru 5]")
    for ad, fonk in [("rgb", ten_rgb), ("ycbcr", ten_ycbcr), ("hsv", ten_hsv)]:
        maske = fonk(img)
        yol = os.path.join(CIKTI, "ten_" + ad + ".bmp")
        cv2.imwrite(yol, kirmizi_yap(img, maske))
        print("  " + ad.upper() + ": ten orani %" + str(round(maske.mean() * 100, 1)), "->", yol)


# Haftalik gorev 1: webcam, hareketli bolge (ROI) icinde ten tespiti
def kare_genislik(cap):
    return int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))


def kare_yukseklik(cap):
    return int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))


def webcam():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Kamera acilmadi")
        return
    print("Kamera acildi:", kare_genislik(cap), "x", kare_yukseklik(cap))

    # kamera acilinca ilk kareler bos/karanlik gelebiliyor, biraz bekleyip atiyoruz
    onceki = None
    for _ in range(50):
        ret, ilk = cap.read()
        if ret and ilk is not None:
            onceki = ilk
        time.sleep(0.05)
    if onceki is None:
        print("Kamera acildi ama goruntu alinamadi (baska program kullaniyor olabilir)")
        cap.release()
        return
    onceki = cv2.GaussianBlur(cv2.cvtColor(onceki, cv2.COLOR_BGR2GRAY), (21, 21), 0)
    MIN_PIKSEL = 5000  # yeterince pikesl hareket ettiyse

    # videoyu da kaydedelim, odeve koymak icin
    yazici = cv2.VideoWriter(os.path.join(CIKTI, "webcam_kayit.mp4"),
                             cv2.VideoWriter_fourcc(*"mp4v"), 20,
                             (kare_genislik(cap), kare_yukseklik(cap)))
    sayac = 0

    hata = 0
    print("Pencere acilacak. q = cikis, s = resim kaydet")
    while True:
        ret, kare = cap.read()
        if not ret:
            hata += 1
            if hata > 30:
                print("Kare okunamadi, kapatiliyor")
                break
            continue
        hata = 0
        gri = cv2.GaussianBlur(cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY), (21, 21), 0)
        fark = cv2.absdiff(onceki, gri)
        onceki = gri
        _, hareket = cv2.threshold(fark, 25, 255, cv2.THRESH_BINARY)
        hareket = cv2.dilate(hareket, None, iterations=3)

        cikis = kare.copy()
        if cv2.countNonZero(hareket) > MIN_PIKSEL:
            konturlar, _ = cv2.findContours(hareket, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            x, y, w, h = cv2.boundingRect(np.vstack(konturlar))
            roi = kare[y:y + h, x:x + w]
            ten = ten_ycbcr(roi) & ten_hsv(roi)
            boyali = roi.copy()
            boyali[ten] = (0, 255, 0)
            cikis[y:y + h, x:x + w] = cv2.addWeighted(roi, 0.4, boyali, 0.6, 0)
            cv2.rectangle(cikis, (x, y), (x + w, y + h), (255, 0, 0), 2)
        # ROI disi arka plan, dokunmuyoruz

        cv2.imshow("Webcam (q = cikis, s = resim kaydet)", cikis)
        yazici.write(cikis)
        tus = cv2.waitKey(1) & 0xFF
        if tus == ord("s"):
            sayac += 1
            cv2.imwrite(os.path.join(CIKTI, "webcam_" + str(sayac) + ".png"), cikis)
            print("kaydedildi: webcam_" + str(sayac) + ".png")
        if tus == ord("q"):
            break
    yazici.release()
    cap.release()
    cv2.destroyAllWindows()


# Haftalik gorev 2: kirmizi cemberli trafik tabelasi tespiti
def kirmizi_maske(img, uzay):
    blur = cv2.GaussianBlur(img, (5, 5), 0)
    if uzay == "rgb":
        b, g, r = [blur[..., i].astype(int) for i in range(3)]
        maske = ((r > 110) & (r > g * 1.6) & (r > b * 1.6)).astype(np.uint8) * 255
    elif uzay == "hsv":
        hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)
        # kirmizi HSV de iki uca dagiliyor (0 civari ve 180 civari)
        m1 = cv2.inRange(hsv, (0, 100, 70), (10, 255, 255))
        m2 = cv2.inRange(hsv, (170, 100, 70), (180, 255, 255))
        maske = m1 | m2
    else:
        # Lab de a kanali yesil-kirmizi ekseni, kirmizida yuksek cikiyor
        lab = cv2.cvtColor(blur, cv2.COLOR_BGR2LAB)
        maske = cv2.inRange(lab, (0, 155, 135), (255, 255, 255))
    return cv2.morphologyEx(maske, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))


def tabela_bul(img, uzay="hsv"):
    kirmizi = kirmizi_maske(img, uzay)

    h, w = img.shape[:2]
    daireler = cv2.HoughCircles(kirmizi, cv2.HOUGH_GRADIENT, dp=1.2, minDist=h // 4,
                                param1=100, param2=25,
                                minRadius=int(min(h, w) * 0.05),
                                maxRadius=int(min(h, w) * 0.6))
    bulunan = []
    if daireler is not None:
        for x, y, r in np.round(daireler[0]).astype(int):
            # cemberin uzerinde yetrince kirmizi var mi
            halka = np.zeros((h, w), np.uint8)
            cv2.circle(halka, (x, y), r, 255, max(2, int(r * 0.17)))
            oran = cv2.countNonZero(cv2.bitwise_and(kirmizi, halka)) / (cv2.countNonZero(halka) + 1)
            if oran > 0.2:
                bulunan.append((x, y, r))
    return bulunan


def tabela(klasor):
    uzantilar = (".jpg", ".jpeg", ".png", ".bmp", ".ppm")
    dosyalar = []
    for kok, _, adlar in os.walk(klasor):
        dosyalar += [os.path.join(kok, a) for a in adlar if a.lower().endswith(uzantilar)]
    print("[Tabela]", len(dosyalar), "resim bulundu.")

    # her renk uzayi icin ayri ayri calistirip sonuclari karsilastiriyoruz
    for uzay in ["rgb", "hsv", "lab"]:
        bulundu = 0
        t0 = time.perf_counter()
        for i, d in enumerate(dosyalar):
            img = cv2.imread(d)
            if img is None:
                continue
            sonuc = tabela_bul(img, uzay)
            if sonuc:
                bulundu += 1
                if uzay == "hsv" and bulundu <= 50:  # hepsini kaydetmiyelim
                    for x, y, r in sonuc:
                        cv2.circle(img, (x, y), r, (0, 255, 0), 2)
                    cv2.imwrite(os.path.join(CIKTI, "tabela_" + str(i) + ".png"), img)
        sure = time.perf_counter() - t0
        print("  " + uzay.upper() + ": kirmizi cemberli bulunan", bulundu, "/", len(dosyalar),
              "- sure:", round(sure, 1), "s")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "webcam":
        webcam()
    elif len(sys.argv) > 2 and sys.argv[1] == "tabela":
        tabela(sys.argv[2])
    else:
        soru2()
        soru3()
        soru4()
        soru5()

