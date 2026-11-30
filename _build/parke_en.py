# -*- coding: utf-8 -*-
"""Parke sayfalarının İngilizcesini Türkçe HTML'den üretir.

Türkçe sayfa (pk_tema uygulanmış hâli) metin metin dolaşılır; görünür metinler, seçili nitelikler,
JSON-LD, satır içi JS dizgileri ve WhatsApp bağlantı metinleri sözlükten (parke_en_sozluk.SOZ) çevrilir.
Bölge sayfalarında bölge adı kalıba çevrilerek ({ad}, {de}, {ye}, {nin}, {sure}) tek çeviriyle dört sayfa karşılanır.
Sözlükte bulunmayan metinler 'eksik' listesinde döner; derleme bunları uyarı olarak yazar.
"""
import html as H
import json
import re
from urllib.parse import quote, unquote

HARF = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşü]")
TR_HARF = re.compile(r"[ÇĞİÖŞÜçğıöşüâîû]")
ATTR_CEVIR = ("alt", "aria-label", "title", "placeholder", "content", "data-gt-wa", "data-gt-etiket", "label")
EN_BOLGE = {"ortaca": "Ortaca", "dalyan": "Dalyan", "dalaman": "Dalaman", "koycegiz": "Köyceğiz"}


def metin_mi(s):
    s = s.strip()
    return bool(HARF.search(s)) and len(re.sub(r"[^A-Za-zÇĞİÖŞÜçğıöşü]", "", s)) >= 2


def js_metin_mi(s):
    s = s.strip()
    if not metin_mi(s):
        return False
    if TR_HARF.search(s):
        return True
    if re.search(r"[{};=\[]|^[.#]|^\(|^[a-z-]+ [a-z-]+$", s):
        return False
    return " " in s and bool(re.search(r"[a-z]{3}", s))


class Cevirmen:
    def __init__(self, soz, bolge=None, b_veri=None):
        self.soz = soz
        self.eksik = []
        self.kayit = None  # çıkarma kipinde: {anahtar: tür}
        self.kalip = []
        self.en_doldur = {}
        if bolge:
            b = b_veri
            ad = b["ad"]
            self.kalip = [(b["de"], "{de}"), (b["nin"], "{nin}"), (b["ye"], "{ye}"), (ad, "{ad}"), (b["sure"], "{sure}")]
            self.en_doldur = {"{ad}": EN_BOLGE[bolge], "{de}": "in " + EN_BOLGE[bolge], "{nin}": EN_BOLGE[bolge] + "'s",
                              "{ye}": "to " + EN_BOLGE[bolge], "{sure}": b["sure"].replace("saat", "hour") if b["sure"].startswith("1 ") else b["sure"].replace("saat", "hours")}

    def norm(self, s):
        for a, b in self.kalip:
            s = s.replace(a, b)
        return s

    def bul(self, s, tur):
        """s: kaçışsız metin (boşluklar dahil). Çeviriyi ya da None döndürür."""
        cek = s.strip()
        if not cek or "\x00" in cek:
            return None
        uygun = js_metin_mi(cek) if tur == "js" else metin_mi(cek)
        bas = s[:len(s) - len(s.lstrip())]
        son = s[len(s.rstrip()):]
        if self.kayit is not None:
            if not uygun:
                return None
            self.kayit.setdefault(cek, set()).add(tur)
            n = self.norm(cek)
            if n != cek:
                self.kayit.setdefault("~" + n, set()).add(tur)
            return None
        if cek in self.soz:
            en = self.soz[cek]
        else:
            n = self.norm(cek)
            if n in self.soz:
                en = self.soz[n]
                for k, v in self.en_doldur.items():
                    en = en.replace(k, v)
            else:
                if uygun and not re.match(r"(https?://|#[0-9A-Fa-f]{3,6}$|width=|(no)?index, |website$|summary_large|tr_TR$)", cek):
                    self.eksik.append((tur, cek))
                return None
        return bas + en + son

    # ── HTML gezgini ──
    def cevir(self, h):
        parcalar = re.split(r"(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>)", h, flags=re.S)
        out = []
        for p in parcalar:
            if p.startswith("<style"):
                out.append(p)
            elif p.startswith("<script"):
                m = re.match(r"(<script\b[^>]*>)(.*)(</script>)$", p, re.S)
                ac, govde, kap = m.groups()
                if "application/ld+json" in ac:
                    out.append(ac + self.ld(govde) + kap)
                else:
                    out.append(ac + self.js(govde) + kap)
            else:
                out.append(self.isaretleme(p))
        return "".join(out)

    def isaretleme(self, p):
        def metin(m):
            ham = m.group(1)
            if not HARF.search(ham):
                return m.group(0)
            r = self.bul(H.unescape(ham), "tx")
            return ">" + (H.escape(r, quote=False) if r is not None else ham) + "<"
        p = re.sub(r">([^<]+)<", metin, p)

        def nitelik(m):
            ad, deger = m.group(1), m.group(2)
            if ad == "href" and "wa.me/" in deger and "text=" in deger:
                on, mt = deger.split("text=", 1)
                r = self.bul(unquote(H.unescape(mt)), "wa")
                return m.group(0) if r is None else ' href="%stext=%s"' % (on, quote(r, safe=""))
            if ad in ATTR_CEVIR:
                r = self.bul(H.unescape(deger), "at")
                return m.group(0) if r is None else ' %s="%s"' % (ad, H.escape(r, quote=True))
            return m.group(0)
        p = re.sub(r'\s([a-z-]+)="([^"]*)"', nitelik, p)

        def secenek(m):  # datalist seçenekleri (oda adları)
            r = self.bul(H.unescape(m.group(1)), "at")
            return m.group(0) if r is None else '<option value="%s">' % H.escape(r, quote=True)
        return re.sub(r'<option value="([^"]*)">', secenek, p)

    def js(self, g):
        def lit(m):
            q = m.group(0)[0]
            ic = m.group(0)[1:-1]
            sonra = g[m.end():m.end() + 3].lstrip()
            once = g[max(0, m.start() - 3):m.start()].rstrip()
            if sonra.startswith(":") and once[-1:] in ("{", ","):  # nesne anahtarı: dokunma
                return m.group(0)
            if q == "`" and "${" in ic:
                return m.group(0)
            ham = ic.replace("\\'", "'").replace('\\"', '"')
            r = self.bul(ham, "js")
            if r is None:
                return m.group(0)
            if q == "'":
                r = r.replace("\\", "\\\\").replace("'", "\\'")
            elif q == '"':
                r = r.replace("\\", "\\\\").replace('"', '\\"')
            r = r.replace("\n", "\\n")
            return q + r + q
        return re.sub(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`", lit, g)

    def ld(self, g):
        veri = json.loads(g)

        def gez(o):
            if isinstance(o, dict):
                return {k: gez(v) for k, v in o.items()}
            if isinstance(o, list):
                return [gez(v) for v in o]
            if isinstance(o, str) and not o.startswith("http"):
                r = self.bul(o, "ld")
                return o if r is None else r
            return o
        return json.dumps(gez(veri), ensure_ascii=False, separators=(",", ":"))


def bant_degistir(h, tr_bant, en_bant):
    return h.replace(tr_bant, en_bant, 1)


def ingilizce(h, soz, tr_yol, en_yol, site, link_harita, bolge=None, b_veri=None, tr_bant="", en_bant="", kayit=None):
    """Türkçe sayfadan İngilizce sayfayı üretir. (html, eksik) döndürür."""
    c = Cevirmen(soz, bolge, b_veri)
    c.kayit = kayit
    if tr_bant:
        h = h.replace(tr_bant, "\x00BANT\x00", 1)
    # hreflang satırlarını koru
    hl = re.findall(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+"/>', h)
    for i, s in enumerate(hl):
        h = h.replace(s, "\x00HL%d\x00" % i, 1)
    # dil önerisi kutusu İngilizce sayfada gereksiz
    h = re.sub(r'<div class="ls-box" id="lsBox".*?</div>\s*</div>', "", h, count=1, flags=re.S)
    h = c.cevir(h)
    h = h.replace('<html lang="tr">', '<html lang="en">', 1).replace('content="tr_TR"', 'content="en_GB"', 1)
    h = h.replace("'tr-TR'", "'en-GB'")
    h = h.replace('"inLanguage":"tr"', '"inLanguage":"en"')
    # bağlantılar
    tr_url, en_url = site + "/" + tr_yol, site + "/" + en_yol

    def bag(m):
        yol = m.group(1)
        return 'href="%s%s"' % (link_harita.get(yol, yol), m.group(2))
    h = re.sub(r'href="(/[^"#?]*)([^"]*)"', bag, h)
    for tr_y, en_y in link_harita.items():
        h = h.replace(site + tr_y + '"', site + en_y + '"')
    h = h.replace('<link rel="canonical" href="%s"/>' % tr_url, '<link rel="canonical" href="%s"/>' % en_url)
    h = h.replace('<meta property="og:url" content="%s"/>' % tr_url, '<meta property="og:url" content="%s"/>' % en_url)
    # dil düğmesi
    h = re.sub(r'<div class="lang-pill">.*?</div>',
               '<div class="lang-pill"><a href="/%s" lang="tr" hreflang="tr">TR</a><a href="/%s" class="on" aria-current="true">EN</a></div>' % (tr_yol, en_yol),
               h, flags=re.S)
    for i, s in enumerate(hl):
        h = h.replace("\x00HL%d\x00" % i, s, 1)
    if tr_bant:
        h = h.replace("\x00BANT\x00", en_bant, 1)
    return h, c.eksik
