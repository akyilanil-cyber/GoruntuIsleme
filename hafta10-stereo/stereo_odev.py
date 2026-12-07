"""
Goruntu Isleme - Odev: Stereo Eslestirme
Tsukuba veri seti, 1. ve 3. resimler (col1 = sol, col3 = sag)

Kullanim:
    python stereo_odev.py
Cikti resimleri cikti_stereo klasorune kaydedilir.
"""
import os
import json
import time
import cv2
import numpy as np

VERI = "tsukuba"
CIKTI = "cikti_stereo"
os.makedirs(CIKTI, exist_ok=True)

MAX_D = 32  # col1-col3 arasinda disparity yaklasik 10-28 piksel cikiyor


def yukle():
    sol = cv2.imread(os.path.join(VERI, "scene1.row3.col1.ppm"))
    sag = cv2.imread(os.path.join(VERI, "scene1.row3.col3.ppm"))
    gercek = cv2.imread(os.path.join(VERI, "truedisp.row3.col3.pgm"), 0)
    return sol, sag, gercek


def renklendir(d, max_d=MAX_D):
    # disparity haritasini renkli yapiyoruz, gecersiz (negatif) yerler siyah
    gecerli = d >= 0
    norm = np.clip(d / max_d * 255, 0, 255).astype(np.uint8)
    renkli = cv2.applyColorMap(norm, cv2.COLORMAP_JET)
    renkli[~gecerli] = 0
    return renkli


def yazi_ekle(img, yazi):
    img = img.copy()
    cv2.putText(img, yazi, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 3)
    cv2.putText(img, yazi, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    return img


# ------------------------------------------------------------
# Gercek (ground truth) harita col3 e gore verilmis, biz sol (col1) e gore
# hesapladigimiz icin gercek haritayi sola tasiyoruz.
# Baseline iki kat oldugu icin (col1-col3) disparity de 2 ile carpiliyor.
# ------------------------------------------------------------
def gercek_sol(gercek):
    g = gercek.astype(np.float32) / 16.0 * 2
    h, w = g.shape
    sonuc = np.full((h, w), -1, np.float32)
    for y in range(h):
        for x in range(w):
            d = g[y, x]
            xl = x + int(round(d))
            if xl < w and d > sonuc[y, xl]:
                sonuc[y, xl] = d
    return sonuc


def hata_orani(d, gt, esik=2.0):
    # gt gecerli olan piksellerde hatali olanlarin yuzdesi
    maske = gt > 0
    maske[:, :MAX_D] = False  # sol kenarda eslesme olmaz
    hatali = (d < 0) | (np.abs(d - gt) > esik)
    return 100.0 * np.count_nonzero(hatali & maske) / np.count_nonzero(maske)


# ------------------------------------------------------------
# Soru 1: OpenCV StereoBM ve StereoSGBM
# ------------------------------------------------------------
def soru1(sol_gri, sag_gri):
    bm = cv2.StereoBM_create(numDisparities=MAX_D, blockSize=15)
    d_bm = bm.compute(sol_gri, sag_gri).astype(np.float32) / 16.0

    blok = 5
    sgbm = cv2.StereoSGBM_create(minDisparity=0, numDisparities=MAX_D, blockSize=blok,
                                 P1=8 * blok * blok, P2=32 * blok * blok,
                                 disp12MaxDiff=1, uniquenessRatio=10,
                                 speckleWindowSize=100, speckleRange=2)
    d_sgbm = sgbm.compute(sol_gri, sag_gri).astype(np.float32) / 16.0
    return d_bm, d_sgbm


# ------------------------------------------------------------
# Soru 2 ve 3: kendi blok eslestirmemiz, maliyet fonksiyonu parametre olarak
# veriliyor (C++ daki fonksiyon pointer gibi)
# ------------------------------------------------------------
def sad(sol, sag_kay, blok):
    return cv2.boxFilter(np.abs(sol - sag_kay), -1, (blok, blok))


def ssd(sol, sag_kay, blok):
    return cv2.boxFilter((sol - sag_kay) ** 2, -1, (blok, blok))


def zncc(sol, sag_kay, blok):
    k = (blok, blok)
    ml = cv2.boxFilter(sol, -1, k)
    mr = cv2.boxFilter(sag_kay, -1, k)
    cov = cv2.boxFilter(sol * sag_kay, -1, k) - ml * mr
    vl = cv2.boxFilter(sol * sol, -1, k) - ml * ml
    vr = cv2.boxFilter(sag_kay * sag_kay, -1, k) - mr * mr
    z = cov / np.sqrt(vl * vr + 1e-3)
    return 1.0 - z  # kucuk olan iyi olsun diye 1 - zncc


def maliyet_hacmi(sol, sag, maliyet_fonksiyonu, max_d, blok):
    sol = sol.astype(np.float32)
    sag = sag.astype(np.float32)
    h, w = sol.shape
    hacim = np.zeros((h, w, max_d), np.float32)
    for d in range(max_d):
        # sol resimdeki x noktasi sag resimde x - d de olmali
        kay = np.zeros_like(sag)
        kay[:, d:] = sag[:, :w - d]
        c = maliyet_fonksiyonu(sol, kay, blok)
        c[:, :d] = c[:, d:].max()  # d pikselden az olan yerlerde eslesme yok
        hacim[:, :, d] = c
    return hacim


def blok_esle(sol, sag, maliyet_fonksiyonu=sad, max_d=MAX_D, blok=9):
    hacim = maliyet_hacmi(sol, sag, maliyet_fonksiyonu, max_d, blok)
    return np.argmin(hacim, axis=2).astype(np.float32)


# ------------------------------------------------------------
# Soru 4: kendi SGBM (Semi-Global Matching)
# ------------------------------------------------------------
def kaydir_x(a, dx):
    # a: (w, D), sonuc[x] = a[x - dx], kenarda en yakin degeri tekrarliyoruz
    if dx == 0:
        return a
    s = np.empty_like(a)
    if dx > 0:
        s[1:] = a[:-1]
        s[0] = a[0]
    else:
        s[:-1] = a[1:]
        s[-1] = a[-1]
    return s


def yol_maliyeti(onceki, P1, P2):
    # onceki: (n, D), bir onceki pikselin yol maliyeti
    mn = onceki.min(axis=1, keepdims=True)
    ayni = onceki
    bir_az = np.full_like(onceki, np.inf)
    bir_az[:, 1:] = onceki[:, :-1] + P1      # d-1 den gelen
    bir_cok = np.full_like(onceki, np.inf)
    bir_cok[:, :-1] = onceki[:, 1:] + P1     # d+1 den gelen
    ziplama = mn + P2                          # daha buyuk atlama
    return np.minimum(np.minimum(ayni, bir_az), np.minimum(bir_cok, ziplama)) - mn


def yon_topla(C, dy, dx, P1, P2):
    h, w, D = C.shape
    L = np.zeros_like(C)
    if dy != 0:
        satirlar = range(h) if dy > 0 else range(h - 1, -1, -1)
        onceki = None
        for y in satirlar:
            if onceki is None:
                L[y] = C[y]
            else:
                L[y] = C[y] + yol_maliyeti(kaydir_x(onceki, dx), P1, P2)
            onceki = L[y]
    else:
        sutunlar = range(w) if dx > 0 else range(w - 1, -1, -1)
        onceki = None
        for x in sutunlar:
            if onceki is None:
                L[:, x] = C[:, x]
            else:
                L[:, x] = C[:, x] + yol_maliyeti(onceki, P1, P2)
            onceki = L[:, x]
    return L


def sgbm_kendi(sol, sag, max_d=MAX_D, blok=5, P1=8.0, P2=64.0, yon_sayisi=8):
    C = maliyet_hacmi(sol, sag, sad, max_d, blok)
    yonler = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)][:yon_sayisi]
    S = np.zeros_like(C)
    for dy, dx in yonler:
        S += yon_topla(C, dy, dx, P1, P2)
    d = np.argmin(S, axis=2).astype(np.uint8)
    d = cv2.medianBlur(d, 3)  # kucuk gurultuleri temizlemek icin
    return d.astype(np.float32)


# ------------------------------------------------------------
# Ev odevi: seyrek (sparse) stereo, sadece kenar piksellerinde eslestirme
# ------------------------------------------------------------
def noktalari_esle(sol, sag, ys, xs, max_d=MAX_D, blok=9):
    # verilen (ys, xs) piksellerinin her biri icin SAD ile en iyi d yi bulur
    r = blok // 2
    sol_p = cv2.copyMakeBorder(sol, r, r, r, r, cv2.BORDER_REFLECT).astype(np.float32)
    sag_p = cv2.copyMakeBorder(sag, r, r, r, r, cv2.BORDER_REFLECT).astype(np.float32)
    ofs = np.arange(-r, r + 1)
    yy = ys[:, None, None] + r + ofs[None, :, None]
    xx = xs[:, None, None] + r + ofs[None, None, :]
    P = sol_p[yy, xx]  # (n, blok, blok) sol yamalar
    maliyet = np.full((len(ys), max_d), np.inf, np.float32)
    for d in range(max_d):
        gecerli = xs - d >= 0
        xx2 = np.clip(xs - d, 0, None)[:, None, None] + r + ofs[None, None, :]
        Q = sag_p[yy, xx2]
        c = np.abs(P - Q).sum(axis=(1, 2))
        maliyet[gecerli, d] = c[gecerli]
    return np.argmin(maliyet, axis=1).astype(np.float32)


def hata_orani_maske(d, gt, maske, esik=2.0):
    m = (gt > 0) & maske
    m[:, :MAX_D] = False
    hatali = (d < 0) | (np.abs(d - gt) > esik)
    return 100.0 * np.count_nonzero(hatali & m) / np.count_nonzero(m), np.count_nonzero(m)


def sure_olc(fonk, *args, **kwargs):
    t0 = time.perf_counter()
    sonuc = fonk(*args, **kwargs)
    return sonuc, time.perf_counter() - t0


if __name__ == "__main__":
    sol_renk, sag_renk, gercek = yukle()
    sol = cv2.cvtColor(sol_renk, cv2.COLOR_BGR2GRAY)
    sag = cv2.cvtColor(sag_renk, cv2.COLOR_BGR2GRAY)
    gt = gercek_sol(gercek)
    sonuc = {}

    # --- Soru 1
    (d_bm, d_sgbm_cv), _ = sure_olc(lambda: soru1(sol, sag))
    sonuc["bm_hata"] = hata_orani(d_bm, gt)
    sonuc["sgbm_cv_hata"] = hata_orani(d_sgbm_cv, gt)
    seri = np.hstack([yazi_ekle(sol_renk, "sol (col1)"),
                      yazi_ekle(renklendir(d_bm), "StereoBM"),
                      yazi_ekle(renklendir(d_sgbm_cv), "StereoSGBM")])
    cv2.imwrite(os.path.join(CIKTI, "soru1_bm_sgbm.png"), seri)
    cv2.imwrite(os.path.join(CIKTI, "gercek_sol.png"), renklendir(gt))
    print("[Soru 1] StereoBM hata %.1f%%, StereoSGBM hata %.1f%%" %
          (sonuc["bm_hata"], sonuc["sgbm_cv_hata"]))

    # --- Soru 2
    d_blok, t = sure_olc(blok_esle, sol, sag, sad, MAX_D, 9)
    sonuc["blok_hata"] = hata_orani(d_blok, gt)
    sonuc["blok_sure"] = t
    cv2.imwrite(os.path.join(CIKTI, "soru2_kendi_blok.png"), renklendir(d_blok))
    print("[Soru 2] kendi blok esleme (SAD, 9x9): hata %.1f%%, sure %.2f s" % (sonuc["blok_hata"], t))

    # --- Soru 3: SAD, SSD, ZNCC. Bir de sag resmin parlakligini degistirip deniyoruz
    sag_parlak = np.clip(sag.astype(np.float32) * 1.3 + 20, 0, 255)
    tablo = {}
    goruntuler = []
    for ad, fn in [("SAD", sad), ("SSD", ssd), ("ZNCC", zncc)]:
        d1, t1 = sure_olc(blok_esle, sol, sag, fn, MAX_D, 9)
        d2, t2 = sure_olc(blok_esle, sol, sag_parlak, fn, MAX_D, 9)
        tablo[ad] = {"hata": hata_orani(d1, gt), "sure": t1, "hata_parlak": hata_orani(d2, gt)}
        goruntuler.append(yazi_ekle(renklendir(d1), ad))
        goruntuler.append(yazi_ekle(renklendir(d2), ad + " (parlak sag)"))
        print("[Soru 3] %-5s hata %.1f%%  sure %.2f s  | parlaklik degisince hata %.1f%%" %
              (ad, tablo[ad]["hata"], t1, tablo[ad]["hata_parlak"]))
    sonuc["tablo"] = tablo
    cv2.imwrite(os.path.join(CIKTI, "soru3_sad_ssd_zncc.png"),
                np.vstack([np.hstack(goruntuler[0:2] + [goruntuler[2]]),
                           np.hstack(goruntuler[3:6])]))

    # --- Soru 4: kendi SGBM ve P2 (smoothness) denemeleri
    p2_listesi = [8, 32, 64, 200, 800]
    sgm_sonuc = {}
    resimler = []
    for p2 in p2_listesi:
        d, t = sure_olc(sgbm_kendi, sol, sag, MAX_D, 5, 8.0, float(p2))
        sgm_sonuc[p2] = {"hata": hata_orani(d, gt), "sure": t}
        resimler.append(yazi_ekle(renklendir(d), "P2=%d" % p2))
        print("[Soru 4] kendi SGBM P1=8 P2=%-4d hata %.1f%%  sure %.2f s" % (p2, sgm_sonuc[p2]["hata"], t))
        if p2 == 64:
            cv2.imwrite(os.path.join(CIKTI, "soru4_kendi_sgbm.png"), renklendir(d))
    sonuc["sgm"] = {str(k): v for k, v in sgm_sonuc.items()}
    cv2.imwrite(os.path.join(CIKTI, "soru4_p2_denemeleri.png"),
                np.vstack([np.hstack(resimler[:3]),
                           np.hstack(resimler[3:5] + [np.zeros_like(resimler[0])])]))

    # --- Ev odevi: seyrek stereo (kenarlarda) ve yogun stereo karsilastirmasi
    kenar = cv2.Canny(sol, 100, 200)
    ys, xs = np.nonzero(kenar)
    h, w = sol.shape
    kenar_maske = kenar > 0

    d_nokta, t_seyrek = sure_olc(noktalari_esle, sol, sag, ys, xs, MAX_D, 9)
    d_seyrek = np.full((h, w), -1, np.float32)
    d_seyrek[ys, xs] = d_nokta

    # ayni yontemle (yama yama) butun pikseller icin yogun hesap, adil sure karsilastirmasi icin
    yy_h, xx_h = np.mgrid[0:h, 0:w]
    d_tum, t_yogun_yama = sure_olc(noktalari_esle, sol, sag, yy_h.ravel(), xx_h.ravel(), MAX_D, 9)
    d_yogun_yama = d_tum.reshape(h, w)

    # boxFilter ile hizli yogun (Soru 2 deki fonksiyon)
    d_yogun_hizli, t_yogun_hizli = sure_olc(blok_esle, sol, sag, sad, MAX_D, 9)

    hata_seyrek, n_kenar = hata_orani_maske(d_seyrek, gt, kenar_maske)
    hata_yogun_kenar, _ = hata_orani_maske(d_yogun_hizli, gt, kenar_maske)
    hata_sgbm_kenar, _ = hata_orani_maske(d_sgbm_cv, gt, kenar_maske)
    hata_yogun_hepsi = hata_orani(d_yogun_hizli, gt)
    sonuc["seyrek"] = {
        "kenar_sayisi": int(len(ys)), "toplam_piksel": int(h * w),
        "kenar_orani": 100.0 * len(ys) / (h * w),
        "sure_seyrek": t_seyrek, "sure_yogun_yama": t_yogun_yama, "sure_yogun_hizli": t_yogun_hizli,
        "hata_seyrek_kenar": hata_seyrek, "hata_yogun_kenar": hata_yogun_kenar,
        "hata_sgbm_kenar": hata_sgbm_kenar, "hata_yogun_hepsi": hata_yogun_hepsi,
        "degerlendirilen_kenar": int(n_kenar),
    }
    print("[Ev odevi] kenar piksel: %d / %d (%%%.1f)" % (len(ys), h * w, sonuc["seyrek"]["kenar_orani"]))
    print("  sure: seyrek %.2f s | yogun (ayni yama yontemi) %.2f s | yogun (boxFilter) %.2f s" %
          (t_seyrek, t_yogun_yama, t_yogun_hizli))
    print("  kenar piksellerinde hata: seyrek %.1f%% | yogun SAD %.1f%% | OpenCV SGBM %.1f%%" %
          (hata_seyrek, hata_yogun_kenar, hata_sgbm_kenar))
    # seyrek haritayi gorunur olsun diye kalinlastiriyoruz
    kalin = cv2.dilate(d_seyrek, np.ones((2, 2), np.uint8))
    kalin[kalin < 0] = -1
    r_seyrek = renklendir(kalin)
    cv2.imwrite(os.path.join(CIKTI, "ev_kenar_seyrek.png"),
                np.hstack([yazi_ekle(cv2.cvtColor(kenar, cv2.COLOR_GRAY2BGR), "Canny kenarlar"),
                           yazi_ekle(r_seyrek, "seyrek stereo"),
                           yazi_ekle(renklendir(d_yogun_hizli), "yogun stereo (SAD)")]))

    with open(os.path.join(CIKTI, "sonuc.json"), "w") as f:
        json.dump(sonuc, f, indent=1)
    print("bitti")
