"""
Anil Akyil - goruntu isleme dersi
Fikstur resimlerinde ve bant videolarinda sablonla parca ariyorum.
Veri seti: veri klasorundeki fikstur resimleri ve konveyor videolari

Kullanim:
    python anil_fikstur_bant.py          -> butun gorevler
    python anil_fikstur_bant.py 1 2 3    -> sadece istenen gorevler
Cikti resimleri ve videolar cikti klasorune kaydedilir.
Not: Windows'ta yolda Turkce karakter olunca cv2.imread acamiyor,
o yuzden bu klasorun icinden calistirmak lazim.
"""
import os
import sys
import json
import time
import cv2
import numpy as np

VERI = "veri"
CIKTI = "cikti"
os.makedirs(CIKTI, exist_ok=True)

YONTEMLER = ["TM_SQDIFF", "TM_SQDIFF_NORMED", "TM_CCORR",
             "TM_CCORR_NORMED", "TM_CCOEFF", "TM_CCOEFF_NORMED"]

# fikstur 4 satir 6 sutun, ceplerin arasi 110 piksel (resimden olctum)
CEP_X = [100 + 110 * j for j in range(6)]
CEP_Y = [100 + 110 * i for i in range(4)]

CIZGI_X = 480  # sayim cizgisi

sonuclar = {}  # rapora yazmak icin hepsini burada topluyorum


def gri_oku(ad):
    img = cv2.imread(os.path.join(VERI, ad))
    if img is None:
        print("okunamadi:", ad)
        sys.exit(1)
    return img, cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def json_oku(ad):
    with open(os.path.join(VERI, ad), encoding="utf-8") as f:
        return json.load(f)


def yazi_ekle(img, yazi, y=25, renk=(0, 0, 255), boyut=0.7):
    cv2.putText(img, yazi, (10, y), cv2.FONT_HERSHEY_SIMPLEX, boyut, (0, 0, 0), 4)
    cv2.putText(img, yazi, (10, y), cv2.FONT_HERSHEY_SIMPLEX, boyut, renk, 2)


def skor_haritasi_renkli(res):
    # skor haritasini 0-255 arasina cekip renklendiriyorum
    norm = cv2.normalize(res, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    return cv2.applyColorMap(norm, cv2.COLORMAP_JET)


def bul_nms(res, esik, w, h):
    # esigi gecen butun noktalar kutu olur, sonra NMS ile cakisanlari atiyorum
    ys, xs = np.where(res >= esik)
    kutular = [[int(x), int(y), w, h] for x, y in zip(xs, ys)]
    skorlar = [float(res[y, x]) for x, y in zip(xs, ys)]
    if len(kutular) == 0:
        return []
    idx = cv2.dnn.NMSBoxes(kutular, skorlar, esik, 0.3)
    secilen = []
    for i in np.array(idx).flatten():
        x, y, ww, hh = kutular[i]
        secilen.append((x + ww // 2, y + hh // 2, skorlar[i]))
    return secilen


# ---------------------------------------------------------------
# GOREV 1 - 6 yontemle tek parca bulma
# ---------------------------------------------------------------
def gorev1():
    # A'da hepsi dogru cikti, farki gormek icin B'de de deniyorum
    sonuclar["gorev1"] = {}
    for ad in ["fikstur_A", "fikstur_B"]:
        tek_parca(ad)


def tek_parca(fikstur):
    print(f"\n===== GOREV 1: 6 yontemle tek parca ({fikstur}) =====")
    img, gri = gri_oku(fikstur + ".png")
    _, sablon = gri_oku("sablon_parca.png")
    h, w = sablon.shape
    cevap = json_oku(fikstur + "_dogru_cevap.json")
    # dogru yonde takili parcalarin merkezleri
    dogrular = [c["merkez_xy"] for c in cevap["cepler"]
                if c["durum"] == "dolu" and "aci_derece" not in c]

    haritalar = []
    bulunanlar = []
    g1 = {}
    for ad in YONTEMLER:
        yontem = getattr(cv2, ad)
        res = cv2.matchTemplate(gri, sablon, yontem)
        min_v, max_v, min_loc, max_loc = cv2.minMaxLoc(res)
        # SQDIFF'lerde en iyi yer minimum, digerlerinde maksimum
        if ad.startswith("TM_SQDIFF"):
            nokta, deger = min_loc, min_v
        else:
            nokta, deger = max_loc, max_v
        mx, my = nokta[0] + w // 2, nokta[1] + h // 2
        # en yakin dogru parcaya uzaklik
        uzak = min(np.hypot(mx - c[0], my - c[1]) for c in dogrular)
        dogru_mu = uzak <= 5
        print(f"{ad:18s} en iyi yer=({mx},{my}) deger={deger:.4g}  "
              f"en yakin dogru parcaya uzaklik={uzak:.1f}px -> "
              f"{'DOGRU' if dogru_mu else 'YANLIS'}")
        g1[ad] = {"merkez": [mx, my], "deger": float(deger),
                  "uzaklik": float(uzak), "dogru": bool(dogru_mu)}

        harita = skor_haritasi_renkli(res)
        harita = cv2.copyMakeBorder(harita, h // 2, h - h // 2 - 1, w // 2, w - w // 2 - 1,
                                    cv2.BORDER_CONSTANT, value=(0, 0, 0))
        cv2.circle(harita, (mx, my), 12, (255, 255, 255), 2)
        yazi_ekle(harita, ad, renk=(255, 255, 255))
        haritalar.append(harita)

        kopya = img.copy()
        renk = (0, 200, 0) if dogru_mu else (0, 0, 255)
        cv2.rectangle(kopya, nokta, (nokta[0] + w, nokta[1] + h), renk, 3)
        yazi_ekle(kopya, ad + (" dogru" if dogru_mu else " yanlis"), renk=renk)
        bulunanlar.append(kopya)

    # 2 satir 3 sutun yan yana
    ust = np.hstack(haritalar[:3])
    alt = np.hstack(haritalar[3:])
    cv2.imwrite(os.path.join(CIKTI, f"g1_{fikstur}_skor_haritalari.png"), np.vstack([ust, alt]))
    ust = np.hstack(bulunanlar[:3])
    alt = np.hstack(bulunanlar[3:])
    cv2.imwrite(os.path.join(CIKTI, f"g1_{fikstur}_bulunan_yerler.jpg"), np.vstack([ust, alt]))
    sonuclar["gorev1"][fikstur] = g1


# ---------------------------------------------------------------
# GOREV 2 - fikstur doluluk kontrolu
# ---------------------------------------------------------------
def cep_durumlari(img, gri, sablon, esik):
    h, w = sablon.shape
    res = cv2.matchTemplate(gri, sablon, cv2.TM_CCOEFF_NORMED)
    tespitler = bul_nms(res, esik, w, h)

    durumlar = {}
    for i, cy in enumerate(CEP_Y):
        for j, cx in enumerate(CEP_X):
            # bu cebin yakininda tespit var mi
            yakin = [t for t in tespitler if abs(t[0] - cx) < 20 and abs(t[1] - cy) < 20]
            if yakin:
                durum = "dogru"
            else:
                # tespit yoksa ya bos ya da ters/egik/kusurlu
                # bos cep koyu bir daire, parca varsa ortasi acik renkli
                bolge = gri[cy - 20:cy + 20, cx - 20:cx + 20]
                if bolge.mean() < 100:
                    durum = "bos"
                else:
                    durum = "ters/egik veya kusurlu"
            durumlar[(i, j)] = durum
    return tespitler, durumlar, res


def json_durum(c):
    # cevap dosyasindaki durumu benim 3 sinifima ceviriyorum
    if c["durum"] == "bos":
        return "bos"
    if c["durum"] == "kusurlu" or "aci_derece" in c:
        return "ters/egik veya kusurlu"
    return "dogru"


def fikstur_kontrol(ad, esik, ciz=True):
    img, gri = gri_oku(ad + ".png")
    _, sablon = gri_oku("sablon_parca.png")
    cevap = json_oku(ad + "_dogru_cevap.json")
    tespitler, durumlar, res = cep_durumlari(img, gri, sablon, esik)

    dogru_sayisi = 0
    hatalar = []
    satirlar = []
    for c in cevap["cepler"]:
        i, j = c["satir"], c["sutun"]
        benim = durumlar[(i, j)]
        gercek = json_durum(c)
        ekstra = c["durum"]
        if "aci_derece" in c:
            ekstra += f" ({c['aci_derece']} derece)"
        # cepteki en yuksek skor (rapor icin bakiyorum)
        cx, cy = c["merkez_xy"]
        y0, x0 = cy - 34 - 10, cx - 34 - 10
        parca = res[max(y0, 0):y0 + 21, max(x0, 0):x0 + 21]
        cep_skor = float(parca.max())
        satirlar.append({"satir": i, "sutun": j, "benim": benim, "cevap": ekstra,
                         "skor": round(cep_skor, 3), "tutuyor": benim == gercek})
        if benim == gercek:
            dogru_sayisi += 1
        else:
            hatalar.append(f"cep ({i},{j}) benim={benim} cevap={ekstra} skor={cep_skor:.3f}")

    print(f"\n{ad} esik={esik}: {len(tespitler)} parca bulundu, "
          f"24 cepten {dogru_sayisi} tanesi cevapla ayni")
    for hata in hatalar:
        print("   UYUSMAYAN:", hata)

    if ciz:
        kopya = img.copy()
        renkler = {"dogru": (0, 200, 0), "bos": (255, 0, 0),
                   "ters/egik veya kusurlu": (0, 0, 255)}
        for (i, j), d in durumlar.items():
            cx, cy = CEP_X[j], CEP_Y[i]
            cv2.rectangle(kopya, (cx - 34, cy - 34), (cx + 34, cy + 34), renkler[d], 2)
            kisa = {"dogru": "OK", "bos": "BOS", "ters/egik veya kusurlu": "HATA"}[d]
            cv2.putText(kopya, kisa, (cx - 30, cy + 50), cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, renkler[d], 2)
        yazi_ekle(kopya, f"{ad} esik={esik}  bulunan={len(tespitler)}", y=20, boyut=0.6)
        cv2.imwrite(os.path.join(CIKTI, f"g2_{ad}_esik{esik}.png"), kopya)

    return {"esik": esik, "bulunan": len(tespitler), "uyusan_cep": dogru_sayisi,
            "uyusmayan": hatalar, "cepler": satirlar}


def gorev2():
    print("\n===== GOREV 2: fikstur doluluk kontrolu =====")
    g2 = {}
    g2["A_0.8"] = fikstur_kontrol("fikstur_A", 0.8)
    g2["B_0.6"] = fikstur_kontrol("fikstur_B", 0.6)
    g2["B_0.8"] = fikstur_kontrol("fikstur_B", 0.8)
    sonuclar["gorev2"] = g2


# ---------------------------------------------------------------
# GOREV 3 - kendi SSD ve NCC fonksiyonlarim
# ---------------------------------------------------------------
def my_ssd(img, sablon):
    img = img.astype(np.float64)
    sablon = sablon.astype(np.float64)
    H, W = img.shape
    h, w = sablon.shape
    sonuc = np.zeros((H - h + 1, W - w + 1), dtype=np.float64)
    for y in range(H - h + 1):
        for x in range(W - w + 1):
            pencere = img[y:y + h, x:x + w]
            sonuc[y, x] = np.sum((pencere - sablon) ** 2)
    return sonuc


def my_ncc(img, sablon):
    # TM_CCOEFF_NORMED ile ayni formul: ortalamalari cikarip normalize ediyorum
    img = img.astype(np.float64)
    sablon = sablon.astype(np.float64)
    H, W = img.shape
    h, w = sablon.shape
    t = sablon - sablon.mean()
    t_norm = np.sqrt(np.sum(t ** 2))
    sonuc = np.zeros((H - h + 1, W - w + 1), dtype=np.float64)
    for y in range(H - h + 1):
        for x in range(W - w + 1):
            pencere = img[y:y + h, x:x + w]
            p = pencere - pencere.mean()
            payda = np.sqrt(np.sum(p ** 2)) * t_norm
            if payda == 0:
                sonuc[y, x] = 0
            else:
                sonuc[y, x] = np.sum(p * t) / payda
    return sonuc


def gorev3():
    print("\n===== GOREV 3: my_ssd ve my_ncc =====")
    g3 = {}
    _, sablon = gri_oku("sablon_parca.png")
    h, w = sablon.shape
    for ad in ["fikstur_A", "fikstur_B"]:
        _, gri = gri_oku(ad + ".png")

        t0 = time.time()
        ssd = my_ssd(gri, sablon)
        t_ssd = time.time() - t0
        t0 = time.time()
        ssd_cv = cv2.matchTemplate(gri, sablon, cv2.TM_SQDIFF)
        t_ssd_cv = time.time() - t0

        t0 = time.time()
        ncc = my_ncc(gri, sablon)
        t_ncc = time.time() - t0
        t0 = time.time()
        ncc_cv = cv2.matchTemplate(gri, sablon, cv2.TM_CCOEFF_NORMED)
        t_ncc_cv = time.time() - t0

        fark_ssd = np.abs(ssd - ssd_cv)
        fark_ncc = np.abs(ncc - ncc_cv)
        print(f"{ad}: my_ssd {t_ssd:.2f} sn, OpenCV {t_ssd_cv * 1000:.2f} ms, "
              f"max fark {fark_ssd.max():.4g} (en buyuk SSD degeri {ssd.max():.4g}, "
              f"goreli {fark_ssd.max() / ssd.max():.2e})")
        print(f"{ad}: my_ncc {t_ncc:.2f} sn, OpenCV {t_ncc_cv * 1000:.2f} ms, "
              f"max fark {fark_ncc.max():.2e}, ortalama fark {fark_ncc.mean():.2e}")

        kayit = {"my_ssd_sn": t_ssd, "cv_ssd_ms": t_ssd_cv * 1000,
                 "ssd_max_fark": float(fark_ssd.max()), "ssd_max": float(ssd.max()),
                 "my_ncc_sn": t_ncc, "cv_ncc_ms": t_ncc_cv * 1000,
                 "ncc_max_fark": float(fark_ncc.max()),
                 "ncc_ort_fark": float(fark_ncc.mean())}

        # egik isikta hangisi daha saglam? her cep icin cebin icindeki
        # en iyi skora bakiyorum, dogru parcalar ile digerleri ayrilabiliyor mu
        cevap = json_oku(ad + "_dogru_cevap.json")
        gruplar = {"dogru": ([], []), "diger": ([], [])}
        for c in cevap["cepler"]:
            cx, cy = c["merkez_xy"]
            y0, x0 = cy - h // 2 - 10, cx - w // 2 - 10
            s = ssd[y0:y0 + 21, x0:x0 + 21].min()
            n = ncc[y0:y0 + 21, x0:x0 + 21].max()
            grup = "dogru" if json_durum(c) == "dogru" else "diger"
            gruplar[grup][0].append(float(s))
            gruplar[grup][1].append(float(n))
        d_ssd, d_ncc = gruplar["dogru"]
        o_ssd, o_ncc = gruplar["diger"]
        print(f"   SSD: dogru parcalar {min(d_ssd):.3g} - {max(d_ssd):.3g}, "
              f"bos/egik/kusurlu {min(o_ssd):.3g} - {max(o_ssd):.3g}")
        print(f"   NCC: dogru parcalar {min(d_ncc):.3f} - {max(d_ncc):.3f}, "
              f"bos/egik/kusurlu {min(o_ncc):.3f} - {max(o_ncc):.3f}")
        kayit.update({"ssd_dogru": [min(d_ssd), max(d_ssd)], "ssd_diger": [min(o_ssd), max(o_ssd)],
                      "ncc_dogru": [min(d_ncc), max(d_ncc)], "ncc_diger": [min(o_ncc), max(o_ncc)]})

        # SSD ile en iyi 17-20 yere bakinca kac tanesi dogru parca cikiyor
        # (dogru parca sayisi kadar en kucuk SSD'yi aliyorum, NMS ile)
        n_dogru = len(d_ssd)
        for isim, harita, kucuk_iyi in [("ssd", ssd, True), ("ncc", ncc, False)]:
            skor = -harita if kucuk_iyi else harita
            ys, xs = np.unravel_index(np.argsort(skor, axis=None)[::-1][:20000], skor.shape)
            kutular = [[int(x), int(y), w, h] for x, y in zip(xs, ys)]
            # NMSBoxes negatif skor kabul etmiyor, 0-1 arasina cektim
            skor = (skor - skor.min()) / (skor.max() - skor.min())
            sk = [float(skor[y, x]) for x, y in zip(xs, ys)]
            idx = np.array(cv2.dnn.NMSBoxes(kutular, sk, 0.0, 0.3)).flatten()[:n_dogru]
            isabet = 0
            for k in idx:
                mx, my = kutular[k][0] + w // 2, kutular[k][1] + h // 2
                for c in cevap["cepler"]:
                    if json_durum(c) == "dogru" and np.hypot(mx - c["merkez_xy"][0], my - c["merkez_xy"][1]) < 6:
                        isabet += 1
                        break
            print(f"   {isim}: en iyi {n_dogru} sonuctan {isabet} tanesi dogru yonlu parca")
            kayit[isim + "_ilk_n_isabet"] = [isabet, n_dogru]

        g3[ad] = kayit

        # B icin skor haritalarini yan yana kaydediyorum
        if ad == "fikstur_B":
            a = skor_haritasi_renkli(ssd.astype(np.float32))
            b = skor_haritasi_renkli(ncc.astype(np.float32))
            yazi_ekle(a, "my_ssd (koyu mavi = iyi)", renk=(255, 255, 255), boyut=0.6)
            yazi_ekle(b, "my_ncc (kirmizi = iyi)", renk=(255, 255, 255), boyut=0.6)
            cv2.imwrite(os.path.join(CIKTI, "g3_fikstur_B_ssd_ncc.png"), np.hstack([a, b]))
    sonuclar["gorev3"] = g3


# ---------------------------------------------------------------
# GOREV 4 - videoda parca sayma
# ---------------------------------------------------------------
def video_say(video_ad, sablon_ad, esik, kaydet=False):
    cap = cv2.VideoCapture(os.path.join(VERI, video_ad))
    _, sablon = gri_oku(sablon_ad)
    h, w = sablon.shape
    fps = cap.get(cv2.CAP_PROP_FPS)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    yazici = None
    if kaydet:
        cikis = os.path.join(CIKTI, video_ad.replace(".mp4", "_sayim.mp4"))
        yazici = cv2.VideoWriter(cikis, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))

    takipler = []   # her parca icin [x, y, sayildi_mi, kac kare gorulmedi]
    sayac = 0
    gecis_kareleri = []
    kare_no = 0
    while True:
        ok, kare = cap.read()
        if not ok:
            break
        gri = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY)
        res = cv2.matchTemplate(gri, sablon, cv2.TM_CCOEFF_NORMED)
        tespitler = bul_nms(res, esik, w, h)

        # basit takip: bant soldan saga 6 px/kare gidiyor, onceki karedeki
        # parcayi biraz saginda ariyorum
        kullanildi = set()
        for t in takipler:
            en_iyi, en_iyi_d = None, 999
            for k, (x, y, s) in enumerate(tespitler):
                if k in kullanildi:
                    continue
                dx = x - t[0]
                dy = abs(y - t[1])
                if -5 <= dx <= 25 and dy < 20:
                    d = abs(dx - 6) + dy
                    if d < en_iyi_d:
                        en_iyi, en_iyi_d = k, d
            if en_iyi is not None:
                kullanildi.add(en_iyi)
                x, y, _ = tespitler[en_iyi]
                # cizgiyi soldan saga gecti mi
                if not t[2] and t[0] < CIZGI_X <= x:
                    sayac += 1
                    t[2] = True
                    gecis_kareleri.append(kare_no)
                t[0], t[1] = x, y
                t[3] = 0
            else:
                t[3] += 1
                t[0] += 6  # gorunmediyse bant hiziyla ilerlemis sayiyorum
        # birkac kare gorunmeyenleri siliyorum
        takipler = [t for t in takipler if t[3] <= 3 and t[0] < W + 40]
        # eslesmeyen tespitler yeni parca
        for k, (x, y, s) in enumerate(tespitler):
            if k not in kullanildi:
                takipler.append([x, y, x >= CIZGI_X, 0])

        if yazici is not None:
            cv2.line(kare, (CIZGI_X, 0), (CIZGI_X, H), (0, 255, 255), 2)
            for x, y, s in tespitler:
                cv2.rectangle(kare, (x - w // 2, y - h // 2), (x + w // 2, y + h // 2), (0, 255, 0), 2)
                cv2.putText(kare, f"{s:.2f}", (x - w // 2, y - h // 2 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
            yazi_ekle(kare, f"Sayac: {sayac}", y=40, renk=(0, 255, 255), boyut=1.2)
            yazi_ekle(kare, f"kare {kare_no}  esik {esik}", y=75, renk=(255, 255, 255), boyut=0.6)
            yazici.write(kare)
        kare_no += 1

    cap.release()
    if yazici is not None:
        yazici.release()
    return sayac, gecis_kareleri


def gecisleri_karsilastir(benim, cevap_gecisler):
    # her sayimi cevaptaki en yakin gecise eslestiriyorum (+-3 kare)
    turler = {"hedef": 0, "square": 0, "hex": 0, "eslesmeyen": 0}
    kalan = list(cevap_gecisler)
    for k in benim:
        aday = [g for g in kalan if abs(g["kare"] - k) <= 3]
        if aday:
            g = min(aday, key=lambda g: abs(g["kare"] - k))
            turler[g["tur"]] += 1
            kalan.remove(g)
        else:
            turler["eslesmeyen"] += 1
    kacan_hedef = sum(1 for g in kalan if g["tur"] == "hedef")
    return turler, kacan_hedef


VIDEO_ESIK = 0.8  # once 0.7 denedim, zor videoda kare pullari da saydi (gorev 5 tablosu)


def gorev4():
    print("\n===== GOREV 4: videoda parca sayimi =====")
    g4 = {}
    for ad in ["konveyor_kolay", "konveyor_zor"]:
        cevap = json_oku(ad + "_dogru_cevap.json")
        t0 = time.time()
        sayi, kareler = video_say(ad + ".mp4", "sablon_konveyor.png", VIDEO_ESIK, kaydet=True)
        sure = time.time() - t0
        turler, kacan = gecisleri_karsilastir(kareler, cevap["gecisler"])
        print(f"{ad}: benim sayim={sayi}, dogru cevap={cevap['cizgiyi_gecen_hedef_parca']} "
              f"({sure:.1f} sn)")
        print(f"   sayilanlarin turu: {turler}, kacirilan hedef: {kacan}")
        print(f"   gecis kareleri: {kareler}")
        g4[ad] = {"esik": VIDEO_ESIK, "sayim": sayi,
                  "cevap": cevap["cizgiyi_gecen_hedef_parca"],
                  "turler": turler, "kacan_hedef": kacan, "kareler": kareler,
                  "cevap_kareler": [g["kare"] for g in cevap["gecisler"] if g["tur"] == "hedef"]}
    sonuclar["gorev4"] = g4


# ---------------------------------------------------------------
# GOREV 5 - esik analizi ve yanlis sablon
# ---------------------------------------------------------------
def gorev5():
    print("\n===== GOREV 5: esik analizi (konveyor_zor) =====")
    cevap = json_oku("konveyor_zor_dogru_cevap.json")
    tablo = []
    print("esik  sayim  hedef  kare_pul  somun  eslesmeyen  kacan_hedef")
    for esik in [0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9]:
        sayi, kareler = video_say("konveyor_zor.mp4", "sablon_konveyor.png", esik)
        turler, kacan = gecisleri_karsilastir(kareler, cevap["gecisler"])
        print(f"{esik:.2f}  {sayi:5d}  {turler['hedef']:5d}  {turler['square']:8d}  "
              f"{turler['hex']:5d}  {turler['eslesmeyen']:10d}  {kacan:11d}")
        tablo.append({"esik": esik, "sayim": sayi, **turler, "kacan_hedef": kacan})

    # esik grafigi (matplotlib yerine opencv ile basit cizdim)
    gr = np.full((360, 600, 3), 255, np.uint8)
    def px(e, v):
        return int(60 + (e - 0.5) / 0.4 * 500), int(320 - v / 25 * 280)
    for v in range(0, 26, 5):
        cv2.line(gr, px(0.5, v), px(0.9, v), (220, 220, 220), 1)
        cv2.putText(gr, str(v), (25, px(0.5, v)[1] + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    for satir in tablo:
        x, _ = px(satir["esik"], 0)
        cv2.putText(gr, f"{satir['esik']:.2f}", (x - 15, 345), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    cizgiler = [("sayim", (0, 0, 0)), ("hedef", (0, 160, 0)),
                ("square", (255, 0, 0)), ("hex", (0, 0, 255))]
    for anahtar, renk in cizgiler:
        noktalar = [px(s["esik"], s[anahtar]) for s in tablo]
        for a, b in zip(noktalar[:-1], noktalar[1:]):
            cv2.line(gr, a, b, renk, 2)
        for n in noktalar:
            cv2.circle(gr, n, 3, renk, -1)
    ref = px(0.5, cevap["cizgiyi_gecen_hedef_parca"])
    cv2.line(gr, (60, ref[1]), (560, ref[1]), (0, 160, 0), 1, cv2.LINE_4)
    for k, (anahtar, renk) in enumerate(cizgiler):
        cv2.putText(gr, {"sayim": "toplam sayim", "hedef": "hedef", "square": "kare pul",
                         "hex": "somun"}[anahtar], (420, 25 + 18 * k),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, renk, 1)
    cv2.putText(gr, "konveyor_zor: esik - sayim", (60, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    cv2.imwrite(os.path.join(CIKTI, "g5_esik_grafigi.png"), gr)

    # fikstur sablonunu videoda denemek
    print("\nfikstur sablonu (sablon_parca.png) videoda:")
    yanlis = {}
    for ad in ["konveyor_kolay", "konveyor_zor"]:
        cvp = json_oku(ad + "_dogru_cevap.json")
        for esik in [0.5, 0.6, 0.7]:
            sayi, kareler = video_say(ad + ".mp4", "sablon_parca.png", esik)
            turler, kacan = gecisleri_karsilastir(kareler, cvp["gecisler"])
            print(f"   {ad} esik={esik}: sayim={sayi} (cevap {cvp['cizgiyi_gecen_hedef_parca']}), "
                  f"turler={turler}")
            yanlis[f"{ad}_{esik}"] = {"sayim": sayi, "turler": turler,
                                      "cevap": cvp["cizgiyi_gecen_hedef_parca"]}

    # iki sablonun ayni karedeki en yuksek skoru
    cap = cv2.VideoCapture(os.path.join(VERI, "konveyor_kolay.mp4"))
    cap.set(cv2.CAP_PROP_POS_FRAMES, 140)
    _, kare = cap.read()
    cap.release()
    gri = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY)
    _, s1 = gri_oku("sablon_konveyor.png")
    _, s2 = gri_oku("sablon_parca.png")
    m1 = cv2.minMaxLoc(cv2.matchTemplate(gri, s1, cv2.TM_CCOEFF_NORMED))[1]
    m2 = cv2.minMaxLoc(cv2.matchTemplate(gri, s2, cv2.TM_CCOEFF_NORMED))[1]
    print(f"   kolay video kare 140 en yuksek skor: konveyor sablonu {m1:.3f}, fikstur sablonu {m2:.3f}")
    yanlis["kare140"] = {"konveyor_sablonu": m1, "fikstur_sablonu": m2}

    # iki sablonu yan yana buyutup kaydediyorum
    b1 = cv2.resize(cv2.imread(os.path.join(VERI, "sablon_konveyor.png")), (204, 204), interpolation=cv2.INTER_NEAREST)
    b2 = cv2.resize(cv2.imread(os.path.join(VERI, "sablon_parca.png")), (204, 204), interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(os.path.join(CIKTI, "g5_sablonlar.png"),
                np.hstack([b1, np.full((204, 10, 3), 255, np.uint8), b2]))

    sonuclar["gorev5"] = {"tablo": tablo, "yanlis_sablon": yanlis}


if __name__ == "__main__":
    gorevler = sys.argv[1:] or ["1", "2", "3", "4", "5"]
    fonksiyonlar = {"1": gorev1, "2": gorev2, "3": gorev3, "4": gorev4, "5": gorev5}
    for g in gorevler:
        fonksiyonlar[g]()
    # sonuclari dosyaya da yaziyorum (rapor icin)
    dosya = os.path.join(CIKTI, "sonuclar.json")
    eski = {}
    if os.path.exists(dosya):
        with open(dosya, encoding="utf-8") as f:
            eski = json.load(f)
    eski.update(sonuclar)
    with open(dosya, "w", encoding="utf-8") as f:
        json.dump(eski, f, ensure_ascii=False, indent=1)
