"""
Anil Akyil - goruntu isleme dersi
Resimden bir bolge (ROI) kesip o bolgeyi sayi dizisine (oznitelik vektoru) ceviriyorum,
sonra iki vektorun ne kadar yakin oldugunu kendi olcutumle hesapliyorum.

Kullanim (bu klasorun icinden):
    python anil_bolge_vektoru.py
        -> butun deneyler, sonuclar cikti klasorune yazilir
    python anil_bolge_vektoru.py karsilastir resim1 x y w h resim2 x y w h
        -> istedigin iki bolgeyi karsilastirir
"""
import os
import sys
import json
import time
import cv2
import numpy as np

VERI = "veri"
CIKTI = "cikti"

# sectigim bolgeler: (ad, resim, x, y, genislik, yukseklik)
BOLGELER = [
    ("portakal",    "fruits.jpg",   135, 150, 96, 96),
    ("kivi",        "fruits.jpg",     5, 320, 96, 96),
    ("limon",       "fruits.jpg",   390, 310, 96, 96),
    ("lahana",      "fruits.jpg",   340,  10, 96, 96),
    ("misket_limon", "fruits.jpg",  370, 150, 96, 96),
    ("maymun_gozu", "baboon.jpg",   128,  15, 96, 96),
    ("maymun_burnu", "baboon.jpg",  195, 345, 96, 96),
    ("mavi_yanak",  "baboon.jpg",   122, 150, 96, 96),
    ("tuy",         "baboon.jpg",     8,  60, 96, 96),
    ("bina_cephe",  "building.jpg", 300, 120, 96, 96),
    ("cim",         "building.jpg", 100, 488, 96, 96),
    ("agac",        "building.jpg",  80, 370, 96, 96),
]

# tsukuba: ayni nesne iki farkli kameradan (soldaki x, sagdaki x, y, w, h)
STEREO_SOL = "scene1.row3.col1.ppm"
STEREO_SAG = "scene1.row3.col5.ppm"
STEREO = [
    ("abajur",   228, 172, 100, 64, 64),
    ("bust",     146, 104, 140, 56, 56),
    ("kutu",     292, 261, 108, 48, 64),
    ("kitaplar",  30,  10,  52, 64, 48),
    ("kamera",   116,  92,  56, 56, 48),
    ("kagit",    316, 296,  30, 56, 64),
]

BOZMALAR = ["parlaklik", "kontrast", "gurultu", "bulanik", "kaydirma", "dondurme", "olcek"]


# ---------------------------------------------------------------- dosya islemleri
def oku(yol):
    # cv2.imread yolda Turkce harf olunca acamiyor, o yuzden boyle okuyorum
    if not os.path.isfile(yol) or os.path.getsize(yol) == 0:
        print("dosya yok ya da bos:", yol)
        sys.exit(1)
    img = cv2.imdecode(np.fromfile(yol, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        print("okunamadi:", yol)
        sys.exit(1)
    return img


def yaz(ad, img):
    uzanti = os.path.splitext(ad)[1]
    cv2.imencode(uzanti, img)[1].tofile(os.path.join(CIKTI, ad))


def roi_kes(img, x, y, w, h):
    if x < 0 or y < 0 or w < 8 or h < 8 or x + w > img.shape[1] or y + h > img.shape[0]:
        print("bolge resmin disina tasiyor veya cok kucuk:", x, y, w, h)
        sys.exit(1)
    return img[y:y + h, x:x + w].copy()


def gri64(roi):
    # doku ve kenar ozniteliklerinde her bolgeyi 64x64 gri yapiyorum ki vektor boyu sabit olsun
    gri = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    return cv2.resize(gri, (64, 64), interpolation=cv2.INTER_AREA)


# ---------------------------------------------------------------- 1) renk histogrami
def kanal_histogrami(kanal, kutu_sayisi, ust_sinir):
    # her pikselin hangi kutuya dustugunu bulup sayiyorum
    kutu = (kanal.astype(np.int64).ravel() * kutu_sayisi) // ust_sinir
    return np.bincount(kutu, minlength=kutu_sayisi).astype(np.float64)


def renk_vektoru(roi, uzay="hsv"):
    if uzay == "hsv":
        img = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        sinirlar = (180, 256, 256)  # OpenCV'de H 0-179 arasi
    else:
        img = roi
        sinirlar = (256, 256, 256)
    parcalar = [kanal_histogrami(img[:, :, k], 16, sinirlar[k]) for k in range(3)]
    v = np.concatenate(parcalar)  # 3 x 16 = 48 sayi
    return v / v.sum()


# ---------------------------------------------------------------- 2a) LBP
# sol ustten baslayip saat yonunde 8 komsu (satir, sutun)
KOMSULAR = [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)]


def lbp_resmi(gri):
    g = gri.astype(np.float64)
    merkez = g[1:-1, 1:-1]
    kod = np.zeros(merkez.shape, np.int64)
    h, w = g.shape
    for bit, (ds, dk) in enumerate(KOMSULAR):
        komsu = g[1 + ds:h - 1 + ds, 1 + dk:w - 1 + dk]
        kod += (komsu >= merkez).astype(np.int64) << bit
    return kod.astype(np.uint8)


def lbp_vektoru(roi):
    kod = lbp_resmi(gri64(roi))
    v = np.bincount(kod.ravel(), minlength=256).astype(np.float64)  # 256 sayi
    return v / v.sum()


# ---------------------------------------------------------------- 2b) HOG
def gradyan(gri):
    g = gri.astype(np.float64)
    gx = np.zeros_like(g)
    gy = np.zeros_like(g)
    p = np.pad(g, 1, mode="edge")
    gx[:] = p[1:-1, 2:] - p[1:-1, :-2]
    gy[:] = p[2:, 1:-1] - p[:-2, 1:-1]
    buyukluk = np.sqrt(gx ** 2 + gy ** 2)
    aci = np.degrees(np.arctan2(gy, gx)) % 180.0  # isaretsiz aci, 0-180
    return buyukluk, aci


def hucre_histogramlari(gri, hucre=8, kutu=9):
    buyukluk, aci = gradyan(gri)
    # kutu merkezleri 10, 30, ..., 170 derece. Her piksel oyunu en yakin iki kutuya
    # paylastiriyor, hangisine daha yakinsa o daha cok aliyor.
    konum = aci / (180.0 / kutu) - 0.5
    alt = np.floor(konum).astype(np.int64)
    oran = konum - alt
    ns, nk = gri.shape[0] // hucre, gri.shape[1] // hucre
    H = np.zeros((ns, nk, kutu))
    satir, sutun = np.indices(gri.shape)
    cs, ck = satir // hucre, sutun // hucre
    np.add.at(H, (cs, ck, alt % kutu), buyukluk * (1 - oran))
    np.add.at(H, (cs, ck, (alt + 1) % kutu), buyukluk * oran)
    return H


def hog_vektoru(roi):
    H = hucre_histogramlari(gri64(roi))  # 8x8 hucre, her birinde 9 kutu
    parcalar = []
    for i in range(H.shape[0] - 1):
        for j in range(H.shape[1] - 1):
            blok = H[i:i + 2, j:j + 2].ravel()  # 2x2 hucre = 36 sayi
            blok = blok / np.sqrt(np.sum(blok ** 2) + 1e-6)
            blok = np.minimum(blok, 0.2)  # L2-Hys
            blok = blok / np.sqrt(np.sum(blok ** 2) + 1e-6)
            parcalar.append(blok)
    return np.concatenate(parcalar)  # 7 x 7 x 36 = 1764 sayi


# ---------------------------------------------------------------- 2c) diger oznitelikler
def glcm_vektoru(roi):
    """Gri seviye es olusum matrisi: 4 yon x (kontrast, enerji, homojenlik, korelasyon)"""
    L = 16
    g = (gri64(roi) // (256 // L)).astype(np.int64)
    n = g.shape[0]
    ozellikler = []
    for ds, dk in [(0, 1), (-1, 1), (-1, 0), (-1, -1)]:  # 0, 45, 90, 135 derece
        a = g[max(0, -ds):n - max(0, ds), max(0, -dk):n - max(0, dk)]
        b = g[max(0, ds):n - max(0, -ds), max(0, dk):n - max(0, -dk)]
        P = np.zeros((L, L))
        np.add.at(P, (a.ravel(), b.ravel()), 1)
        P = P + P.T
        P /= P.sum()
        i, j = np.indices(P.shape)
        ort = np.sum(i * P)
        var = np.sum((i - ort) ** 2 * P)
        korelasyon = np.sum((i - ort) * (j - ort) * P) / var if var > 0 else 1.0
        ozellikler += [np.sum(P * (i - j) ** 2) / (L - 1) ** 2,  # kontrast (0-1)
                       np.sum(P ** 2),                            # enerji
                       np.sum(P / (1 + np.abs(i - j))),           # homojenlik
                       (korelasyon + 1) / 2]                      # korelasyon (0-1)
    return np.array(ozellikler)  # 16 sayi


def moment_vektoru(roi):
    # her renk kanali icin ortalama, standart sapma, carpiklik
    pikseller = roi.reshape(-1, 3).astype(np.float64)
    ort = pikseller.mean(axis=0)
    std = pikseller.std(axis=0)
    carpiklik = np.cbrt(np.mean((pikseller - ort) ** 3, axis=0))
    return np.concatenate([ort, std, carpiklik]) / 255.0  # 9 sayi


SIFT = cv2.SIFT_create()


def sift_vektoru(roi):
    # anahtar nokta aramiyorum, bolgenin ortasina tek nokta koyup tarifini aliyorum
    nokta = cv2.KeyPoint(32.0, 32.0, 10.0, 0.0)
    _, tarif = SIFT.compute(gri64(roi), [nokta])
    v = tarif[0].astype(np.float64)  # 128 sayi
    toplam = v.sum()
    return v / toplam if toplam > 0 else v


def birlesik_vektor(roi):
    # renk + doku + kenar yan yana, her parcanin toplami 1/3. Boylece toplami cok buyuk olan HOG
    # benim olcutumde ve Manhattan'da digerlerini ezmiyor. Oklid ve kosinuste yine renk agir basiyor.
    parcalar = [renk_vektoru(roi, "hsv"), lbp_vektoru(roi), hog_vektoru(roi)]
    return np.concatenate([p / p.sum() / 3 if p.sum() > 0 else p for p in parcalar])


OZNITELIKLER = {
    "renk_bgr": lambda r: renk_vektoru(r, "bgr"),
    "renk_hsv": lambda r: renk_vektoru(r, "hsv"),
    "lbp": lbp_vektoru,
    "hog": hog_vektoru,
    "glcm": glcm_vektoru,
    "moment": moment_vektoru,
    "sift": sift_vektoru,
    "birlesik": birlesik_vektor,
}
# kesisim olcusu sadece histogram gibi (eksi degeri olmayan dagilim) vektorlerde anlamli
HISTOGRAM_GIBI = ["renk_bgr", "renk_hsv", "lbp", "hog", "sift", "birlesik"]


# ---------------------------------------------------------------- 3) yakinlik olcutu
def l1(v):
    t = np.sum(np.abs(v))
    return v / t if t > 0 else v


def yakinlik(a, b):
    """Benim olcutum. 1 = ayni. Histogramlarda hic ortak dolu kutu yoksa 0 cikiyor.
    yakinlik = 1 - toplam( (a-b)^2 / (|a|+|b|) ) / toplam( |a|+|b| )
    Her terim en fazla |a|+|b| olabildigi icin sonuc hep 0 ile 1 arasinda kaliyor."""
    payda = np.abs(a) + np.abs(b)
    dolu = payda > 0  # ikisi de 0 olan elemani atliyorum (0/0 olmasin)
    if not np.any(dolu):
        return 1.0
    return 1.0 - np.sum((a[dolu] - b[dolu]) ** 2 / payda[dolu]) / np.sum(payda)


# karsilastirmak icin diger uzakliklar (hepsinde kucuk olan daha yakin)
def oklid(a, b):
    return np.sqrt(np.sum((a - b) ** 2))


def manhattan(a, b):
    return np.sum(np.abs(a - b))


def kosinus(a, b):
    boy = np.sqrt(np.sum(a ** 2)) * np.sqrt(np.sum(b ** 2))
    return 1.0 - np.sum(a * b) / boy if boy > 0 else 1.0


def kesisim(a, b):
    return 1.0 - np.sum(np.minimum(l1(a), l1(b)))


def benim_uzaklik(a, b):
    return 1.0 - yakinlik(a, b)


UZAKLIKLAR = {"benim": benim_uzaklik, "oklid": oklid, "manhattan": manhattan,
              "kosinus": kosinus, "kesisim": kesisim}


# ---------------------------------------------------------------- bolgeyi bozma
def bozulmus_roi(img, x, y, w, h, tur):
    merkez = (x + w / 2.0, y + h / 2.0)
    boyut = (img.shape[1], img.shape[0])
    if tur == "kaydirma":
        return roi_kes(img, x + 12, y + 12, w, h)
    if tur in ("dondurme", "olcek"):
        aci, olcek = (15, 1.0) if tur == "dondurme" else (0, 1.2)
        M = cv2.getRotationMatrix2D(merkez, aci, olcek)
        donmus = cv2.warpAffine(img, M, boyut, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return roi_kes(donmus, x, y, w, h)
    if tur == "bulanik":
        return roi_kes(cv2.GaussianBlur(img, (5, 5), 1.5), x, y, w, h)
    roi = roi_kes(img, x, y, w, h).astype(np.float64)
    if tur == "parlaklik":
        roi = roi + 40
    elif tur == "kontrast":
        ort = roi.mean()
        roi = (roi - ort) * 0.7 + ort
    elif tur == "gurultu":
        roi = roi + np.random.default_rng(7).normal(0, 12, roi.shape)
    return np.clip(np.round(roi), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- cizimler
def yazi(img, metin, x, y, boyut=0.5, renk=(0, 0, 0)):
    cv2.putText(img, metin, (x, y), cv2.FONT_HERSHEY_SIMPLEX, boyut, renk, 1, cv2.LINE_AA)


def cubuk_grafik(v, baslik, gen=520, yuk=200, renkler=None):
    tuval = np.full((yuk, gen, 3), 255, np.uint8)
    yazi(tuval, baslik, 8, 18)
    tepe = v.max() if v.max() > 0 else 1
    adim = (gen - 20) / len(v)
    for i, d in enumerate(v):
        x0 = int(10 + i * adim)
        x1 = max(x0 + 1, int(10 + (i + 1) * adim) - 1)
        boy = int((yuk - 40) * d / tepe)
        renk = renkler[i] if renkler else (90, 90, 90)
        cv2.rectangle(tuval, (x0, yuk - 10 - boy), (x1, yuk - 10), renk, -1)
    cv2.line(tuval, (10, yuk - 9), (gen - 10, yuk - 9), (0, 0, 0), 1)
    return tuval


def hog_cizimi(gri, olcek=4):
    H = hucre_histogramlari(gri)
    tuval = np.zeros((gri.shape[0] * olcek, gri.shape[1] * olcek), np.uint8)
    tepe = H.max() if H.max() > 0 else 1
    boy = 8 * olcek / 2 - 1
    for i in range(H.shape[0]):
        for j in range(H.shape[1]):
            cx, cy = (j + 0.5) * 8 * olcek, (i + 0.5) * 8 * olcek
            for k in range(9):
                # cizgiyi gradyana dik ciziyorum, boylece kenarin yonunde oluyor
                t = np.radians(k * 20 + 10 + 90)
                guc = np.sqrt(H[i, j, k] / tepe)  # karekok aliyorum ki zayif yonler de gorunsun
                r = boy * guc
                if r >= 2:
                    p0 = (int(cx - r * np.cos(t)), int(cy - r * np.sin(t)))
                    p1 = (int(cx + r * np.cos(t)), int(cy + r * np.sin(t)))
                    cv2.line(tuval, p0, p1, int(80 + 175 * guc), 1, cv2.LINE_AA)
    return cv2.cvtColor(tuval, cv2.COLOR_GRAY2BGR)


def hog_haritasi(v, gen):
    # 1764 cubuk yan yana sigmiyor, ust uste biniyor. O yuzden tablo gibi ciziyorum:
    # her sutun bir blok (49 tane), her satir o bloktaki 36 sayidan biri
    M = v.reshape(49, 36).T
    g = 255 - (M / (M.max() if M.max() > 0 else 1) * 255).astype(np.uint8)
    g = cv2.resize(g, (49 * 16, 36 * 5), interpolation=cv2.INTER_NEAREST)
    tuval = np.full((g.shape[0] + 30, gen, 3), 255, np.uint8)
    yazi(tuval, "HOG vektoru: 1764 (sutun: 49 blok, satir: bloktaki 36 sayi, koyu = buyuk)", 8, 18)
    tuval[26:26 + g.shape[0], 2:2 + g.shape[1]] = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
    return tuval


def yan_yana(resimler, bosluk=10):
    yuk = max(r.shape[0] for r in resimler)
    parcalar = []
    for r in resimler:
        alt = np.full((yuk - r.shape[0], r.shape[1], 3), 255, np.uint8)
        parcalar += [np.vstack([r, alt]), np.full((yuk, bosluk, 3), 255, np.uint8)]
    return np.hstack(parcalar[:-1])


def alt_alta(resimler, bosluk=10):
    gen = max(r.shape[1] for r in resimler)
    parcalar = []
    for r in resimler:
        sag = np.full((r.shape[0], gen - r.shape[1], 3), 255, np.uint8)
        parcalar += [np.hstack([r, sag]), np.full((bosluk, gen, 3), 255, np.uint8)]
    return np.vstack(parcalar[:-1])


def kutu_ciz(img, x, y, w, h, ad):
    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 255), 2)
    (tw, th), _ = cv2.getTextSize(ad, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
    cv2.rectangle(img, (x, y), (x + tw + 4, y + th + 6), (0, 0, 0), -1)
    yazi(img, ad, x + 2, y + th + 2, 0.45, (0, 255, 255))


def secilen_bolgeleri_ciz(resimler):
    tuvaller = []
    for dosya in ["fruits.jpg", "baboon.jpg", "building.jpg"]:
        img = resimler[dosya].copy()
        for ad, d, x, y, w, h in BOLGELER:
            if d == dosya:
                kutu_ciz(img, x, y, w, h, ad)
        tuvaller.append(img)
    yaz("roi_secimi.jpg", yan_yana(tuvaller))
    sol, sag = resimler[STEREO_SOL].copy(), resimler[STEREO_SAG].copy()
    for ad, xl, xr, y, w, h in STEREO:
        kutu_ciz(sol, xl, y, w, h, ad)
        kutu_ciz(sag, xr, y, w, h, ad)
    cift = yan_yana([sol, sag])
    yaz("roi_stereo.png", cv2.resize(cift, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))


def vektor_resmi(roi, ad):
    buyuk = cv2.resize(roi, (256, 256), interpolation=cv2.INTER_NEAREST)
    gri = gri64(roi)
    lbp = cv2.cvtColor(cv2.resize(lbp_resmi(gri), (256, 256), interpolation=cv2.INTER_NEAREST),
                       cv2.COLOR_GRAY2BGR)
    ust = yan_yana([buyuk, lbp, hog_cizimi(gri)])
    # hsv histogramini kanallara gore renklendiriyorum: H renkli, S mor, V gri
    renkler = []
    for i in range(16):
        h = np.uint8([[[int((i + 0.5) * 180 / 16), 230, 230]]])
        renkler.append(tuple(int(c) for c in cv2.cvtColor(h, cv2.COLOR_HSV2BGR)[0, 0]))
    renkler += [(160, 60, 140)] * 16 + [(90, 90, 90)] * 16
    gen = ust.shape[1]
    grafikler = [
        cubuk_grafik(renk_vektoru(roi, "hsv"), "renk (HSV) vektoru: 16 H + 16 S + 16 V = 48", gen, renkler=renkler),
        cubuk_grafik(lbp_vektoru(roi), "LBP histogrami: 256", gen),
        hog_haritasi(hog_vektoru(roi), gen),
        cubuk_grafik(sift_vektoru(roi), "SIFT tarifi: 128", gen),
    ]
    baslik = np.full((30, gen, 3), 255, np.uint8)
    yazi(baslik, "%s  |  bolge  -  LBP resmi  -  HOG yonleri" % ad, 8, 20, 0.6)
    yaz("vektorler_%s.png" % ad, alt_alta([baslik, ust] + grafikler))


def matris_resmi(M, adlar, dosya, baslik):
    n, k = len(adlar), 56
    sol, ust = 130, 150
    tuval = np.full((ust + n * k + 10, sol + n * k + 10, 3), 255, np.uint8)
    yazi(tuval, baslik, 8, 20, 0.55)
    yazi(tuval, "satir: dondurulmus bolge / sutun: asil bolge", 8, 42, 0.45)
    alt, ustd = M.min(), M.max()
    for j, ad in enumerate(adlar):
        sutun = np.full((k, ust - 55, 3), 255, np.uint8)
        yazi(sutun, ad, 2, k // 2 + 4, 0.42)
        sutun = cv2.rotate(sutun, cv2.ROTATE_90_COUNTERCLOCKWISE)
        tuval[55:ust, sol + j * k:sol + (j + 1) * k] = sutun
    for i, ad in enumerate(adlar):
        yazi(tuval, ad, 8, ust + i * k + k // 2 + 4, 0.42)
        for j in range(n):
            t = (M[i, j] - alt) / (ustd - alt)
            renk = cv2.applyColorMap(np.uint8([[int(t * 255)]]), cv2.COLORMAP_VIRIDIS)[0, 0]
            p0 = (sol + j * k, ust + i * k)
            p1 = (p0[0] + k - 1, p0[1] + k - 1)
            cv2.rectangle(tuval, p0, p1, tuple(int(c) for c in renk), -1)
            yazi(tuval, "%.2f" % M[i, j], p0[0] + 10, p0[1] + k // 2 + 4, 0.42,
                 (0, 0, 0) if t > 0.6 else (255, 255, 255))
        en = int(np.argmax(M[i]))
        cv2.rectangle(tuval, (sol + en * k + 1, ust + i * k + 1),
                      (sol + (en + 1) * k - 2, ust + (i + 1) * k - 2),
                      (0, 255, 0) if en == i else (0, 0, 255), 3)
    yaz(dosya, tuval)


# ---------------------------------------------------------------- kontroller
def lbp_dongu(gri):
    # ayni isin yavas ama duz hali, sadece kontrol icin
    h, w = gri.shape
    kod = np.zeros((h - 2, w - 2), np.uint8)
    for s in range(1, h - 1):
        for k in range(1, w - 1):
            toplam = 0
            for bit, (ds, dk) in enumerate(KOMSULAR):
                if gri[s + ds, k + dk] >= gri[s, k]:
                    toplam += 2 ** bit
            kod[s - 1, k - 1] = toplam
    return kod


def hucre_dongu(gri):
    h, w = gri.shape
    g = gri.astype(float)
    H = np.zeros((h // 8, w // 8, 9))
    for s in range(h):
        for k in range(w):
            gx = g[s, min(k + 1, w - 1)] - g[s, max(k - 1, 0)]
            gy = g[min(s + 1, h - 1), k] - g[max(s - 1, 0), k]
            m = (gx * gx + gy * gy) ** 0.5
            aci = np.degrees(np.arctan2(gy, gx)) % 180
            for b in range(9):
                fark = abs(aci - (b * 20 + 10))
                fark = min(fark, 180 - fark)  # 0 ve 180 ayni yon
                if fark < 20:
                    H[s // 8, k // 8, b] += m * (1 - fark / 20)
    return H


def glcm_dongu(gri):
    g = gri.astype(int) // 16
    n = g.shape[0]
    sonuc = []
    for ds, dk in [(0, 1), (-1, 1), (-1, 0), (-1, -1)]:
        P = np.zeros((16, 16))
        for s in range(n):
            for k in range(n):
                if 0 <= s + ds < n and 0 <= k + dk < n:
                    P[g[s, k], g[s + ds, k + dk]] += 1
                    P[g[s + ds, k + dk], g[s, k]] += 1
        P /= P.sum()
        ciftler = [(i, j, P[i, j]) for i in range(16) for j in range(16)]
        ort = sum(i * p for i, j, p in ciftler)
        var = sum((i - ort) ** 2 * p for i, j, p in ciftler)
        kor = sum((i - ort) * (j - ort) * p for i, j, p in ciftler) / var if var > 0 else 1.0
        sonuc += [sum(p * (i - j) ** 2 for i, j, p in ciftler) / 225,
                  sum(p * p for i, j, p in ciftler),
                  sum(p / (1 + abs(i - j)) for i, j, p in ciftler),
                  (kor + 1) / 2]
    return np.array(sonuc)


def moment_dongu(roi):
    ortlar, stdler, carpikliklar = [], [], []
    for c in range(3):
        degerler = [float(d) for d in roi[:, :, c].ravel()]
        n = len(degerler)
        ort = sum(degerler) / n
        ortlar.append(ort)
        stdler.append((sum((d - ort) ** 2 for d in degerler) / n) ** 0.5)
        ucuncu = sum((d - ort) ** 3 for d in degerler) / n
        carpikliklar.append(np.sign(ucuncu) * abs(ucuncu) ** (1 / 3))
    return np.array(ortlar + stdler + carpikliklar) / 255.0


def kontroller(roi1, roi2, log):
    log("")
    log("== kontroller ==")
    s = {}
    # renk histogrami: cv2.calcHist ile ayni mi
    hsv = cv2.cvtColor(roi1, cv2.COLOR_BGR2HSV)
    fark = 0
    for k, ust in enumerate((180, 256, 256)):
        hazir = cv2.calcHist([hsv], [k], None, [16], [0, ust]).ravel()
        fark = max(fark, np.abs(hazir - kanal_histogrami(hsv[:, :, k], 16, ust)).max())
    s["renk_calcHist_farki"] = float(fark)
    gri = gri64(roi1)
    s["lbp_dongu_farkli_piksel"] = int(np.sum(lbp_dongu(gri) != lbp_resmi(gri)))
    s["hog_dongu_en_buyuk_fark"] = float(np.abs(hucre_dongu(gri) - hucre_histogramlari(gri)).max())
    s["glcm_dongu_en_buyuk_fark"] = float(np.abs(glcm_dongu(gri) - glcm_vektoru(roi1)).max())
    s["moment_dongu_en_buyuk_fark"] = float(np.abs(moment_dongu(roi1) - moment_vektoru(roi1)).max())
    # 3x3'luk elle hesapladigim ornek
    ornek = np.array([[6, 5, 2], [7, 6, 1], [9, 8, 7]], np.uint8)
    s["lbp_elle_ornek"] = int(lbp_resmi(ornek)[0, 0])  # elle: 1+16+32+64+128 = 241
    # HOG: yatay kenarda butun oy 90 derece kutusuna (4. indis) gitmeli
    yatay = np.zeros((64, 64), np.uint8)
    yatay[32:] = 200
    H = hucre_histogramlari(yatay).sum(axis=(0, 1))
    s["hog_yatay_kenar_90_derece_orani"] = float(H[4] / H.sum())
    dikey = yatay.T
    H = hucre_histogramlari(dikey).sum(axis=(0, 1))
    s["hog_dikey_kenar_10_ve_170_orani"] = [float(H[0] / H.sum()), float(H[8] / H.sum())]
    # uzakliklar: OpenCV'deki karsiliklari ile
    a, b = renk_vektoru(roi1), renk_vektoru(roi2)
    fa, fb = a.astype(np.float32), b.astype(np.float32)
    s["oklid_cv2_farki"] = float(abs(oklid(a, b) - cv2.norm(a, b, cv2.NORM_L2)))
    s["manhattan_cv2_farki"] = float(abs(manhattan(a, b) - cv2.norm(a, b, cv2.NORM_L1)))
    # OpenCV'nin CHISQR_ALT'i 2*toplam((a-b)^2/(a+b)). Histogramlarin toplami 1 oldugunda
    # benim uzakligim bunun dortte biri ediyor
    s["benim_cv2_chisqr_alt_farki"] = float(abs(benim_uzaklik(a, b) - cv2.compareHist(fa, fb, cv2.HISTCMP_CHISQR_ALT) / 4))
    s["kesisim_cv2_farki"] = float(abs((1 - kesisim(a, b)) - cv2.compareHist(fa, fb, cv2.HISTCMP_INTERSECT)))
    # olcut ozellikleri
    s["yakinlik_elle_ornek"] = round(float(yakinlik(np.array([0.5, 0.3, 0.2]), np.array([0.4, 0.4, 0.2]))), 3)
    s["yakinlik_kendisiyle"] = float(yakinlik(a, a))
    s["yakinlik_simetri_farki"] = float(abs(yakinlik(a, b) - yakinlik(b, a)))
    s["yakinlik_hic_ortak_yok"] = float(yakinlik(np.array([1.0, 0.0]), np.array([0.0, 1.0])))
    for ad, deger in s.items():
        log("  %-34s %s" % (ad, deger))
    return s


# ---------------------------------------------------------------- deneyler
def en_yakin_dogru(sorgular, galeri, uzaklik):
    dogru = 0
    for i, q in enumerate(sorgular):
        d = [uzaklik(q, g) for g in galeri]
        dogru += int(np.argmin(d) == i)
    return dogru


def ek_olcumler(resimler, adlar, roiler, V, Q, QV, log):
    # yazida gecen diger sayilar da koddan ciksin diye
    log("")
    log("== ek olcumler ==")
    s = {}
    # tek esik neden olmuyor: 5 saga 5 asagi kaydirilmis portakal ile alakasiz cim bolgesi
    _, d, x, y, w, h = BOLGELER[adlar.index("portakal")]
    portakal = roiler[adlar.index("portakal")]
    digerleri = {"kaymis": roi_kes(resimler[d], x + 5, y + 5, w, h), "cim": roiler[adlar.index("cim")]}
    for ad, roi in digerleri.items():
        for oz in ("hog", "renk_hsv"):
            f = OZNITELIKLER[oz]
            s["%s_%s" % (ad, oz)] = round(float(yakinlik(f(portakal), f(roi))), 3)
        log("  portakal - %-6s  hog %.3f   renk_hsv %.3f" % (ad, s[ad + "_hog"], s[ad + "_renk_hsv"]))

    # ilk halim: olcutun icinde once toplami 1 yapiyordum
    def normalize_ederek(a, b):
        return 1.0 - yakinlik(l1(a), l1(b))

    for oz in ("glcm", "moment"):
        s["normalize_" + oz] = sum(en_yakin_dogru(QV[oz][t], V[oz], normalize_ederek) for t in BOZMALAR)
        log("  once normalize edince %s: %d dogru" % (oz, s["normalize_" + oz]))

    # birlesik vektorde oklid uzakliginin karesi hangi parcadan geliyor (renk 48, LBP 256, HOG 1764)
    paylar = []
    for i, a in enumerate(V["birlesik"]):
        for b in V["birlesik"][i + 1:]:
            kare = (a - b) ** 2
            paylar.append([p.sum() / kare.sum() for p in (kare[:48], kare[48:304], kare[304:])])
    s["oklid_paylari"] = [round(float(p), 1) for p in 100 * np.mean(paylar, axis=0)]
    log("  birlesikte oklid karesinin payi (renk, lbp, hog) %%: %s" % s["oklid_paylari"])

    # parlaklik +40 bina cephesinde pikselleri 255'te kirpiyor
    i = adlar.index("bina_cephe")
    s["bina_255_yuzde"] = int(round(100 * float(np.mean(gri64(Q["parlaklik"][i]) == 255))))
    s["bina_lbp_yakinlik"] = round(float(yakinlik(QV["lbp"]["parlaklik"][i], V["lbp"][i])), 3)
    log("  bina cephesi +40: gri piksellerin %%%d kadari 255, LBP yakinligi %.3f"
        % (s["bina_255_yuzde"], s["bina_lbp_yakinlik"]))
    return s


def deneyler():
    os.makedirs(os.path.join(CIKTI, "vektorler"), exist_ok=True)
    satirlar = []

    def log(metin):
        print(metin)
        satirlar.append(metin)

    dosyalar = sorted({b[1] for b in BOLGELER}) + [STEREO_SOL, STEREO_SAG]
    resimler = {d: oku(os.path.join(VERI, d)) for d in dosyalar}
    adlar = [b[0] for b in BOLGELER]
    roiler = [roi_kes(resimler[d], x, y, w, h) for _, d, x, y, w, h in BOLGELER]
    secilen_bolgeleri_ciz(resimler)
    for ad in ["portakal", "bina_cephe"]:
        vektor_resmi(roiler[adlar.index(ad)], ad)

    sonuc = {"bolge_sayisi": len(BOLGELER)}

    # 1 ve 2: vektorleri cikar, dosyaya yaz, sureyi olc
    log("== oznitelik vektorleri (12 bolge) ==")
    V = {}
    sonuc["vektor"] = {}
    for oz, f in OZNITELIKLER.items():
        V[oz] = [f(r) for r in roiler]
        with open(os.path.join(CIKTI, "vektorler", oz + ".csv"), "w", encoding="utf-8") as dosya:
            for ad, v in zip(adlar, V[oz]):
                dosya.write(ad + "," + ",".join("%.6f" % x for x in v) + "\n")
        t0 = time.perf_counter()
        for _ in range(100):
            f(roiler[0])
        ms = (time.perf_counter() - t0) * 1000 / 100
        sonuc["vektor"][oz] = {"boy": int(V[oz][0].size), "sure_ms": round(ms, 3)}
        log("  %-9s boy %5d   ortalama sure %.3f ms (100 tekrar)   portakal ilk 5: %s"
            % (oz, V[oz][0].size, ms, np.round(V[oz][0][:5], 3).tolist()))

    # 3: olcut denemesi - bozulmus bolge kendi aslini bulabiliyor mu
    Q = {t: [bozulmus_roi(resimler[d], x, y, w, h, t) for _, d, x, y, w, h in BOLGELER] for t in BOZMALAR}
    QV = {oz: {t: [f(r) for r in Q[t]] for t in BOZMALAR} for oz, f in OZNITELIKLER.items()}
    ornek = roiler[adlar.index("portakal")]
    yaz("bozmalar.png", yan_yana([cv2.resize(r, (144, 144)) for r in [ornek] + [Q[t][0] for t in BOZMALAR]]))

    toplam = len(BOLGELER) * len(BOZMALAR)
    log("")
    log("== bozulmus bolge kendi aslini en yakin buluyor mu (%d sorgu) ==" % toplam)
    log("  %-9s %s" % ("", "".join("%11s" % u for u in UZAKLIKLAR)))
    sonuc["olcut_dogru"] = {}
    for oz in OZNITELIKLER:
        sonuc["olcut_dogru"][oz] = {}
        hucreler = []
        for u, f in UZAKLIKLAR.items():
            if u == "kesisim" and oz not in HISTOGRAM_GIBI:
                hucreler.append("%11s" % "-")
                continue
            n = sum(en_yakin_dogru(QV[oz][t], V[oz], f) for t in BOZMALAR)
            sonuc["olcut_dogru"][oz][u] = n
            hucreler.append("%11d" % n)
        log("  %-9s %s" % (oz, "".join(hucreler)))

    log("")
    log("== benim olcutumle bozma turune gore dogru sayisi (12 uzerinden) ==")
    log("  %-9s %s" % ("", "".join("%11s" % t for t in BOZMALAR)))
    sonuc["bozma_turu"] = {}
    for oz in OZNITELIKLER:
        sonuc["bozma_turu"][oz] = {t: en_yakin_dogru(QV[oz][t], V[oz], benim_uzaklik) for t in BOZMALAR}
        log("  %-9s %s" % (oz, "".join("%11d" % sonuc["bozma_turu"][oz][t] for t in BOZMALAR)))

    log("")
    log("== benim olcutum: ayni bolge ve farkli bolge ortalama yakinligi ==")
    sonuc["ayirma"] = {}
    for oz in OZNITELIKLER:
        ayni, farkli = [], []
        for t in BOZMALAR:
            for i, q in enumerate(QV[oz][t]):
                for j, g in enumerate(V[oz]):
                    (ayni if i == j else farkli).append(yakinlik(q, g))
        sonuc["ayirma"][oz] = [round(float(np.mean(ayni)), 3), round(float(np.mean(farkli)), 3)]
        log("  %-9s ayni %.3f   farkli %.3f" % (oz, *sonuc["ayirma"][oz]))

    M = np.array([[yakinlik(q, g) for g in V["birlesik"]] for q in QV["birlesik"]["dondurme"]])
    matris_resmi(M, adlar, "matris_birlesik.png", "birlesik vektor, benim olcutum")

    # gercek durum: ayni nesne iki farkli kameradan
    sol = [roi_kes(resimler[STEREO_SOL], xl, y, w, h) for _, xl, _, y, w, h in STEREO]
    sag = [roi_kes(resimler[STEREO_SAG], xr, y, w, h) for _, _, xr, y, w, h in STEREO]
    log("")
    log("== tsukuba: sagdaki bolge soldaki 6 bolge icinden kendini buluyor mu ==")
    log("  %-9s %s" % ("", "".join("%11s" % u for u in UZAKLIKLAR)))
    sonuc["stereo"] = {}
    sonuc["stereo_yakinlik"] = {}
    for oz, f in OZNITELIKLER.items():
        G = [f(r) for r in sol]
        S = [f(r) for r in sag]
        sonuc["stereo"][oz] = {}
        hucreler = []
        for u, uz in UZAKLIKLAR.items():
            if u == "kesisim" and oz not in HISTOGRAM_GIBI:
                hucreler.append("%11s" % "-")
                continue
            sonuc["stereo"][oz][u] = en_yakin_dogru(S, G, uz)
            hucreler.append("%11d" % sonuc["stereo"][oz][u])
        sonuc["stereo_yakinlik"][oz] = {ad[0]: round(float(yakinlik(a, b)), 3) for ad, a, b in zip(STEREO, G, S)}
        log("  %-9s %s" % (oz, "".join(hucreler)))
    log("")
    log("  birlesik vektorle sol-sag yakinliklari: %s" % sonuc["stereo_yakinlik"]["birlesik"])

    sonuc["ek"] = ek_olcumler(resimler, adlar, roiler, V, Q, QV, log)
    sonuc["kontrol"] = kontroller(roiler[0], roiler[1], log)

    with open(os.path.join(CIKTI, "sonuclar.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, indent=1)
    with open(os.path.join(CIKTI, "ekran_ciktisi.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(satirlar) + "\n")


def karsilastir(arg):
    if len(arg) != 10:
        print("kullanim: karsilastir resim1 x y w h resim2 x y w h")
        sys.exit(1)
    bolgeler = []
    for i in (0, 5):
        x, y, w, h = [int(a) for a in arg[i + 1:i + 5]]
        bolgeler.append(roi_kes(oku(arg[i]), x, y, w, h))
    print("%-9s %8s %10s" % ("oznitelik", "boy", "yakinlik"))
    for oz, f in OZNITELIKLER.items():
        a, b = f(bolgeler[0]), f(bolgeler[1])
        print("%-9s %8d %10.3f" % (oz, a.size, yakinlik(a, b)))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "karsilastir":
        karsilastir(sys.argv[2:])
    else:
        deneyler()
