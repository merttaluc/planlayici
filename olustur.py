#!/usr/bin/env python3
"""2027 dijital planlayıcı üretici.

Tablette (GoodNotes, Notability, Noteshelf, Samsung Notes, Xodo...) yatay açılan,
kenar sekmeleri ve sayfa içi bağlantıları tıklanabilir bir PDF üretir.

Kullanım:
    python3 olustur.py                 # tüm renkler -> pdf/
    python3 olustur.py --renk lavanta  # tek renk
"""
import argparse
import datetime as dt
import os
import sys

from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

YIL = 2027
W, H = 1180, 820          # iPad yatay oranı (~1.44)
TAB = 36                  # kenar sekme şeridi
Y0, Y1 = 30, H - 34       # içerik üst/alt
LX0, LX1 = TAB + 22, W / 2 - 14
RX0, RX1 = W / 2 + 14, W - TAB - 22

KOK = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(KOK, "fontlar")
for ad, dosya in [("L", "Light"), ("R", "Regular"), ("M", "Medium"),
                  ("S", "SemiBold"), ("B", "Bold")]:
    pdfmetrics.registerFont(TTFont(ad, os.path.join(F, f"Poppins-{dosya}.ttf")))

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
AY_KISA = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl",
           "Eki", "Kas", "Ara"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
GUN_KISA = ["Pt", "Sa", "Ça", "Pe", "Cu", "Ct", "Pz"]

AY_RENK = ["#CDBDF2", "#BCC8F5", "#B5DAF2", "#B3E4DF", "#C2E6C4", "#E2EDB3",
           "#F6E2A6", "#F7CFA8", "#F4BAAC", "#F1B5C8", "#E5B9E6", "#D6C2EC"]

TEMALAR = {
    "lavanta":    ("#9A85CE", "#EEE8F8"),
    "pembe":      ("#DC8FAB", "#FBEAF0"),
    "mint":       ("#6FB896", "#E5F4EC"),
    "mavi":       ("#6F9BD2", "#E6EEF9"),
    "bej":        ("#BFA27C", "#F6EFE4"),
    "terrakota":  ("#C46F4A", "#F8E7DE"),
    "kahve":      ("#86604C", "#EFE5DF"),
    "gri":        ("#767E8A", "#ECEEF1"),
}

# Resmi tatiller ve özel günler (dini bayramlar takvim tahminidir)
OZEL = {
    (1, 1): ("Yılbaşı", True),
    (2, 14): ("Sevgililer Günü", False),
    (3, 8): ("Ramazan B. Arifesi · Kadınlar Günü", True),
    (3, 9): ("Ramazan Bayramı 1", True),
    (3, 10): ("Ramazan Bayramı 2", True),
    (3, 11): ("Ramazan Bayramı 3", True),
    (4, 23): ("23 Nisan", True),
    (5, 1): ("Emek ve Dayanışma G.", True),
    (5, 9): ("Anneler Günü", False),
    (5, 15): ("Kurban B. Arifesi", True),
    (5, 16): ("Kurban Bayramı 1", True),
    (5, 17): ("Kurban Bayramı 2", True),
    (5, 18): ("Kurban Bayramı 3", True),
    (5, 19): ("Kurban B. 4 · 19 Mayıs", True),
    (6, 20): ("Babalar Günü", False),
    (7, 15): ("Demokrasi ve M.B. Günü", True),
    (8, 30): ("Zafer Bayramı", True),
    (10, 28): ("Cumhuriyet B. Arifesi", True),
    (10, 29): ("Cumhuriyet Bayramı", True),
    (11, 10): ("Atatürk'ü Anma Günü", False),
    (11, 24): ("Öğretmenler Günü", False),
    (12, 31): ("Yılbaşı Gecesi", False),
}

CIZGI = HexColor("#D9D6DE")
CIZGI_ACIK = HexColor("#ECEAF0")
YAZI = HexColor("#4A4652")
SOLUK = HexColor("#9A96A3")
KAGIT = HexColor("#FFFFFF")

# ---------------------------------------------------------------- takvim
ILK = dt.date(YIL, 1, 1)
SON = dt.date(YIL, 12, 31)
HAFTA_BAS = ILK - dt.timedelta(days=ILK.weekday())          # 28 Ara 2026
HAFTA_SAYI = ((SON - HAFTA_BAS).days // 7) + 1              # 53


def hafta_no(g):
    return (g - HAFTA_BAS).days // 7 + 1


def hafta_pazartesi(n):
    return HAFTA_BAS + dt.timedelta(days=7 * (n - 1))


def gun_id(g):
    return f"d{g.month:02d}{g.day:02d}"


def ay_haftalari(ay):
    """Ayın Pazartesi başlangıçlı satırları (her biri 7 tarih)."""
    bas = dt.date(YIL, ay, 1)
    bas -= dt.timedelta(days=bas.weekday())
    son = (dt.date(YIL + (ay == 12), ay % 12 + 1, 1) - dt.timedelta(days=1))
    satirlar = []
    g = bas
    while g <= son:
        satirlar.append([g + dt.timedelta(days=i) for i in range(7)])
        g += dt.timedelta(days=7)
    return satirlar


def kisa_tarih(g):
    return f"{g.day} {AY_KISA[g.month - 1]}"


# ---------------------------------------------------------------- çizim
class P:
    """Üst-sol koordinatlı küçük çizim yardımcıları."""

    def __init__(self, c, ana, acik):
        self.c = c
        self.ana = HexColor(ana)
        self.acik = HexColor(acik)

    # temel
    def rect(self, x, y, w, h, r=7, stroke=CIZGI, fill=None, lw=0.8):
        c = self.c
        c.setLineWidth(lw)
        if stroke is not None:
            c.setStrokeColor(stroke)
        if fill is not None:
            c.setFillColor(fill)
        c.roundRect(x, H - y - h, w, h, r, stroke=1 if stroke is not None else 0,
                    fill=1 if fill is not None else 0)

    def line(self, x1, y1, x2, y2, color=CIZGI, lw=0.6, dash=None):
        c = self.c
        c.setStrokeColor(color)
        c.setLineWidth(lw)
        c.setDash(*dash) if dash else c.setDash()
        c.line(x1, H - y1, x2, H - y2)
        c.setDash()

    def text(self, x, y, s, size=10, font="R", color=YAZI, align="l", maxw=None):
        c = self.c
        if maxw:
            while size > 5 and pdfmetrics.stringWidth(s, font, size) > maxw:
                size -= 0.5
        c.setFont(font, size)
        c.setFillColor(color)
        if align == "c":
            c.drawCentredString(x, H - y, s)
        elif align == "r":
            c.drawRightString(x, H - y, s)
        else:
            c.drawString(x, H - y, s)

    def spaced(self, x, y, s, size, font="M", color=YAZI, sp=3, align="c"):
        c = self.c
        wid = pdfmetrics.stringWidth(s, font, size) + sp * (len(s) - 1)
        sx = x - wid / 2 if align == "c" else x
        t = c.beginText(sx, H - y)
        t.setFont(font, size)
        t.setFillColor(color)
        t.setCharSpace(sp)
        t.textOut(s)
        t.setCharSpace(0)
        c.drawText(t)

    def link(self, x, y, w, h, dest):
        self.c.linkAbsolute("", dest, Rect=(x, H - y - h, x + w, H - y), thickness=0)

    def button(self, x, y, w, h, label, dest, size=8.5, fill=None, color=YAZI):
        self.rect(x, y, w, h, r=h / 2, stroke=CIZGI, fill=fill or KAGIT, lw=0.7)
        self.text(x + w / 2, y + h / 2 + size * 0.35, label, size, "R", color,
                  "c", maxw=w - 10)
        self.link(x, y, w, h, dest)

    def baslik(self, x, y, w, s, size=9):
        """Kutu başlığı: küçük harf aralıklı etiket."""
        self.spaced(x + w / 2, y, s.upper(), size * 0.85, "M", SOLUK, sp=1.6)

    def kutu(self, x, y, w, h, s=None, fill=None):
        self.rect(x, y, w, h, r=9, fill=fill)
        if s:
            self.baslik(x, y + 16, w, s)
            return y + 24
        return y + 8

    def cizgiler(self, x, y, w, h, ara=22, color=CIZGI_ACIK):
        yy = y + ara
        while yy <= y + h - 4:
            self.line(x, yy, x + w, yy, color, 0.6)
            yy += ara

    def noktalar(self, x, y, w, h, ara=18):
        c = self.c
        c.setStrokeColor(HexColor("#C9C5CF"))
        c.setLineWidth(1.9)
        c.setLineCap(1)
        nx = int(w // ara)
        ny = int(h // ara)
        ox = x + (w - (nx - 1) * ara) / 2
        oy = y + (h - (ny - 1) * ara) / 2
        for i in range(nx):
            for j in range(ny):
                px, py = ox + i * ara, H - (oy + j * ara)
                c.line(px, py, px, py)
        c.setLineCap(0)

    def kareler(self, x, y, w, h, ara=18):
        xx = x
        while xx <= x + w + 0.1:
            self.line(xx, y, xx, y + h, CIZGI_ACIK, 0.5)
            xx += ara
        yy = y
        while yy <= y + h + 0.1:
            self.line(x, yy, x + w, yy, CIZGI_ACIK, 0.5)
            yy += ara

    def checklist(self, x, y, w, h, ara=22):
        yy = y + ara
        while yy <= y + h - 4:
            self.rect(x, yy - 10, 9, 9, r=2.5, lw=0.7)
            self.line(x + 15, yy, x + w, yy, CIZGI_ACIK, 0.6)
            yy += ara

    def daire(self, x, y, r, stroke=CIZGI, fill=None, lw=0.7):
        c = self.c
        c.setLineWidth(lw)
        c.setStrokeColor(stroke)
        if fill is not None:
            c.setFillColor(fill)
        c.circle(x, H - y, r, stroke=1, fill=1 if fill is not None else 0)

    def surat(self, x, y, r, mod):
        """mod: -2 (çok kötü) .. 2 (çok iyi)."""
        c = self.c
        self.daire(x, y, r)
        c.setFillColor(SOLUK)
        c.circle(x - r * 0.35, H - (y - r * 0.2), r * 0.09, stroke=0, fill=1)
        c.circle(x + r * 0.35, H - (y - r * 0.2), r * 0.09, stroke=0, fill=1)
        c.setStrokeColor(SOLUK)
        c.setLineWidth(0.8)
        my = y + r * 0.35
        k = mod * r * 0.14
        p = c.beginPath()
        p.moveTo(x - r * 0.4, H - my)
        p.curveTo(x - r * 0.15, H - (my + k), x + r * 0.15, H - (my + k),
                  x + r * 0.4, H - my)
        c.drawPath(p, stroke=1, fill=0)

    def bardak(self, x, y, w=10, h=14):
        c = self.c
        c.setStrokeColor(CIZGI)
        c.setLineWidth(0.8)
        p = c.beginPath()
        p.moveTo(x, H - y)
        p.lineTo(x + w, H - y)
        p.lineTo(x + w * 0.85, H - (y + h))
        p.lineTo(x + w * 0.15, H - (y + h))
        p.close()
        c.drawPath(p, stroke=1, fill=0)

    def tablo(self, x, y, w, h, sutunlar, satir_h=24, bas_h=24):
        """sutunlar: [(başlık, ağırlık)]"""
        top = sum(a for _, a in sutunlar)
        self.rect(x, y, w, h, r=9)
        xx = x
        for i, (s, a) in enumerate(sutunlar):
            cw = w * a / top
            self.text(xx + cw / 2, y + bas_h / 2 + 3, s.upper(), 6.8, "M", SOLUK,
                      "c", maxw=cw - 6)
            if i:
                self.line(xx, y + 4, xx, y + h - 4, CIZGI_ACIK)
            xx += cw
        self.line(x, y + bas_h, x + w, y + bas_h, CIZGI)
        yy = y + bas_h + satir_h
        while yy < y + h - 2:
            self.line(x + 6, yy, x + w - 6, yy, CIZGI_ACIK)
            yy += satir_h

    def mini_takvim(self, x, y, w, ay, vurgu=None, baglanti=True, baslik=True):
        cw = w / 7
        rh = cw * 0.78
        yy = y
        if baslik:
            self.text(x + w / 2, yy + 10, AYLAR[ay - 1], 9.5, "M", YAZI, "c")
            if baglanti:
                self.link(x, yy - 2, w, 16, f"m{ay:02d}")
            yy += 18
        for i, g in enumerate(GUN_KISA):
            self.text(x + cw * i + cw / 2, yy + 7, g, 6.2, "M", SOLUK, "c")
        yy += 11
        for satir in ay_haftalari(ay):
            for i, g in enumerate(satir):
                if g.month != ay:
                    continue
                cx = x + cw * i + cw / 2
                if vurgu and g == vurgu:
                    self.daire(cx, yy + rh / 2, rh * 0.48, stroke=self.ana,
                               fill=self.acik)
                renk = self.ana if (g.month, g.day) in OZEL and OZEL[(g.month, g.day)][1] else YAZI
                self.text(cx, yy + rh / 2 + 2.5, str(g.day), 6.8, "R", renk, "c")
                if baglanti:
                    self.link(x + cw * i, yy, cw, rh, gun_id(g))
            yy += rh
        return yy


# ---------------------------------------------------------------- yapı
SOL_SEKMELER = [
    ("2027", "takvim"),
    ("Hedefler", "hedefler"),
    ("Alışkanlık", "ruhhali"),
    ("Finans", "butce_yil"),
    ("Sağlık", "saglik"),
    ("Projeler", "proje1"),
    ("Okul · İş", "ders"),
    ("Hobiler", "film"),
    ("Şablonlar", "s_nokta"),
    ("Notlar", "not1"),
]
SOL_RENK = ["#D6C2EC", "#CDBDF2", "#BCC8F5", "#B5DAF2", "#B3E4DF", "#C2E6C4",
            "#E2EDB3", "#F6E2A6", "#F7CFA8", "#F1B5C8"]


class Planlayici:
    def __init__(self, yol, tema):
        ana, acik = TEMALAR[tema]
        self.tema = tema
        self.c = canvas.Canvas(yol, pagesize=(W, H), pageCompression=1)
        self.c.setTitle(f"{YIL} Planlayıcı")
        self.c.setAuthor("2027 Planlayıcı")
        self.c.setSubject("Bağlantılı dijital planlayıcı")
        self.p = P(self.c, ana, acik)
        self.sayfa = 0

    # sayfa çerçevesi
    def basla(self, dest, sag=None, sol=None, ad=None):
        c, p = self.c, self.p
        self.sayfa += 1
        c.bookmarkPage(dest, fit="Fit")
        c.setFillColor(p.acik)
        c.rect(0, 0, W, H, stroke=0, fill=1)
        self._sekmeler(sag, sol)
        # kağıt
        c.setFillColor(HexColor("#000000"))
        c.setFillAlpha(0.06)
        c.rect(TAB + 1, 4, W - 2 * TAB, H - 8, stroke=0, fill=1)
        c.setFillAlpha(1)
        c.setFillColor(KAGIT)
        c.rect(TAB, 6, W - 2 * TAB, H - 10, stroke=0, fill=1)
        # orta sırt
        for i, a in enumerate([0.05, 0.035, 0.02, 0.01]):
            c.setFillColor(HexColor("#000000"))
            c.setFillAlpha(a)
            c.rect(W / 2 - 4 + i * 2, 6, 8 - i * 4 if 8 - i * 4 > 0 else 1, H - 10,
                   stroke=0, fill=1)
        c.setFillAlpha(1)
        p.line(W / 2, 6, W / 2, H - 4, CIZGI, 0.6)

    def _sekmeler(self, sag, sol):
        c, p = self.c, self.p
        sag_list = [("≡", "icindekiler", p.ana.hexval())] + \
            [(AY_KISA[i], f"m{i + 1:02d}", AY_RENK[i]) for i in range(12)]
        th = (H - 40) / len(sag_list)
        for i, (s, d, r) in enumerate(sag_list):
            y = 20 + i * th
            aktif = (d == sag)
            x = W - TAB - (6 if aktif else 0)
            col = HexColor(r) if not isinstance(r, str) or r.startswith("#") else HexColor("#" + r[2:])
            c.setFillColor(col)
            c.setFillAlpha(1 if aktif else 0.75)
            c.roundRect(x, H - y - th + 2, TAB + 20, th - 3, 6, stroke=0, fill=1)
            c.setFillAlpha(1)
            c.saveState()
            c.translate(W - TAB / 2 + (-3 if aktif else 0) + 2, H - y - th / 2)
            c.rotate(-90)
            c.setFillColor(white if i == 0 else YAZI)
            if i == 0:
                c.setStrokeColor(white)
                c.setLineWidth(1.6)
                c.setLineCap(1)
                for dy in (-5, 0, 5):
                    c.line(dy - 0.0, -6, dy, 6)
                c.setLineCap(0)
            else:
                c.setFont("S" if aktif else "M", 9.5)
                c.drawCentredString(0, -3.5, s)
            c.restoreState()
            p.link(W - TAB, y, TAB, th - 3, d)
        th = (H - 40) / len(SOL_SEKMELER)
        for i, (s, d) in enumerate(SOL_SEKMELER):
            y = 20 + i * th
            aktif = (d == sol)
            c.setFillColor(HexColor(SOL_RENK[i]))
            c.setFillAlpha(1 if aktif else 0.75)
            c.roundRect(-20, H - y - th + 2, TAB + 20 + (6 if aktif else 0), th - 3, 6,
                        stroke=0, fill=1)
            c.setFillAlpha(1)
            c.saveState()
            c.translate(TAB / 2 - 2 + (3 if aktif else 0), H - y - th / 2)
            c.rotate(90)
            c.setFillColor(YAZI)
            c.setFont("S" if aktif else "M", 9)
            c.drawCentredString(0, -3.2, s)
            c.restoreState()
            p.link(0, y, TAB, th - 3, d)

    def bitir(self, etiket=""):
        p = self.p
        p.text(W / 4 + TAB / 2, H - 14, f"{YIL} planlayıcı", 6.5, "L", SOLUK, "c")
        if etiket:
            p.text(3 * W / 4 - TAB / 2, H - 14, etiket, 6.5, "L", SOLUK, "c")
        self.c.showPage()

    def sayfa_basligi(self, x0, x1, s, alt=None):
        p = self.p
        p.spaced((x0 + x1) / 2, Y0 + 20, s.upper(), 15, "S", YAZI, sp=3)
        if alt:
            p.text((x0 + x1) / 2, Y0 + 38, alt, 8.5, "L", SOLUK, "c")
        return Y0 + (52 if alt else 42)

    # ------------------------------------------------------------ kapak
    def kapak(self):
        c, p = self.c, self.p
        self.sayfa += 1
        c.bookmarkPage("kapak", fit="Fit")
        c.setFillColor(p.acik)
        c.rect(0, 0, W, H, stroke=0, fill=1)
        # hafif doku: büyük yumuşak daireler
        c.setFillColor(p.ana)
        for (x, y, r, a) in [(180, 650, 260, 0.06), (980, 120, 300, 0.05),
                             (1050, 700, 140, 0.05)]:
            c.setFillAlpha(a)
            c.circle(x, y, r, stroke=0, fill=1)
        c.setFillAlpha(1)
        # sırt
        c.setFillColor(p.ana)
        c.setFillAlpha(0.18)
        c.rect(0, 0, 54, H, stroke=0, fill=1)
        c.setFillAlpha(1)
        # büyük yıl
        c.setFillColor(p.ana)
        c.setFont("B", 230)
        c.drawCentredString(W / 2 - 40, 430, "20")
        c.drawCentredString(W / 2 - 40, 210, "27")
        p.spaced(W / 2 - 40, H - 150, "PLANLAYICI", 22, "M", p.ana, sp=12)
        p.spaced(W / 2 - 40, H - 120, "YILLIK · AYLIK · HAFTALIK · GÜNLÜK", 9, "R",
                 p.ana, sp=3.5)
        # lastik bant
        bx = W - 190
        c.setFillColor(p.ana)
        c.rect(bx, 0, 34, H, stroke=0, fill=1)
        c.setFillColor(HexColor("#FFFFFF"))
        c.setFillAlpha(0.18)
        for yy in range(0, H, 6):
            c.rect(bx, yy, 34, 2, stroke=0, fill=1)
        c.setFillAlpha(1)
        # isim alanı
        c.setStrokeColor(p.ana)
        c.setLineWidth(0.8)
        c.line(130, 70, 400, 70)
        p.text(130, H - 76, "bu planlayıcı şuna ait:", 9, "L", p.ana)
        p.link(0, 0, W, H, "icindekiler")
        c.showPage()

    # ------------------------------------------------------------ içindekiler
    def icindekiler(self):
        p = self.p
        self.basla("icindekiler", sag="icindekiler")
        y = self.sayfa_basligi(LX0, LX1, "İçindekiler")

        def grup(x0, x1, y, ad, ogeler, kol=4, bh=19, ara=6):
            p.text(x0, y + 12, ad, 12, "M", YAZI)
            y += 22
            bw = (x1 - x0 - (kol - 1) * ara) / kol
            for i, (s, d) in enumerate(ogeler):
                r, k = divmod(i, kol)
                p.button(x0 + k * (bw + ara), y + r * (bh + 6), bw, bh, s, d, 7.8)
            rows = (len(ogeler) + kol - 1) // kol
            return y + rows * (bh + 6) + 10

        y = grup(LX0, LX1, y, "Yıllık", [
            ("2027 Takvim", "takvim"), ("Özel Günler", "ozel"),
            ("Yıllık Hedefler", "hedefler"), ("Vizyon Panosu", "vizyon"),
            ("Yılın Özeti", "ozet"), ("Kendime Mektup", "mektup"),
            ("Doğum Günleri", "dogum"), ("Okuma Listesi", "kitap")])
        p.line(LX0, y - 4, LX1, y - 4, CIZGI_ACIK)
        p.text(LX0, y + 14, "Aylık", 12, "M")
        y += 26
        lw = 64
        bw = (LX1 - LX0 - lw - 3 * 6) / 4
        for m in range(1, 13):
            yy = y + (m - 1) * 23.5
            p.text(LX0, yy + 13, AYLAR[m - 1], 8.5, "R")
            ilk_hafta = hafta_no(dt.date(YIL, m, 1))
            for k, (s, d) in enumerate([
                    ("Aylık Plan", f"m{m:02d}"), ("Alışkanlık", f"ma{m:02d}"),
                    ("Bütçe", f"mb{m:02d}"), ("Haftalık", f"w{ilk_hafta:02d}")]):
                p.button(LX0 + lw + k * (bw + 6), yy, bw, 18, s, d, 7.5)

        y = Y0 + 10
        y = grup(RX0, RX1, y, "Finans", [
            ("Yıllık Bütçe", "butce_yil"), ("Harcama Takibi", "harcama"),
            ("Birikim Hedefleri", "birikim"), ("Borç Takibi", "borc")])
        y = grup(RX0, RX1, y, "Sağlık", [
            ("Sağlık Takibi", "saglik"), ("Egzersiz", "egzersiz"),
            ("Kilo Takibi", "kilo"), ("Yemek Planı", "yemek")])
        y = grup(RX0, RX1, y, "Hedefler ve Projeler", [
            ("Hedef 1", "hedef1"), ("Hedef 2", "hedef2"), ("Hedef 3", "hedef3"),
            ("Hedef 4", "hedef4"), ("Proje 1", "proje1"), ("Proje 2", "proje2"),
            ("Proje 3", "proje3"), ("Proje 4", "proje4")])
        y = grup(RX0, RX1, y, "Okul ve İş", [
            ("Ders Programı", "ders"), ("Ödev Takibi", "odev"),
            ("Sınav Takvimi", "sinav"), ("Toplantı Notları", "toplanti")])
        y = grup(RX0, RX1, y, "Hobiler", [
            ("İzlediğim Filmler", "film"), ("İzlediğim Diziler", "dizi"),
            ("Okuduğum Kitaplar", "kitap"), ("Podcast'ler", "podcast"),
            ("Gezilecek Yerler", "gezi"), ("Favorilerim", "favori"),
            ("Kitaplığım", "kitaplik"), ("Diğer Hobiler", "hobi")])
        y = grup(RX0, RX1, y, "Alışkanlık Takibi", [
            ("Ruh Hali", "ruhhali"), ("Yıllık Takip", "aliskanlik_yil"),
            ("Uyku Takibi", "uyku"), ("30 Gün", "g30"),
            ("100 Gün", "g100"), ("Okuma Takibi", "okuma")])
        y = grup(RX0, RX1, y, "Şablonlar ve Notlar", [
            ("Noktalı", "s_nokta"), ("Çizgili", "s_cizgi"), ("Kareli", "s_kare"),
            ("Boş", "s_bos"), ("Yapılacaklar", "s_liste"), ("Cornell", "s_cornell"),
            ("2 Bölmeli", "s_iki"), ("4 Bölmeli", "s_dort")]
            + [(f"Not {i}", f"not{i}") for i in range(1, 11)])
        self.bitir("içindekiler")

    # ------------------------------------------------------------ yıllık
    def takvim(self):
        p = self.p
        self.basla("takvim", sol="takvim")
        self.sayfa_basligi(LX0, LX1, f"{YIL}", "aya veya güne dokun")
        for half, (x0, x1) in enumerate([(LX0, LX1), (RX0, RX1)]):
            cw = (x1 - x0 - 2 * 26) / 3
            top = Y0 + 66 if half == 0 else Y0 + 12
            y = top
            for r in range(2):
                alt = y
                for col in range(3):
                    m = half * 6 + r * 3 + col + 1
                    x = x0 + col * (cw + 26)
                    son = p.mini_takvim(x, y + 8, cw, m)
                    p.rect(x - 10, y - 2, cw + 20, son - y + 8, r=10, stroke=CIZGI_ACIK)
                    alt = max(alt, son + 6)
                y = alt + 14
            iy = p.kutu(x0 - 10, y, x1 - x0 + 20, Y1 - y,
                        "Yılın notları" if half == 0 else "Önemli tarihler")
            p.cizgiler(x0 + 4, iy, x1 - x0 - 8, Y1 - iy - 4, 24)
        self.bitir("yıllık takvim")

    def ozel(self):
        p = self.p
        self.basla("ozel", sol="takvim")
        self.sayfa_basligi(LX0, LX1, "Özel Günler", "resmi tatiller ve kutlamalar")
        y = Y0 + 66
        p.rect(LX0, y, LX1 - LX0, Y1 - y, r=10)
        yy = y + 24
        for (m, d), (s, tatil) in sorted(OZEL.items()):
            g = dt.date(YIL, m, d)
            p.text(LX0 + 18, yy, f"{d} {AYLAR[m - 1]}", 9, "M",
                   p.ana if tatil else YAZI)
            p.text(LX0 + 110, yy, GUNLER[g.weekday()], 8.5, "L", SOLUK)
            p.text(LX0 + 190, yy, s, 9, "R")
            p.link(LX0 + 10, yy - 12, LX1 - LX0 - 20, 18, gun_id(g))
            yy += 26.5
        p.text(LX0 + 18, Y1 - 12, "renkli olanlar resmi tatildir · dini bayram tarihleri tahminidir",
               6.8, "L", SOLUK)
        # sağ: kendi özel günlerim
        self.sayfa_basligi(RX0, RX1, "Benim Günlerim")
        cw = (RX1 - RX0 - 2 * 14) / 3
        bh = (Y1 - (Y0 + 52) - 3 * 12) / 4
        for i in range(12):
            r, k = divmod(i, 3)
            x = RX0 + k * (cw + 14)
            y = Y0 + 52 + r * (bh + 12)
            iy = p.kutu(x, y, cw, bh, AYLAR[i])
            p.cizgiler(x + 12, iy, cw - 24, bh - (iy - y) - 4, 20)
        self.bitir("özel günler")

    def hedefler(self):
        p = self.p
        self.basla("hedefler", sol="hedefler")
        self.sayfa_basligi(LX0, LX1, "Yıllık Hedefler", f"{YIL} yılında neleri başarmak istiyorum?")
        alanlar = ["Kişisel", "Sağlık", "Kariyer / Okul", "Finans", "İlişkiler",
                   "Öğrenme", "Ev", "Seyahat"]
        for i, a in enumerate(alanlar):
            half, k = divmod(i, 4)
            x0, x1 = [(LX0, LX1), (RX0, RX1)][half]
            top = Y0 + 66 if half == 0 else Y0 + 10
            bh = (Y1 - top - 3 * 12) / 4
            y = top + k * (bh + 12)
            iy = p.kutu(x0, y, x1 - x0, bh, a)
            p.checklist(x0 + 14, iy - 4, x1 - x0 - 28, bh - (iy - y), 22)
        for i in range(4):
            p.button(RX1 - 4 * 62 + i * 62 + 4, Y1 + 8, 56, 16, f"Hedef {i + 1}",
                     f"hedef{i + 1}", 7)
        self.bitir()

    def vizyon(self):
        p = self.p
        self.basla("vizyon", sol="takvim")
        self.sayfa_basligi(LX0, LX1, "Vizyon Panosu", "fotoğraf, çıkartma ve sözlerini buraya yapıştır")
        for x0, x1, top in [(LX0, LX1, Y0 + 66), (RX0, RX1, Y0 + 10)]:
            w = x1 - x0
            h = Y1 - top
            g = 12
            # farklı boyutlu kolaj çerçeveleri
            plan = [(0, 0, .58, .4), (.58, 0, .42, .22), (.58, .22, .42, .18),
                    (0, .4, .35, .3), (.35, .4, .65, .3), (0, .7, .5, .3),
                    (.5, .7, .5, .3)]
            for (a, b, cw, ch) in plan:
                p.rect(x0 + a * w + g / 2, top + b * h + g / 2, cw * w - g, ch * h - g,
                       r=10, stroke=CIZGI, fill=HexColor("#FAF9FB"))
        self.bitir("vizyon panosu")

    def ozet(self):
        p = self.p
        self.basla("ozet", sol="takvim")
        self.sayfa_basligi(LX0, LX1, "Yılın Özeti")
        sorular = ["Bu yılın en güzel anı", "En çok gurur duyduğum şey",
                   "Öğrendiğim en önemli ders", "Bu yıl tanıştığım insanlar",
                   "Gittiğim yerler", "Bırakmak istediklerim"]
        top = Y0 + 52
        bh = (Y1 - top - 2 * 12) / 3
        for i, s in enumerate(sorular):
            half, k = divmod(i, 3)
            x0, x1 = [(LX0, LX1), (RX0, RX1)][half]
            t = top if half == 0 else Y0 + 10
            bh2 = (Y1 - t - 2 * 12) / 3
            y = t + k * (bh2 + 12)
            iy = p.kutu(x0, y, x1 - x0, bh2, s)
            p.cizgiler(x0 + 14, iy, x1 - x0 - 28, bh2 - (iy - y) - 4, 22)
        self.bitir("yılın özeti")

    def mektup(self):
        p = self.p
        self.basla("mektup", sol="takvim")
        self.sayfa_basligi(LX0, LX1, "Kendime Mektup", f"31 Aralık {YIL}'de okunacak")
        p.text(LX0 + 10, Y0 + 86, "Sevgili ben,", 12, "L", p.ana)
        p.cizgiler(LX0, Y0 + 92, LX1 - LX0, Y1 - Y0 - 92, 26)
        p.cizgiler(RX0, Y0, RX1 - RX0, Y1 - Y0 - 40, 26)
        p.text(RX1 - 10, Y1 - 10, "tarih: ____ / ____ / ________", 9, "L", SOLUK, "r")
        self.bitir("kendime mektup")

    def dogum(self):
        p = self.p
        self.basla("dogum", sol="takvim")
        self.sayfa_basligi(LX0, LX1, "Doğum Günleri")
        for half, (x0, x1) in enumerate([(LX0, LX1), (RX0, RX1)]):
            top = Y0 + 52 if half == 0 else Y0 + 10
            cw = (x1 - x0 - 12) / 2
            bh = (Y1 - top - 2 * 12) / 3
            for k in range(6):
                m = half * 6 + k
                r, col = divmod(k, 2)
                x = x0 + col * (cw + 12)
                y = top + r * (bh + 12)
                iy = p.kutu(x, y, cw, bh, AYLAR[m])
                p.cizgiler(x + 12, iy, cw - 24, bh - (iy - y) - 4, 22)
        self.bitir("doğum günleri")

    # ------------------------------------------------------------ aylık
    def aylik(self, m):
        p = self.p
        self.basla(f"m{m:02d}", sag=f"m{m:02d}")
        sb = 156
        # kenar sütun
        x, w = LX0, sb
        p.rect(x, Y0, w, 38, r=10, fill=HexColor(AY_RENK[m - 1]), stroke=None)
        p.text(x + w / 2, Y0 + 25, AYLAR[m - 1], 17, "S", YAZI, "c")
        y = Y0 + 48
        kalan = Y1 - y - 3 * 24 - 4
        parcalar = [("Önemliler", .2, "c"), ("Hedefler", .2, "k"),
                    ("Yapılacaklar", .36, "k"), ("Notlar", .24, "n")]
        for s, oran, tur in parcalar:
            bh = kalan * oran - 8
            iy = p.kutu(x, y, w, bh, s)
            if tur == "k":
                p.checklist(x + 10, iy - 4, w - 20, bh - (iy - y), 20)
            elif tur == "c":
                p.cizgiler(x + 10, iy, w - 20, bh - (iy - y) - 2, 20)
            else:
                p.noktalar(x + 6, iy - 4, w - 12, bh - (iy - y), 14)
            y += bh + 8
        ilk_hafta = hafta_no(dt.date(YIL, m, 1))
        for s, d in [("Alışkanlık Takibi", f"ma{m:02d}"), ("Aylık Bütçe", f"mb{m:02d}"),
                     ("Haftalık Plan", f"w{ilk_hafta:02d}")]:
            p.button(x, y, w, 19, s, d, 8)
            y += 24
        # takvim ızgarası
        satirlar = ay_haftalari(m)
        n = len(satirlar)
        gx0 = LX0 + sb + 14
        cw_l = (LX1 - gx0) / 3
        cw_r = (RX1 - 26 - RX0) / 4
        bas_y = Y0 + 4
        gy0 = bas_y + 26
        rh = (Y1 - gy0) / n

        def kolon_x(i):
            return gx0 + i * cw_l if i < 3 else RX0 + (i - 3) * cw_r

        def kolon_w(i):
            return cw_l if i < 3 else cw_r

        for i, g in enumerate(GUNLER):
            p.text(kolon_x(i) + kolon_w(i) / 2, bas_y + 14, g, 8.5, "M", SOLUK, "c")
        for x0, x1 in [(gx0, LX1), (RX0, RX1 - 26)]:
            p.line(x0, gy0, x1, gy0, CIZGI, 0.8)
        for r, satir in enumerate(satirlar):
            yy = gy0 + r * rh
            for x0, x1 in [(gx0, LX1), (RX0, RX1 - 26)]:
                p.line(x0, yy + rh, x1, yy + rh, CIZGI, 0.6)
            for i, g in enumerate(satir):
                cx = kolon_x(i)
                cwi = kolon_w(i)
                if i not in (0, 3):
                    p.line(cx, yy + 4, cx, yy + rh - 4, CIZGI_ACIK, 0.6)
                if g.month != m:
                    p.rect(cx + 3, yy + 3, cwi - 6, rh - 6, r=6, stroke=None,
                           fill=HexColor("#F8F7FA"))
                    continue
                oz = OZEL.get((g.month, g.day))
                renk = p.ana if (oz and oz[1]) else (SOLUK if i >= 5 else YAZI)
                p.text(cx + 8, yy + 16, str(g.day), 10, "M", renk)
                if oz:
                    p.text(cx + 8, yy + 29, oz[0], 6.3, "R", p.ana, maxw=cwi - 14)
                p.link(cx, yy, cwi, 22, gun_id(g))
            # hafta düğmesi
            hn = hafta_no(satir[0])
            bx = RX1 - 22
            p.rect(bx, yy + rh / 2 - 22, 22, 44, r=8, stroke=None,
                   fill=HexColor(AY_RENK[m - 1]))
            c = self.c
            c.saveState()
            c.translate(bx + 11, H - (yy + rh / 2))
            c.rotate(-90)
            c.setFont("M", 7.5)
            c.setFillColor(YAZI)
            c.drawCentredString(0, -2.5, f"H{hn}")
            c.restoreState()
            p.link(bx, yy + rh / 2 - 22, 22, 44, f"w{hn:02d}")
        self.bitir(f"{AYLAR[m - 1]} · aylık plan")

    def aylik_aliskanlik(self, m):
        p = self.p
        self.basla(f"ma{m:02d}", sag=f"m{m:02d}")
        gun = (dt.date(YIL + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)).day
        y = self.sayfa_basligi(LX0, LX1, f"{AYLAR[m - 1]} · Alışkanlıklar")
        p.button(RX1 - 92, Y0 + 6, 92, 18, "‹ Aylık Plan", f"m{m:02d}", 8)
        # tablo iki yarıya: sol 1-15, sağ 16-son
        satir = 16
        for half, (x0, x1, d0, d1) in enumerate([(LX0, LX1, 1, 15), (RX0, RX1, 16, gun)]):
            top = y if half == 0 else Y0 + 48 - 6
            ad_w = 130 if half == 0 else 0
            gx = x0 + ad_w
            n = d1 - d0 + 1
            cw = (x1 - gx) / (16 if half else 15)
            rh = 24
            h = 22 + satir * rh
            p.rect(x0, top, x1 - x0, h + 8, r=10)
            if half == 0:
                p.text(x0 + 12, top + 17, "ALIŞKANLIK", 6.8, "M", SOLUK)
            for k in range(n):
                g = dt.date(YIL, m, d0 + k)
                cx = gx + k * cw + cw / 2
                p.text(cx, top + 12, GUN_KISA[g.weekday()], 5.8, "M", SOLUK, "c")
                p.text(cx, top + 21, str(d0 + k), 7, "M", YAZI, "c")
                p.link(gx + k * cw, top + 2, cw, 22, gun_id(g))
            for r in range(satir):
                yy = top + 26 + r * rh
                if half == 0:
                    p.line(x0 + 10, yy + rh - 3, gx - 6, yy + rh - 3, CIZGI_ACIK)
                for k in range(n):
                    cx = gx + k * cw + cw / 2
                    p.daire(cx, yy + rh / 2, min(cw, rh) * 0.3, stroke=CIZGI_ACIK)
            # alt: ruh hali satırı
            yy = top + h + 22
            p.rect(x0, yy, x1 - x0, 60, r=10)
            if half == 0:
                p.text(x0 + 12, yy + 34, "RUH HALİ", 6.8, "M", SOLUK)
            for k in range(n):
                cx = gx + k * cw + cw / 2
                p.surat(cx, yy + 30, min(cw * 0.34, 10), 0)
            yy += 74
            # notlar / değerlendirme
            iy = p.kutu(x0, yy, x1 - x0, Y1 - yy,
                        "Bu ay neler iyi gitti?" if half == 0 else "Gelecek ay neyi değiştireceğim?")
            p.cizgiler(x0 + 14, iy, x1 - x0 - 28, Y1 - iy - 4, 22)
        self.bitir(f"{AYLAR[m - 1]} · alışkanlık takibi")

    def aylik_butce(self, m):
        p = self.p
        self.basla(f"mb{m:02d}", sag=f"m{m:02d}")
        y = self.sayfa_basligi(LX0, LX1, f"{AYLAR[m - 1]} · Bütçe")
        p.button(RX1 - 92, Y0 + 6, 92, 18, "‹ Aylık Plan", f"m{m:02d}", 8)
        # özet kartları
        kw = (LX1 - LX0 - 3 * 10) / 4
        for i, s in enumerate(["Gelir", "Gider", "Birikim", "Kalan"]):
            x = LX0 + i * (kw + 10)
            p.rect(x, y, kw, 56, r=10, stroke=None,
                   fill=HexColor(AY_RENK[(m - 1 + i * 3) % 12]))
            p.text(x + kw / 2, y + 18, s.upper(), 7, "M", YAZI, "c")
            p.line(x + 14, y + 42, x + kw - 14, y + 42, HexColor("#FFFFFF"), 1)
        y += 70
        h1 = 150
        p.tablo(LX0, y, LX1 - LX0, h1, [("Gelir kaynağı", 3), ("Tarih", 1.2), ("Tutar", 1.5)])
        y += h1 + 12
        p.tablo(LX0, y, LX1 - LX0, Y1 - y,
                [("Sabit gider", 3), ("Son ödeme", 1.2), ("Tutar", 1.3), ("Bitti", .6)])
        # sağ
        y = Y0 + 34
        h2 = 426
        p.tablo(RX0, y, RX1 - RX0, h2,
                [("Tarih", 1), ("Harcama", 2.8), ("Kategori", 1.6), ("Tutar", 1.3)])
        y += h2 + 12
        cw = (RX1 - RX0 - 12) / 2
        iy = p.kutu(RX0, y, cw, Y1 - y, "Birikim")
        p.checklist(RX0 + 12, iy - 4, cw - 24, Y1 - iy, 22)
        iy = p.kutu(RX0 + cw + 12, y, cw, Y1 - y, "Notlar")
        p.cizgiler(RX0 + cw + 24, iy, cw - 24, Y1 - iy - 4, 22)
        self.bitir(f"{AYLAR[m - 1]} · bütçe")

    # ------------------------------------------------------------ haftalık
    def haftalik(self, n):
        p = self.p
        pzt = hafta_pazartesi(n)
        pzr = pzt + dt.timedelta(days=6)
        ref = pzt + dt.timedelta(days=3)
        ay = ref.month if ref.year == YIL else (1 if ref.year > YIL else 12)
        if ref.year != YIL:
            ay = 1 if n == 1 else 12
        self.basla(f"w{n:02d}", sag=f"m{ay:02d}")
        sb = 156
        x, w = LX0, sb
        p.rect(x, Y0, w, 50, r=10, fill=HexColor(AY_RENK[ay - 1]), stroke=None)
        p.text(x + w / 2, Y0 + 22, f"Hafta {n}", 15, "S", YAZI, "c")
        p.text(x + w / 2, Y0 + 39, f"{kisa_tarih(pzt)} – {kisa_tarih(pzr)}", 8, "R",
               YAZI, "c")
        # gezinme
        if n > 1:
            p.button(x, Y0 + 58, w / 2 - 4, 17, "‹ önceki", f"w{n - 1:02d}", 7.5)
        if n < HAFTA_SAYI:
            p.button(x + w / 2 + 4, Y0 + 58, w / 2 - 4, 17, "sonraki ›", f"w{n + 1:02d}", 7.5)
        y = Y0 + 86
        p.rect(x, y, w, 150, r=10)
        p.mini_takvim(x + 8, y + 6, w - 16, ay)
        y += 160
        iy = p.kutu(x, y, w, 120, "Haftanın odağı")
        p.cizgiler(x + 10, iy, w - 20, 120 - (iy - y) - 2, 20)
        y += 130
        iy = p.kutu(x, y, w, 56, "Su takibi")
        for k in range(8):
            p.bardak(x + 14 + k * 17, iy + 2)
        y += 66
        hb = Y1 - y
        iy = p.kutu(x, y, w, hb, "Alışkanlıklar")
        cw = (w - 20 - 50) / 7
        for i, g in enumerate(GUN_KISA):
            p.text(x + 60 + i * cw + cw / 2, iy + 2, g, 5.8, "M", SOLUK, "c")
        yy = iy + 10
        while yy + 18 < Y1:
            p.line(x + 10, yy + 14, x + 56, yy + 14, CIZGI_ACIK)
            for i in range(7):
                p.daire(x + 60 + i * cw + cw / 2, yy + 8, 4, stroke=CIZGI_ACIK)
            yy += 19
        # gün kolonları
        gx0 = LX0 + sb + 14
        cw_l = (LX1 - gx0) / 3
        cw_r = (RX1 - RX0) / 4
        alt = Y0 + 520
        for i in range(7):
            g = pzt + dt.timedelta(days=i)
            if i < 3:
                cx, cwi = gx0 + i * cw_l, cw_l
            else:
                cx, cwi = RX0 + (i - 3) * cw_r, cw_r
            icinde = g.year == YIL
            hdr = HexColor(AY_RENK[g.month - 1]) if icinde else HexColor("#F3F2F5")
            p.rect(cx + 3, Y0, cwi - 6, 38, r=9, stroke=None, fill=hdr)
            p.text(cx + 12, Y0 + 25, str(g.day), 15, "S", YAZI)
            p.text(cx + 38, Y0 + 17, GUNLER[i], 8, "M", YAZI, maxw=cwi - 48)
            p.text(cx + 38, Y0 + 29, AYLAR[g.month - 1], 7, "L", YAZI)
            if icinde:
                p.link(cx + 3, Y0, cwi - 6, 38, gun_id(g))
                oz = OZEL.get((g.month, g.day))
                if oz:
                    p.text(cx + 8, Y0 + 52, oz[0], 6.5, "M", p.ana, maxw=cwi - 14)
            p.cizgiler(cx + 8, Y0 + 56, cwi - 16, alt - Y0 - 56, 22)
            if i not in (0, 3):
                p.line(cx, Y0 + 46, cx, alt, CIZGI_ACIK)
        # alt satır
        y = alt + 12
        iy = p.kutu(gx0, y, LX1 - gx0, Y1 - y, "Öncelikler")
        p.checklist(gx0 + 14, iy - 4, LX1 - gx0 - 28, Y1 - iy, 22)
        cw = (RX1 - RX0 - 12) / 2
        iy = p.kutu(RX0, y, cw, Y1 - y, "Yapılacaklar")
        p.checklist(RX0 + 14, iy - 4, cw - 28, Y1 - iy, 22)
        iy = p.kutu(RX0 + cw + 12, y, cw, Y1 - y, "Notlar")
        p.noktalar(RX0 + cw + 18, iy - 4, cw - 12, Y1 - iy, 16)
        self.bitir(f"hafta {n}")

    # ------------------------------------------------------------ günlük
    def gunluk(self, g):
        p = self.p
        self.basla(gun_id(g), sag=f"m{g.month:02d}")
        m = g.month
        sb = 170
        x, w = LX0, sb
        p.rect(x, Y0, w, 72, r=10, fill=HexColor(AY_RENK[m - 1]), stroke=None)
        p.text(x + 16, Y0 + 52, str(g.day), 38, "S", YAZI)
        p.text(x + 82, Y0 + 30, AYLAR[m - 1], 12, "M", YAZI)
        p.text(x + 82, Y0 + 47, GUNLER[g.weekday()], 9, "R", YAZI)
        p.text(x + 82, Y0 + 61, f"{g.timetuple().tm_yday}. gün", 7, "L", YAZI)
        y = Y0 + 82
        p.rect(x, y, w, 150, r=10)
        p.mini_takvim(x + 8, y + 6, w - 16, m, vurgu=g)
        y += 160
        iy = p.kutu(x, y, w, 96, "Günün öncelikleri")
        for k in range(3):
            yy = iy + 8 + k * 22
            p.text(x + 14, yy + 4, str(k + 1), 8, "M", p.ana)
            p.line(x + 26, yy + 6, x + w - 12, yy + 6, CIZGI_ACIK)
        y += 106
        iy = p.kutu(x, y, w, 52, "Ruh hali")
        for k in range(5):
            p.surat(x + 22 + k * ((w - 44) / 4), iy + 10, 9, k - 2)
        y += 62
        iy = p.kutu(x, y, w, 52, "Su takibi")
        for k in range(8):
            p.bardak(x + 16 + k * 18.5, iy + 1)
        y += 62
        iy = p.kutu(x, y, w, 58, "Uyku")
        p.text(x + 14, iy + 8, "yattım", 7.5, "L", SOLUK)
        p.line(x + 50, iy + 9, x + w - 14, iy + 9, CIZGI_ACIK)
        p.text(x + 14, iy + 26, "kalktım", 7.5, "L", SOLUK)
        p.line(x + 50, iy + 27, x + w - 14, iy + 27, CIZGI_ACIK)
        y += 68
        iy = p.kutu(x, y, w, Y1 - y, "Şükran")
        p.cizgiler(x + 12, iy, w - 24, Y1 - iy - 2, 20)
        # saatler
        sx0 = LX0 + sb + 16

        def saat_kolon(x0, x1, saatler):
            rh = (Y1 - Y0) / len(saatler)
            for k, s in enumerate(saatler):
                yy = Y0 + k * rh
                p.text(x0, yy + 14, f"{s:02d}:00", 8, "M", SOLUK)
                p.line(x0 + 40, yy + rh, x1, yy + rh, CIZGI, 0.6)
                p.line(x0 + 40, yy + rh / 2, x1, yy + rh / 2, CIZGI_ACIK, 0.5,
                       dash=(1.5, 2.5))

        saat_kolon(sx0, LX1, list(range(6, 15)))
        sb2 = 200
        saat_kolon(RX0, RX1 - sb2 - 16, list(range(15, 24)))
        # sağ kenar
        x = RX1 - sb2
        w = sb2
        once = g - dt.timedelta(days=1)
        sonra = g + dt.timedelta(days=1)
        bw = (w - 8) / 2
        if once.year == YIL:
            p.button(x, Y0, bw, 18, "‹ önceki gün", gun_id(once), 7.5)
        if sonra.year == YIL:
            p.button(x + bw + 8, Y0, bw, 18, "sonraki gün ›", gun_id(sonra), 7.5)
        hn = hafta_no(g)
        p.button(x, Y0 + 24, bw, 18, f"Hafta {hn}", f"w{hn:02d}", 7.5)
        p.button(x + bw + 8, Y0 + 24, bw, 18, AYLAR[m - 1], f"m{m:02d}", 7.5)
        y = Y0 + 52
        oz = OZEL.get((g.month, g.day))
        if oz:
            p.rect(x, y, w, 24, r=12, stroke=None, fill=p.acik)
            p.text(x + w / 2, y + 15.5, oz[0], 8, "M", p.ana, "c", maxw=w - 16)
            y += 32
        hh = (Y1 - y) * 0.55
        iy = p.kutu(x, y, w, hh, "Yapılacaklar")
        p.checklist(x + 12, iy - 4, w - 24, hh - (iy - y), 22)
        y += hh + 10
        iy = p.kutu(x, y, w, Y1 - y, "Notlar")
        p.noktalar(x + 6, iy - 4, w - 12, Y1 - iy, 16)
        self.bitir(f"{g.day} {AYLAR[m - 1]} {YIL}")

    # ------------------------------------------------------------ alışkanlık bölümü
    def ruhhali(self):
        p = self.p
        self.basla("ruhhali", sol="ruhhali")
        self.sayfa_basligi(LX0, LX1, "Yıllık Ruh Hali", "her güne bir renk ver")
        top = Y0 + 62
        gx = LX0 + 26
        cw = (LX1 - gx) / 12
        rh = (Y1 - top - 18) / 31
        for i in range(12):
            p.text(gx + i * cw + cw / 2, top + 10, AY_KISA[i], 7, "M", SOLUK, "c")
        for d in range(1, 32):
            yy = top + 16 + (d - 1) * rh
            p.text(LX0 + 16, yy + rh / 2 + 2.5, str(d), 6.5, "R", SOLUK, "r")
            for i in range(12):
                try:
                    g = dt.date(YIL, i + 1, d)
                except ValueError:
                    continue
                p.rect(gx + i * cw + 1.5, yy + 1, cw - 3, rh - 2, r=2.5, stroke=CIZGI_ACIK, lw=0.6)
                p.link(gx + i * cw, yy, cw, rh, gun_id(g))
        # sağ: renk anahtarı + alışkanlıkların yıllık değerlendirmesi
        self.sayfa_basligi(RX0, RX1, "Renk Anahtarı")
        etiket = ["Harika", "Mutlu", "Sakin", "Yorgun", "Kaygılı", "Üzgün", "Sinirli", "Hasta"]
        y = Y0 + 56
        for i, s in enumerate(etiket):
            r, k = divmod(i, 2)
            xx = RX0 + k * ((RX1 - RX0) / 2)
            yy = y + r * 34
            p.rect(xx + 10, yy, 26, 22, r=5)
            p.surat(xx + 52, yy + 11, 9, 2 - min(i, 4))
            p.text(xx + 68, yy + 15, s, 9.5, "R")
        y += 4 * 34 + 16
        iy = p.kutu(RX0, y, RX1 - RX0, Y1 - y, "Yıl boyunca fark ettiklerim")
        p.cizgiler(RX0 + 14, iy, RX1 - RX0 - 28, Y1 - iy - 4, 24)
        self.bitir("ruh hali takibi")

    def aliskanlik_yil(self):
        p = self.p
        self.basla("aliskanlik_yil", sol="ruhhali")
        self.sayfa_basligi(LX0, LX1, "Yıllık Alışkanlık Takibi",
                           "her ay kaç gün yaptığını yaz ya da kutuyu boya")
        for half, (x0, x1) in enumerate([(LX0, LX1), (RX0, RX1)]):
            top = Y0 + 62 if half == 0 else Y0 + 10
            p.tablo(x0, top, x1 - x0, Y1 - top,
                    [("Alışkanlık", 3)] + [(AY_KISA[half * 6 + i], 1) for i in range(6)],
                    satir_h=30)
        self.bitir("yıllık alışkanlık")

    def uyku(self):
        p = self.p
        self.basla("uyku", sol="ruhhali")
        self.sayfa_basligi(LX0, LX1, "Uyku Takibi", "uyuduğun saatleri boya")
        saatler = [22, 23, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        for half, (x0, x1) in enumerate([(LX0, LX1), (RX0, RX1)]):
            top = Y0 + 62 if half == 0 else Y0 + 10
            gx = x0 + 34
            cw = (x1 - gx - 40) / len(saatler)
            for i, s in enumerate(saatler):
                p.text(gx + i * cw + cw / 2, top + 10, f"{s:02d}", 7, "M", SOLUK, "c")
            p.text(x1 - 20, top + 10, "saat", 7, "M", SOLUK, "c")
            rh = (Y1 - top - 18) / 16
            for d in range(16):
                gun = half * 16 + d + 1
                if gun > 31:
                    break
                yy = top + 16 + d * rh
                p.text(x0 + 20, yy + rh / 2 + 3, str(gun), 7.5, "R", SOLUK, "r")
                for i in range(len(saatler)):
                    p.rect(gx + i * cw + 1, yy + 1.5, cw - 2, rh - 3, r=3, stroke=CIZGI_ACIK, lw=0.6)
                p.line(x1 - 34, yy + rh - 4, x1 - 6, yy + rh - 4, CIZGI_ACIK)
        p.text(RX1, Y1 + 12, "ay: ______________", 8, "L", SOLUK, "r")
        self.bitir("uyku takibi")

    def meydan(self, dest, gun, ad):
        p = self.p
        self.basla(dest, sol="ruhhali")
        self.sayfa_basligi(LX0, LX1, ad)
        y = Y0 + 52
        for s in ["Meydan okumam", "Neden?", "Başlangıç tarihi", "Ödülüm"]:
            iy = p.kutu(LX0, y, LX1 - LX0, 86 if s in ("Meydan okumam", "Neden?") else 54, s)
            hh = 86 if s in ("Meydan okumam", "Neden?") else 54
            p.cizgiler(LX0 + 14, iy, LX1 - LX0 - 28, hh - (iy - y) - 2, 22)
            y += hh + 12
        iy = p.kutu(LX0, y, LX1 - LX0, Y1 - y, "Notlar")
        p.cizgiler(LX0 + 14, iy, LX1 - LX0 - 28, Y1 - iy - 4, 22)
        kol = 5 if gun <= 30 else 10
        sat = (gun + kol - 1) // kol
        w = RX1 - RX0
        cw = w / kol
        rh = min((Y1 - Y0 - 20) / sat, cw)
        oy = Y0 + (Y1 - Y0 - rh * sat) / 2
        for i in range(gun):
            r, k = divmod(i, kol)
            cx = RX0 + k * cw + cw / 2
            cy = oy + r * rh + rh / 2
            rr = min(cw, rh) * 0.38
            p.daire(cx, cy, rr, stroke=CIZGI)
            p.text(cx, cy + 3, str(i + 1), 7 if gun > 30 else 10, "M", SOLUK, "c")
        self.bitir(ad.lower())

    def okuma(self):
        p = self.p
        self.basla("okuma", sol="ruhhali")
        self.sayfa_basligi(LX0, LX1, "Okuma Takibi", "her gün kaç sayfa okudun?")
        self._takvim_izgara(LX0, LX1, Y0 + 62, "sayfa")
        self.sayfa_basligi(RX0, RX1, "Okuma Hedefleri")
        y = Y0 + 52
        p.tablo(RX0, y, RX1 - RX0, Y1 - y, [("Ay", 1), ("Hedef", 1), ("Okunan", 1), ("Kitap", 3)],
                satir_h=(Y1 - y - 24) / 12)
        rh = (Y1 - y - 24) / 12
        for i in range(12):
            p.text(RX0 + 12, y + 24 + i * rh + rh / 2 + 3, AYLAR[i], 8, "R")
        self.bitir("okuma takibi")

    def _takvim_izgara(self, x0, x1, top, birim):
        p = self.p
        gx = x0 + 26
        cw = (x1 - gx) / 12
        rh = (Y1 - top - 18) / 31
        for i in range(12):
            p.text(gx + i * cw + cw / 2, top + 10, AY_KISA[i], 7, "M", SOLUK, "c")
        for d in range(1, 32):
            yy = top + 16 + (d - 1) * rh
            p.text(x0 + 16, yy + rh / 2 + 2.5, str(d), 6.5, "R", SOLUK, "r")
            for i in range(12):
                try:
                    dt.date(YIL, i + 1, d)
                except ValueError:
                    continue
                p.rect(gx + i * cw + 1.5, yy + 1, cw - 3, rh - 2, r=2.5, stroke=CIZGI_ACIK, lw=0.6)

    # ------------------------------------------------------------ finans
    def butce_yil(self):
        p = self.p
        self.basla("butce_yil", sol="butce_yil")
        self.sayfa_basligi(LX0, LX1, "Yıllık Bütçe Özeti")
        y = Y0 + 52
        rh = (Y1 - y - 24 - 30) / 12
        p.tablo(LX0, y, LX1 - LX0, Y1 - y,
                [("Ay", 1.3), ("Gelir", 1), ("Gider", 1), ("Birikim", 1), ("Fark", 1)],
                satir_h=rh)
        for i in range(12):
            yy = y + 24 + i * rh
            p.text(LX0 + 12, yy + rh / 2 + 3, AYLAR[i], 8.5, "R")
            p.link(LX0, yy, 80, rh, f"mb{i + 1:02d}")
        p.text(LX0 + 12, Y1 - 10, "TOPLAM", 7.5, "M", p.ana)
        self.sayfa_basligi(RX0, RX1, "Yıllık Finans Hedefleri")
        y = Y0 + 52
        for s, h in [("Gelir hedefim", 70), ("Birikim hedefim", 70), ("Azaltmak istediğim harcamalar", 150)]:
            iy = p.kutu(RX0, y, RX1 - RX0, h, s)
            p.cizgiler(RX0 + 14, iy, RX1 - RX0 - 28, h - (iy - y) - 2, 22)
            y += h + 12
        # basit grafik ızgarası
        iy = p.kutu(RX0, y, RX1 - RX0, Y1 - y, "Birikim grafiği")
        gx = RX0 + 30
        gw = RX1 - RX0 - 46
        gh = Y1 - iy - 26
        p.kareler(gx, iy, gw, gh, gw / 24)
        for i in range(12):
            p.text(gx + (i + 0.5) * gw / 12, Y1 - 10, AY_KISA[i], 6.5, "R", SOLUK, "c")
        self.bitir("yıllık bütçe")

    def tablo_sayfa(self, dest, sol, baslik, sutunlar, alt=None, rh=26, sag_baslik=None):
        p = self.p
        self.basla(dest, sol=sol)
        self.sayfa_basligi(LX0, LX1, baslik, alt)
        top = Y0 + (62 if alt else 52)
        p.tablo(LX0, top, LX1 - LX0, Y1 - top, sutunlar, satir_h=rh)
        if sag_baslik:
            self.sayfa_basligi(RX0, RX1, sag_baslik)
            t2 = Y0 + 52
        else:
            t2 = top
        p.tablo(RX0, t2, RX1 - RX0, Y1 - t2, sutunlar, satir_h=rh)
        self.bitir(baslik.lower())

    def birikim(self):
        p = self.p
        self.basla("birikim", sol="butce_yil")
        self.sayfa_basligi(LX0, LX1, "Birikim Hedefleri", "her kutu bir adım; doldukça boya")
        for i in range(4):
            half, k = divmod(i, 2)
            x0, x1 = [(LX0, LX1), (RX0, RX1)][half]
            top = Y0 + 62 if half == 0 else Y0 + 10
            bh = (Y1 - top - 12) / 2
            y = top + k * (bh + 12)
            p.kutu(x0, y, x1 - x0, bh)
            p.text(x0 + 16, y + 24, "Hedef:", 8.5, "M", SOLUK)
            p.line(x0 + 56, y + 26, x1 - 150, y + 26, CIZGI_ACIK)
            p.text(x1 - 140, y + 24, "Tutar:", 8.5, "M", SOLUK)
            p.line(x1 - 104, y + 26, x1 - 16, y + 26, CIZGI_ACIK)
            # 50 kutu
            gw = x1 - x0 - 32
            cw = gw / 10
            ch = (bh - 60) / 5
            for r in range(5):
                for c_ in range(10):
                    p.rect(x0 + 16 + c_ * cw + 2, y + 40 + r * ch + 2, cw - 4, ch - 4, r=5,
                           stroke=CIZGI_ACIK)
                    p.text(x0 + 16 + c_ * cw + cw / 2, y + 40 + r * ch + ch / 2 + 3,
                           f"%{(r * 10 + c_ + 1) * 2}", 6.5, "L", CIZGI, "c")
        self.bitir("birikim hedefleri")

    # ------------------------------------------------------------ sağlık
    def saglik(self):
        p = self.p
        self.basla("saglik", sol="saglik")
        self.sayfa_basligi(LX0, LX1, "Sağlık Takibi")
        y = Y0 + 52
        p.tablo(LX0, y, LX1 - LX0, 300, [("Tarih", 1), ("Doktor / Bölüm", 2), ("Not", 2.4)])
        p.text(LX0 + 12, y - 6, "", 1)
        y += 312
        p.tablo(LX0, y, LX1 - LX0, Y1 - y, [("İlaç / Vitamin", 2), ("Doz", 1), ("Saat", 1), ("Başlangıç", 1.2)])
        self.sayfa_basligi(RX0, RX1, "Bilgilerim")
        y = Y0 + 52
        for s in ["Kan grubu", "Alerjiler", "Kronik durumlar", "Aile hekimi", "Acil durumda aranacak"]:
            p.text(RX0 + 4, y + 14, s, 9, "M", SOLUK)
            p.line(RX0 + 150, y + 16, RX1, y + 16, CIZGI_ACIK)
            y += 30
        y += 10
        iy = p.kutu(RX0, y, RX1 - RX0, Y1 - y, "Belirtiler ve notlar")
        p.cizgiler(RX0 + 14, iy, RX1 - RX0 - 28, Y1 - iy - 4, 22)
        self.bitir("sağlık takibi")

    def kilo(self):
        p = self.p
        self.basla("kilo", sol="saglik")
        self.sayfa_basligi(LX0, LX1, "Kilo Takibi")
        y = Y0 + 52
        p.text(LX0, y + 12, "Başlangıç: ________   Hedef: ________", 9, "R", SOLUK)
        y += 28
        p.kareler(LX0 + 30, y, LX1 - LX0 - 30, Y1 - y - 20, (LX1 - LX0 - 30) / 24)
        for i in range(12):
            p.text(LX0 + 30 + (i + 0.5) * (LX1 - LX0 - 30) / 12, Y1 - 6, AY_KISA[i], 6.5, "R", SOLUK, "c")
        self.sayfa_basligi(RX0, RX1, "Ölçüler")
        y = Y0 + 52
        p.tablo(RX0, y, RX1 - RX0, Y1 - y,
                [("Ay", 1.2), ("Kilo", 1), ("Bel", 1), ("Kalça", 1), ("Göğüs", 1), ("Kol", 1)],
                satir_h=(Y1 - y - 24) / 12)
        rh = (Y1 - y - 24) / 12
        for i in range(12):
            p.text(RX0 + 12, y + 24 + i * rh + rh / 2 + 3, AYLAR[i], 8, "R")
        self.bitir("kilo takibi")

    def yemek(self):
        p = self.p
        self.basla("yemek", sol="saglik")
        self.sayfa_basligi(LX0, LX1, "Haftalık Yemek Planı")
        y = Y0 + 52
        rh = (Y1 - y - 24) / 7
        p.tablo(LX0, y, LX1 - LX0, Y1 - y, [("Gün", 1), ("Kahvaltı", 2), ("Öğle", 2), ("Akşam", 2)],
                satir_h=rh)
        for i, g in enumerate(GUNLER):
            p.text(LX0 + 10, y + 24 + i * rh + rh / 2 + 3, g, 7.5, "R", maxw=60)
        self.sayfa_basligi(RX0, RX1, "Alışveriş Listesi")
        cw = (RX1 - RX0 - 12) / 2
        y = Y0 + 52
        for k, s in enumerate(["Manav", "Market", "Kasap / Şarküteri", "Diğer"]):
            r, c_ = divmod(k, 2)
            bh = (Y1 - y - 12) / 2
            xx = RX0 + c_ * (cw + 12)
            yy = y + r * (bh + 12)
            iy = p.kutu(xx, yy, cw, bh, s)
            p.checklist(xx + 12, iy - 4, cw - 24, bh - (iy - yy), 22)
        self.bitir("yemek planı")

    # ------------------------------------------------------------ hedef / proje
    def hedef(self, i):
        p = self.p
        self.basla(f"hedef{i}", sol="hedefler")
        self.sayfa_basligi(LX0, LX1, f"Hedef {i}")
        y = Y0 + 52
        for s, h in [("Hedefim", 70), ("Neden önemli?", 100), ("Başlangıç / bitiş", 50),
                     ("Engeller ve çözümler", 160)]:
            iy = p.kutu(LX0, y, LX1 - LX0, h, s)
            p.cizgiler(LX0 + 14, iy, LX1 - LX0 - 28, h - (iy - y) - 2, 22)
            y += h + 12
        iy = p.kutu(LX0, y, LX1 - LX0, Y1 - y, "Ödülüm")
        p.cizgiler(LX0 + 14, iy, LX1 - LX0 - 28, Y1 - iy - 2, 22)
        y = Y0 + 10
        p.tablo(RX0, y, RX1 - RX0, 470, [("Adım", 4), ("Tarih", 1.2), ("Bitti", .6)])
        y += 482
        iy = p.kutu(RX0, y, RX1 - RX0, Y1 - y, "İlerleme")
        bw = (RX1 - RX0 - 40) / 10
        for k in range(10):
            p.rect(RX0 + 20 + k * bw + 2, iy + 10, bw - 4, 34, r=6, stroke=CIZGI)
            p.text(RX0 + 20 + k * bw + bw / 2, iy + 58, f"%{(k + 1) * 10}", 7, "L", SOLUK, "c")
        self.bitir(f"hedef {i}")

    def proje(self, i):
        p = self.p
        self.basla(f"proje{i}", sol="proje1")
        self.sayfa_basligi(LX0, LX1, f"Proje {i}")
        y = Y0 + 52
        p.text(LX0, y + 12, "Proje adı:", 9, "M", SOLUK)
        p.line(LX0 + 70, y + 14, LX1, y + 14, CIZGI_ACIK)
        y += 30
        p.text(LX0, y + 12, "Başlangıç:", 9, "M", SOLUK)
        p.line(LX0 + 70, y + 14, LX0 + 220, y + 14, CIZGI_ACIK)
        p.text(LX0 + 250, y + 12, "Teslim:", 9, "M", SOLUK)
        p.line(LX0 + 300, y + 14, LX1, y + 14, CIZGI_ACIK)
        y += 34
        iy = p.kutu(LX0, y, LX1 - LX0, 120, "Amaç")
        p.cizgiler(LX0 + 14, iy, LX1 - LX0 - 28, 120 - (iy - y) - 2, 22)
        y += 132
        p.tablo(LX0, y, LX1 - LX0, Y1 - y, [("Görev", 3.5), ("Kimde", 1.3), ("Tarih", 1.2), ("Bitti", .6)])
        y = Y0 + 10
        cw = (RX1 - RX0 - 24) / 3
        for k, s in enumerate(["Yapılacak", "Devam ediyor", "Bitti"]):
            xx = RX0 + k * (cw + 12)
            p.rect(xx, y, cw, 30, r=10, stroke=None, fill=HexColor(AY_RENK[(k * 4 + i) % 12]))
            p.text(xx + cw / 2, y + 19, s, 9, "M", YAZI, "c")
            p.rect(xx, y + 38, cw, 400, r=10, stroke=CIZGI_ACIK)
        y += 450
        iy = p.kutu(RX0, y, RX1 - RX0, Y1 - y, "Notlar")
        p.noktalar(RX0 + 8, iy - 4, RX1 - RX0 - 16, Y1 - iy, 16)
        self.bitir(f"proje {i}")

    # ------------------------------------------------------------ okul / iş
    def ders(self):
        p = self.p
        self.basla("ders", sol="ders")
        self.sayfa_basligi(LX0, LX1, "Ders Programı")
        y = Y0 + 52
        rh = (Y1 - y - 24) / 10
        p.tablo(LX0, y, LX1 - LX0, Y1 - y, [("Saat", .8), ("Pzt", 1), ("Salı", 1), ("Çar", 1)], satir_h=rh)
        p.tablo(RX0, Y0 + 52, RX1 - RX0, Y1 - y,
                [("Per", 1), ("Cuma", 1), ("Cmt", 1), ("Pazar", 1)], satir_h=rh)
        self.sayfa_basligi(RX0, RX1, "")
        for i in range(10):
            p.text(LX0 + 10, y + 24 + i * rh + rh / 2 + 3, f"{i + 1}.", 8, "M", SOLUK)
        self.bitir("ders programı")

    def sinav(self):
        p = self.p
        self.basla("sinav", sol="ders")
        self.sayfa_basligi(LX0, LX1, "Sınav Takvimi")
        top = Y0 + 52
        p.tablo(LX0, top, LX1 - LX0, Y1 - top, [("Ders", 2), ("Tarih", 1), ("Konular", 2.5), ("Not", .8)], satir_h=30)
        self.sayfa_basligi(RX0, RX1, "Çalışma Planı")
        y = Y0 + 52
        cw = (RX1 - RX0) / 7
        for i, g in enumerate(GUN_KISA):
            p.text(RX0 + i * cw + cw / 2, y + 10, g, 8, "M", SOLUK, "c")
        bh = (Y1 - y - 20) / 5
        for r in range(5):
            for i in range(7):
                p.rect(RX0 + i * cw + 2, y + 18 + r * bh + 2, cw - 4, bh - 4, r=7, stroke=CIZGI_ACIK)
        self.bitir("sınav takvimi")

    def toplanti(self):
        p = self.p
        self.basla("toplanti", sol="ders")
        for x0, x1 in [(LX0, LX1), (RX0, RX1)]:
            self.sayfa_basligi(x0, x1, "Toplantı Notları")
            y = Y0 + 52
            for s in ["Konu", "Tarih / saat", "Katılımcılar"]:
                p.text(x0, y + 12, s, 8.5, "M", SOLUK)
                p.line(x0 + 90, y + 14, x1, y + 14, CIZGI_ACIK)
                y += 26
            y += 8
            iy = p.kutu(x0, y, x1 - x0, 340, "Notlar")
            p.cizgiler(x0 + 14, iy, x1 - x0 - 28, 340 - (iy - y) - 2, 22)
            y += 352
            iy = p.kutu(x0, y, x1 - x0, Y1 - y, "Aksiyonlar")
            p.checklist(x0 + 14, iy - 4, x1 - x0 - 28, Y1 - iy, 22)
        self.bitir("toplantı notları")

    # ------------------------------------------------------------ hobiler
    def puanli_liste(self, dest, baslik, sutunlar):
        p = self.p
        self.basla(dest, sol="film")
        self.sayfa_basligi(LX0, LX1, baslik)
        for x0, x1 in [(LX0, LX1), (RX0, RX1)]:
            top = Y0 + 52
            rh = 30
            p.tablo(x0, top, x1 - x0, Y1 - top, sutunlar + [("Puan", 1.4)], satir_h=rh)
            top_w = sum(a for _, a in sutunlar) + 1.4
            sx = x1 - (x1 - x0) * 1.4 / top_w
            sw = (x1 - x0) * 1.4 / top_w
            yy = top + 24
            while yy + rh <= Y1 + 1:
                for k in range(5):
                    self._yildiz(sx + sw / 2 + (k - 2) * 11, yy + rh / 2, 4)
                yy += rh
        self.sayfa_basligi(RX0, RX1, "")
        self.bitir(baslik.lower())

    def _yildiz(self, x, y, r):
        import math
        c = self.c
        c.setStrokeColor(CIZGI)
        c.setLineWidth(0.6)
        pth = c.beginPath()
        for i in range(10):
            a = math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            px, py = x + rr * math.cos(a), H - y + rr * math.sin(a)
            (pth.moveTo if i == 0 else pth.lineTo)(px, py)
        pth.close()
        c.drawPath(pth, stroke=1, fill=0)

    def kitaplik(self):
        p = self.p
        self.basla("kitaplik", sol="film")
        self.sayfa_basligi(LX0, LX1, f"{YIL} Kitaplığım", "her okuduğun kitap için bir sırtı boya ve adını yaz")
        import random
        rnd = random.Random(7)
        for half, (x0, x1) in enumerate([(LX0, LX1), (RX0, RX1)]):
            top = Y0 + 70 if half == 0 else Y0 + 20
            raf_h = (Y1 - top) / 4
            for r in range(4):
                taban = top + (r + 1) * raf_h - 6
                p.rect(x0, taban, x1 - x0, 7, r=2, stroke=None, fill=HexColor("#E7E2EC"))
                xx = x0 + 6
                while True:
                    bw = rnd.choice([24, 28, 32, 36])
                    bh = raf_h - 22 - rnd.choice([0, 10, 18, 26])
                    if xx + bw > x1 - 6:
                        break
                    p.rect(xx, taban - bh, bw - 3, bh, r=3, stroke=CIZGI)
                    xx += bw
        self.bitir("kitaplığım")

    def gezi(self):
        p = self.p
        self.basla("gezi", sol="film")
        self.sayfa_basligi(LX0, LX1, "Gezilecek Yerler")
        top = Y0 + 52
        p.tablo(LX0, top, LX1 - LX0, Y1 - top, [("Yer", 2.5), ("Ne zaman", 1.2), ("Bütçe", 1), ("Bitti", .6)], satir_h=28)
        self.sayfa_basligi(RX0, RX1, "Seyahat Planı")
        y = Y0 + 52
        for s in ["Nereye", "Tarihler", "Konaklama", "Ulaşım"]:
            p.text(RX0, y + 12, s, 8.5, "M", SOLUK)
            p.line(RX0 + 80, y + 14, RX1, y + 14, CIZGI_ACIK)
            y += 26
        y += 8
        cw = (RX1 - RX0 - 12) / 2
        bh = Y1 - y
        iy = p.kutu(RX0, y, cw, bh, "Valiz listesi")
        p.checklist(RX0 + 12, iy - 4, cw - 24, bh - (iy - y), 22)
        iy = p.kutu(RX0 + cw + 12, y, cw, bh, "Görülecekler")
        p.checklist(RX0 + cw + 24, iy - 4, cw - 24, bh - (iy - y), 22)
        self.bitir("gezilecek yerler")

    def favori(self):
        p = self.p
        self.basla("favori", sol="film")
        self.sayfa_basligi(LX0, LX1, f"{YIL} Favorilerim")
        konular = ["Film", "Dizi", "Kitap", "Şarkı", "Albüm", "Podcast", "Yemek", "Mekan",
                   "Uygulama", "Alışveriş", "Söz", "An"]
        for half, (x0, x1) in enumerate([(LX0, LX1), (RX0, RX1)]):
            top = Y0 + 52 if half == 0 else Y0 + 10
            cw = (x1 - x0 - 12) / 2
            bh = (Y1 - top - 2 * 12) / 3
            for k in range(6):
                r, col = divmod(k, 2)
                x = x0 + col * (cw + 12)
                y = top + r * (bh + 12)
                iy = p.kutu(x, y, cw, bh, konular[half * 6 + k])
                p.cizgiler(x + 12, iy, cw - 24, bh - (iy - y) - 4, 22)
        self.bitir("favorilerim")

    def hobi(self):
        p = self.p
        self.basla("hobi", sol="film")
        self.sayfa_basligi(LX0, LX1, "Diğer Hobilerim")
        for half, (x0, x1) in enumerate([(LX0, LX1), (RX0, RX1)]):
            top = Y0 + 52 if half == 0 else Y0 + 10
            bh = (Y1 - top - 12) / 2
            for k in range(2):
                y = top + k * (bh + 12)
                iy = p.kutu(x0, y, x1 - x0, bh, "Hobi: ____________")
                p.cizgiler(x0 + 14, iy, x1 - x0 - 28, bh - (iy - y) - 4, 22)
        self.bitir("diğer hobiler")

    # ------------------------------------------------------------ şablonlar
    def sablon(self, dest, ad, tur):
        p = self.p
        self.basla(dest, sol="s_nokta" if dest.startswith("s_") else "not1")
        for x0, x1 in [(LX0, LX1), (RX0, RX1)]:
            y = Y0
            if tur == "nokta":
                p.noktalar(x0, y, x1 - x0, Y1 - y, 18)
            elif tur == "cizgi":
                p.cizgiler(x0, y + 10, x1 - x0, Y1 - y - 10, 26)
            elif tur == "kare":
                p.kareler(x0, y, x1 - x0, Y1 - y, 18)
            elif tur == "liste":
                p.text(x0, y + 16, "Liste: ____________________", 10, "R", SOLUK)
                p.checklist(x0 + 4, y + 20, x1 - x0 - 4, Y1 - y - 20, 28)
            elif tur == "cornell":
                p.line(x0, y + 50, x1, y + 50, CIZGI, 0.8)
                p.text(x0, y + 20, "Konu:", 9, "M", SOLUK)
                p.text(x0, y + 40, "Tarih:", 9, "M", SOLUK)
                p.line(x0 + 120, y + 50, x0 + 120, Y1 - 120, CIZGI, 0.8)
                p.line(x0, Y1 - 120, x1, Y1 - 120, CIZGI, 0.8)
                p.text(x0 + 4, y + 66, "ANAHTAR KELİMELER", 6.5, "M", SOLUK)
                p.text(x0 + 4, Y1 - 106, "ÖZET", 6.5, "M", SOLUK)
                p.cizgiler(x0 + 130, y + 54, x1 - x0 - 130, Y1 - 120 - y - 56, 24)
            elif tur == "iki":
                h = (Y1 - y - 12) / 2
                for k in range(2):
                    p.rect(x0, y + k * (h + 12), x1 - x0, h, r=10)
            elif tur == "dort":
                w = (x1 - x0 - 12) / 2
                h = (Y1 - y - 12) / 2
                for k in range(4):
                    r, col = divmod(k, 2)
                    p.rect(x0 + col * (w + 12), y + r * (h + 12), w, h, r=10)
        self.bitir(ad)

    # ------------------------------------------------------------ üret
    def uret(self):
        self.kapak()
        self.icindekiler()
        self.takvim()
        self.ozel()
        self.hedefler()
        self.vizyon()
        self.ozet()
        self.mektup()
        self.dogum()
        self.puanli_liste("kitap", "Okuma Listesi · Okuduğum Kitaplar",
                          [("Kitap", 2.6), ("Yazar", 1.6), ("Bitiş", 1)])
        for i in range(1, 5):
            self.hedef(i)
        for m in range(1, 13):
            self.aylik(m)
            self.aylik_aliskanlik(m)
            self.aylik_butce(m)
            for n in range(1, HAFTA_SAYI + 1):
                pzt = hafta_pazartesi(n)
                ref = max(pzt, ILK)
                if ref.month == m and ref.year == YIL:
                    # haftaya ait günler: haftalık sayfadan hemen sonra
                    self.haftalik(n)
                    for k in range(7):
                        g = pzt + dt.timedelta(days=k)
                        if g.year == YIL:
                            self.gunluk(g)
        # alışkanlık
        self.ruhhali()
        self.aliskanlik_yil()
        self.uyku()
        self.meydan("g30", 30, "30 Gün Meydan Okuma")
        self.meydan("g100", 100, "100 Gün Meydan Okuma")
        self.okuma()
        # finans
        self.butce_yil()
        self.tablo_sayfa("harcama", "butce_yil", "Harcama Takibi",
                         [("Tarih", 1), ("Açıklama", 2.6), ("Kategori", 1.4), ("Tutar", 1.1)])
        self.birikim()
        self.tablo_sayfa("borc", "butce_yil", "Borç Takibi",
                         [("Kime / neye", 2.2), ("Toplam", 1), ("Ödenen", 1), ("Kalan", 1), ("Tarih", 1)])
        # sağlık
        self.saglik()
        self.tablo_sayfa("egzersiz", "saglik", "Egzersiz Takibi",
                         [("Tarih", 1), ("Egzersiz", 2.4), ("Süre", 1), ("Not", 1.6)])
        self.kilo()
        self.yemek()
        # proje
        for i in range(1, 5):
            self.proje(i)
        # okul / iş
        self.ders()
        self.tablo_sayfa("odev", "ders", "Ödev Takibi",
                         [("Ders", 1.5), ("Ödev", 3), ("Teslim", 1), ("Bitti", .6)])
        self.sinav()
        self.toplanti()
        # hobiler
        self.puanli_liste("film", "İzlediğim Filmler", [("Film", 3), ("Tür", 1.2), ("Tarih", 1)])
        self.puanli_liste("dizi", "İzlediğim Diziler", [("Dizi", 3), ("Sezon", 1), ("Platform", 1.3)])
        self.puanli_liste("podcast", "Dinlediğim Podcast'ler", [("Podcast", 2.5), ("Bölüm", 2), ("Tarih", 1)])
        self.gezi()
        self.favori()
        self.kitaplik()
        self.hobi()
        # şablonlar
        for d, ad, t in [("s_nokta", "noktalı", "nokta"), ("s_cizgi", "çizgili", "cizgi"),
                         ("s_kare", "kareli", "kare"), ("s_bos", "boş", "bos"),
                         ("s_liste", "yapılacaklar", "liste"), ("s_cornell", "cornell", "cornell"),
                         ("s_iki", "2 bölmeli", "iki"), ("s_dort", "4 bölmeli", "dort")]:
            self.sablon(d, ad, t)
        for i in range(1, 11):
            self.sablon(f"not{i}", f"notlar {i}", "cizgi" if i % 2 else "nokta")
        self.c.save()
        return self.sayfa




def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--renk", choices=list(TEMALAR), help="tek renk üret")
    ap.add_argument("--cikti", default=os.path.join(KOK, "pdf"))
    a = ap.parse_args()
    os.makedirs(a.cikti, exist_ok=True)
    for tema in ([a.renk] if a.renk else TEMALAR):
        yol = os.path.join(a.cikti, f"planlayici-{YIL}-{tema}.pdf")
        n = Planlayici(yol, tema).uret()
        print(f"{yol}: {n} sayfa, {os.path.getsize(yol) / 1e6:.1f} MB")


if __name__ == "__main__":
    sys.exit(main())
