#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gün Teknik site üretici.

Kullanım:  python3 _build/build.py
Bilgiler _build/data.py içindedir. Bu betik Türkçe sayfaları, ortak css/js dosyalarını,
site haritasını ve robots.txt dosyasını yeniden üretir. İngilizce sayfalara dokunmaz.
"""
import datetime
import hashlib
import html
import json
import os
import re
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, "_build"))
import data as D  # noqa: E402
import brans_veri as BV  # noqa: E402

F, SITE = D.FIRMA, D.SITE
BUGUN = datetime.date.today().isoformat()
YIL = datetime.date.today().year
e = html.escape


def oku(yol):
    with open(os.path.join(KOK, yol), encoding="utf-8") as f:
        return f.read()


def yaz(yol, icerik):
    tam = os.path.join(KOK, yol)
    os.makedirs(os.path.dirname(tam), exist_ok=True)
    with open(tam, "w", encoding="utf-8", newline="\n") as f:
        f.write(icerik)
    print("  yazıldı:", yol)


# ── Ortak varlıklar ───────────────────────────────────────────────────────
ayar = {
    "ad": F["ad"], "tel": F["tel"], "telGorunen": F["tel_gorunen"], "wa": F["wa"],
    "yorumLink": F["yorum_link"], "ga": D.OLCUM["ga"], "aw": D.OLCUM["aw"], "donusum": D.OLCUM["donusum"],
    "cerezVarsayilan": D.OLCUM["cerez_varsayilan"], "sb": D.OLCUM["sb"], "sbKey": D.OLCUM["sb_key"],
}
SITE_JS = oku("_build/js/site.js").replace("__GT_CONFIG__", json.dumps(ayar, ensure_ascii=False))
def kucult(c):
    """CSS'i küçültür: yorumları ve gereksiz boşlukları atar."""
    c = re.sub(r"/\*.*?\*/", "", c, flags=re.S)
    c = re.sub(r"\s*\n\s*", " ", c)
    return re.sub(r"\s*([{};,>])\s*", r"\1", c).replace(";}", "}")


EK_CSS = ".gt-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;}.gt-atla{position:absolute;left:-999px;top:0;z-index:10000;background:#0F1E3C;color:#fff;padding:10px 14px;border-radius:0 0 8px 0;}.gt-atla:focus{left:0;}.gt-metin{font-size:.92rem;line-height:1.75;color:#334155;}.gt-metin h2{font:700 1.2rem/1.3 'Barlow Condensed',system-ui,sans-serif;color:#0F1E3C;margin:1.6rem 0 .5rem;}.gt-metin p,.gt-metin ul{margin:0 0 .9rem;}.gt-metin ul{padding-left:1.2rem;}.gt-metin a{color:#0F1E3C;text-decoration:underline;}"
SITE_CSS = kucult(oku("_build/css/common.css") + EK_CSS)
LANDING_CSS = kucult(oku("_build/_landing_base.css") + "\n" + oku("_build/css/landing.css"))
V = hashlib.md5((SITE_JS + SITE_CSS + LANDING_CSS).encode("utf-8")).hexdigest()[:8]

IKON_TEL = '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013 5.18 2 2 0 015 3h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11l-1.27 1.27a16 16 0 006.29 6.29l1.27-1.27a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/></svg>'
IKON_WA = '<svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347z"/><path d="M12 2C6.477 2 2 6.477 2 12c0 1.89.525 3.66 1.438 5.168L2 22l4.978-1.413A9.953 9.953 0 0012 22c5.523 0 10-4.477 10-10S17.523 2 12 2zm0 18a7.95 7.95 0 01-4.073-1.117l-.292-.174-3.024.858.829-2.955-.19-.303A7.96 7.96 0 014 12c0-4.411 3.589-8 8-8s8 3.589 8 8-3.589 8-8 8z"/></svg>'
LOGO = '<svg viewBox="0 0 90 120" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><defs><linearGradient id="lg1" x1="0%" y1="0%" x2="0%" y2="100%"><stop offset="0%" stop-color="#F59E0B"/><stop offset="100%" stop-color="#D97706"/></linearGradient><linearGradient id="lg2" x1="0%" y1="0%" x2="0%" y2="100%"><stop offset="0%" stop-color="#1E3A8A"/><stop offset="100%" stop-color="#0F172A"/></linearGradient></defs><polygon points="47,6 24,58 38,58 30,114 47,73" fill="url(#lg1)"/><polygon points="47,6 47,73 60,114 66,58 52,58" fill="url(#lg2)"/></svg>'
GT_BOLT = '<svg viewBox="0 0 90 120" aria-hidden="true"><polygon points="47,6 24,58 38,58 30,114 47,73" fill="#E9FF3B"/><polygon points="47,6 47,73 60,114 66,58 52,58" fill="#3FF2DF"/></svg>'
GT_OK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M5 12h14M12 5l7 7-7 7"/></svg>'
def gt_buton(ek_sinif="", ek_attr=""):
    """Ana siteye (Gün Teknik) giden, ana sitenin renklerini taşıyan buton."""
    return '<a href="/" class="gt-git%s"%s aria-label="Gün Teknik ana sitesini ziyaret edin"><span class="gt-git-i">%s</span><span>Gün Teknik\'i ziyaret edin</span>%s</a>' % (ek_sinif, ek_attr, GT_BOLT, GT_OK)
GT_CSS = kucult(""".gt-git{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 16px 0 13px;border-radius:10px;background:rgba(15,30,60,.08) !important;border:2px solid #0F1E3C !important;color:#0F1E3C !important;font:600 .84rem/1 'Inter',system-ui,sans-serif;text-decoration:none;box-shadow:none !important;transition:all .2s;}
.gt-git:hover{border-color:#D97706 !important;color:#D97706 !important;background:rgba(217,119,6,.1) !important;}
.gt-git-i{display:flex;align-items:center;justify-content:center;width:22px;height:22px;border-radius:6px;background:#0C1610;flex:none;}
.gt-git-i svg{width:11px;height:15px;display:block;}
.gt-git>svg:last-child{width:14px;height:14px;color:currentColor;}
.gt-git-wrap{margin-top:14px;}
.hero .gt-git-wrap{display:flex;justify-content:center;}
/* Telefon numarası üst çubukta, her ekranda görünür (tüm branş ve bölge siteleri) */
.pk-nav-tel,body .nav-tel{display:inline-flex;align-items:center;gap:6px;min-height:42px;padding:0 4px;border-radius:8px;background:none !important;border:0 !important;box-shadow:none !important;color:#2F5AA8 !important;font:800 1rem/1 'Inter',system-ui,sans-serif;letter-spacing:.01em;white-space:nowrap;text-decoration:none}
.pk-nav-tel:hover,body .nav-tel:hover{color:#B45309 !important}
.pk-nav-tel svg,body .nav-tel svg{width:16px;height:16px;flex:none;stroke:currentColor;color:inherit}
body .nav-tel span{display:inline !important}
@media(max-width:520px){.pk-nav-tel,body .nav-tel{font-size:.9rem;padding:0 2px;gap:5px;min-height:40px}}
@media(max-width:380px){.pk-nav-tel svg,body .nav-tel svg{display:none}.pk-nav-tel,body .nav-tel{font-size:.8rem;padding:0 9px}}
nav .nav-logo{white-space:nowrap}
@media(max-width:400px){nav:has(.lang-pill) .nav-logo{font-size:1.25rem;gap:6px}nav:has(.lang-pill) .nav-logo svg{width:18px;height:24px}nav .lang-pill a{padding:0 .22rem}nav:has(.lang-pill) .nav-tel{font-size:.76rem;padding:0 8px}}""")
DEVRE = oku("_build/templates/_devre.svg").replace("<svg", '<svg data-gt-par="0.16"', 1)


def wa_href(metin):
    from urllib.parse import quote
    return "https://wa.me/%s?text=%s" % (F["wa"], quote(metin))


def isletme_schema(tip="LocalBusiness"):
    return {
        "@type": tip, "@id": SITE + "/#isletme", "name": F["ad"], "alternateName": F["eski_ad"],
        "url": SITE + "/", "telephone": F["tel"], "email": F["eposta"], "foundingDate": F["kurulus"], "priceRange": "₺₺",
        "image": SITE + "/og-image.jpg",
        "address": {"@type": "PostalAddress", "addressLocality": "Ortaca", "addressRegion": "Muğla", "addressCountry": "TR"},
        "areaServed": [{"@type": "City", "name": n} for n in ("Ortaca", "Dalyan", "Dalaman", "Köyceğiz")],
        "openingHoursSpecification": {"@type": "OpeningHoursSpecification",
                                      "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
                                      "opens": "00:00", "closes": "23:59"},
        "sameAs": [F["harita"]],
    }


def sss_schema(sorular):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": s, "acceptedAnswer": {"@type": "Answer", "text": c}} for s, c in sorular]}


def ld(graph):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"


def sss_coz(liste, bolge=None):
    cikti = []
    for x in liste:
        s, c = D.SSS_ORTAK[x] if isinstance(x, str) else x
        if bolge:
            b = D.BOLGE[bolge]
            deg = dict(ye=b["ye"], nin=b["nin"], de=b["de"], sure=b["sure"], mahalleler=", ".join(b["mahalle"]))
            s, c = s.format(**deg), c.format(**deg)
        elif "{" in s or "{" in c:
            continue
        cikti.append((s, c))
    return cikti


def sss_html(sorular):
    return '<div class="gt-sss">' + "".join(
        "<details><summary>%s</summary><p>%s</p></details>" % (e(s), e(c)) for s, c in sorular) + "</div>"


def fiyat_html(anahtarlar):
    k = []
    for a in anahtarlar:
        f = D.FIYAT[a]
        k.append('<div class="gt-fiyat%s">%s<h3>%s</h3>%s<div class="gt-fiyat-yeni">%s%s</div><p>%s</p></div>' % (
            " kampanya" if f["etiket"] else "",
            '<span class="gt-fiyat-etiket">%s</span>' % e(f["etiket"]) if f["etiket"] else "",
            e(f["ad"]),
            '<div class="gt-fiyat-eski"><span class="gt-sr">Önceki fiyat: </span>%s</div>' % e(f["eski"]) if f["eski"] else "",
            e(f["yeni"]), " <small>%s</small>" % e(f["ek"]) if f.get("ek") else "", e(f["not"])))
    return '<div class="gt-fiyat-grid">' + "".join(k) + '</div><p class="gt-fiyat-not">%s</p>' % e(D.FIYAT_NOT)


def kart_html(kartlar):
    c = []
    for ad, acik, link in kartlar:
        bas = '<a href="%s">%s</a>' % (link, e(ad)) if link else e(ad)
        c.append('<div class="hiz-card gt-bel"><h3>%s</h3><p>%s</p></div>' % (bas, e(acik)))
    return '<div class="hiz-grid">' + "".join(c) + "</div>"


def altbilgi():
    return """<footer>
  <div class="footer-logo">%(ad)s</div>
  <div class="footer-bolge">%(bolge)s / Muğla · <a href="tel:%(tel)s">%(telg)s</a></div>
  <div class="gt-ft-links" role="navigation" aria-label="Alt bağlantılar">
    <a href="/">Ana Sayfa</a>%(branslar)s<a href="/landing/villa-bakim-paketi.html">Villa Bakım</a><a href="/kvkk.html">KVKK</a><a href="/gizlilik.html">Gizlilik ve Çerezler</a>
  </div>
  <div class="footer-copy">© <span data-gt-yil>%(yil)s</span> %(ad)s</div>
</footer>""" % dict(ad=e(F["ad"]), bolge=e(F["bolge_metin"]), tel=F["tel"], telg=F["tel_gorunen"], yil=YIL, branslar=brans_linkleri())


def brans_linkleri():
    return "".join('<a href="/landing/%s">%s</a>' % (D.GENEL[k], e(D.GENEL_AD[k])) for k in D.GENEL)


def sayfa(yol, title, desc, govde, graph, en=None, wa_metin="", uyari="genel", noindex=False, bar=True):
    kanonik = SITE + "/" + yol if yol != "index.html" else SITE + "/"
    hreflang = ""
    if en:
        hreflang = ('<link rel="alternate" hreflang="tr" href="%s"/>\n<link rel="alternate" hreflang="en" href="%s/%s"/>\n'
                    '<link rel="alternate" hreflang="x-default" href="%s"/>\n') % (kanonik, SITE, en, kanonik)
    dil = '<div class="lang-pill"><a href="/%s" class="on" aria-current="true">TR</a><a href="/%s" lang="en">EN</a></div>' % (yol, en) if en else ""
    return """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>%(title)s</title>
<meta name="description" content="%(desc)s"/>
<link rel="canonical" href="%(kanonik)s"/>
<meta name="robots" content="%(robots)s"/>
%(hreflang)s<meta property="og:type" content="website"/>
<meta property="og:locale" content="tr_TR"/>
<meta property="og:site_name" content="%(ad)s"/>
<meta property="og:url" content="%(kanonik)s"/>
<meta property="og:title" content="%(title)s"/>
<meta property="og:description" content="%(desc)s"/>
<meta property="og:image" content="%(site)s/og-image.jpg"/>
<meta name="twitter:card" content="summary_large_image"/>
<link rel="icon" type="image/x-icon" href="/favicon.ico"/>
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"/>
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"/>
<meta name="theme-color" content="#F8FAFC"/>
<link rel="preload" href="/fonts/barlow-condensed-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin/>
<script>document.documentElement.classList.add('gt-js');setTimeout(function(){if(!window.GT_AN)document.documentElement.classList.add('gt-all')},3500)</script>
<style>%(css)s</style>
<script src="/assets/site.js?v=%(v)s" defer></script>
%(ld)s
</head>
<body data-gt-wa="%(wa)s"%(bar)s>
<a href="#icerik" class="gt-atla">İçeriğe geç</a>
<div id="pbar"></div>
<nav aria-label="Ana menü">
  <a href="/" class="nav-logo">%(logo)s%(ad)s</a>
  <div style="display:flex;align-items:center;gap:.7rem;">
    %(dil)s
    <a href="tel:%(tel)s" class="nav-tel" aria-label="Telefonla ara: %(telg)s">%(ikon_tel)s<span>%(telk)s</span></a>
  </div>
</nav>
<main id="icerik">
%(govde)s
</main>
%(altbilgi)s
<div class="float-btns">
  <a href="%(wa_href)s" class="float-btn float-btn-wa" target="_blank" rel="noopener" aria-label="WhatsApp'tan yazın"><span class="float-ring" aria-hidden="true"></span><svg viewBox="0 0 24 24" fill="white" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347z"/></svg></a>
  <a href="tel:%(tel)s" class="float-btn float-btn-tel" aria-label="Telefonla arayın"><svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.2" aria-hidden="true"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013 5.18 2 2 0 015 3h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11l-1.27 1.27a16 16 0 006.29 6.29l1.27-1.27a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/></svg></a>
</div>
</body>
</html>
""" % dict(title=e(title), desc=e(desc), kanonik=kanonik, robots="noindex, follow" if noindex else "index, follow",
           hreflang=hreflang, ad=e(F["ad"]), site=SITE, v=V, css=SITE_CSS + LANDING_CSS + GT_CSS, ld=ld(graph) if graph else "", wa=e(wa_metin),
           bar="" if bar else ' data-gt-bar="0"', logo=LOGO, dil=dil, tel=F["tel"], telg=F["tel_gorunen"], telk=F["tel_kisa"],
           ikon_tel=IKON_TEL,
           govde=govde.replace("<!--UYARI-->", '<p class="gt-uyari" role="note">%s</p>' % D.UYARI[uyari] if uyari else ""), altbilgi=altbilgi(), wa_href=wa_href(wa_metin or "Merhaba, bilgi almak istiyorum."))


def cta(wa_metin):
    return ('<div class="cta-group"><a href="tel:%s" class="btn-tel gt-r">%s %s</a>'
            '<a href="%s" class="btn-wa gt-r" target="_blank" rel="noopener">%s WhatsApp\'ta Yazın</a></div>') % (
        F["tel"], IKON_TEL, F["tel_gorunen"], wa_href(wa_metin), IKON_WA)


def kahraman(rozet, h1a, h1b, ozet, wa_metin, ek="", pk=False):
    if pk:  # parke: 2-1-1 düğme dizilimi (arama + WhatsApp / Fiyat Hesapla / Gün Teknik)
        dugme = ('<div class="pk-btns pk-r gt-r"><a href="%s" class="btn-wa" target="_blank" rel="noopener">%s WhatsApp</a><a href="tel:%s" class="btn-tel">%s %s</a>%s%s</div>' % (
            wa_href(wa_metin), IKON_WA, F["tel"], IKON_TEL, "Bizi Arayın", PK_FIYAT_BTN % "", gt_buton()))
        return """<section class="hero">
  %s
  <div class="hero-inner">
    <div class="hero-badge gt-r">%s</div>
    <h1 class="gt-r">%s <em>%s</em></h1>
    <p class="hero-desc">%s</p>
    %s%s
  </div>
</section>""" % (DEVRE, e(rozet), e(h1a), e(h1b), e(ozet), dugme, ek)
    return """<section class="hero">
  %s
  <div class="hero-inner">
    <div class="hero-badge gt-r">%s</div>
    <h1 class="gt-r">%s <em>%s</em></h1>
    <p class="hero-desc">%s</p>
    %s
    <div class="gt-git-wrap gt-r">%s</div>%s
  </div>
</section>""" % (DEVRE, e(rozet), e(h1a), e(h1b), e(ozet), cta(wa_metin), gt_buton(), ek)


def istatistik(sure_buyuk, sure_alt, pk=False):
    if pk:
        return istatistik(sure_buyuk, sure_alt).replace('<div class="stat-num buyuk">7/24</div><div class="stat-lbl">Acil Servis</div>',
                                                       '<div class="stat-num buyuk" style="font-size:1.25rem;">Ücretsiz</div><div class="stat-lbl">Keşif ve Teklif</div>')
    return """<div class="stats">
  <div class="stat-card amber gt-r"><div class="stat-num">%s</div><div class="stat-lbl">Yıllık Tecrübe</div></div>
  <div class="stat-card amber gt-r"><div class="stat-num">%s</div><div class="stat-lbl">Tamamlanan İş</div></div>
  <div class="stat-card navy gt-r"><div class="stat-num buyuk">7/24</div><div class="stat-lbl">Acil Servis</div></div>
  <div class="stat-card navy gt-r"><div class="stat-num buyuk">%s</div><div class="stat-lbl">%s</div></div>
</div>
<!--UYARI-->""" % (F["tecrube"], F["is_sayisi"], e(sure_buyuk), e(sure_alt))


PK_NEDEN = [
    ("Ücretsiz Keşif ve Mimari Destek", "Işığa, genişliğe, mobilyaya ve duvar renklerine göre renk, desen ve döşeme yönü öneririz; ardından net teklif."),
    ("Kartelayla Seçim", "Ürünü evinizde, kendi ışığınızda seçersiniz; seçtiğiniz parkeyi mağazadan biz getiririz."),
    ("15+ Yıllık Tecrübe", "2010'dan bu yana Muğla'da binlerce iş tamamladık."),
    ("15 Gün İşçilik Garantisi", "İşçiliğimiz 15 gün garantilidir; malzemeler üretici garantisi kapsamındadır."),
]


def neden_html(liste=None):
    return '<div class="neden-grid">' + "".join(
        '<div class="neden-item gt-bel"><h3 style="font-family:var(--fd);font-size:1.05rem;font-weight:700;color:#B45309;margin-bottom:.35rem;">%s</h3><p>%s</p></div>' % (e(a), e(b))
        for a, b in (liste or D.NEDEN)) + "</div>"


def yorum_bolumu():
    return """<section class="section bg2">
  <div class="sec-tag navy">Müşteri Yorumları</div>
  <h2 class="sec-h2">Google'daki Değerlendirmelerimiz</h2>
  <div data-gt-yorumlar="3"><p class="sec-desc" style="margin:0;"><a href="%s" target="_blank" rel="noopener" style="text-decoration:underline;">Google'da bizi değerlendirin</a></p></div>
</section>""" % F["yorum_link"]


def marka_bolumu():
    return """<section class="section">
  <div class="sec-tag navy">Tüm Markalar</div>
  <h2 class="sec-h2">Hangi Markalara Bakıyoruz?</h2>
  <p class="sec-desc">Aşağıdakiler dahil tüm marka klimalara özel servis veriyoruz. Yetkili servis değiliz; garanti ve sıfır ürün için direkt marka ile görüşünüz.</p>
  <div class="gt-chips">%s<span>ve diğer tüm markalar</span></div>
</section>""" % "".join("<span>%s</span>" % e(m) for m in D.MARKALAR)


def son_cta(baslik, metin, wa_metin):
    return '<section class="cta-band"><h2>%s</h2><p>%s</p>%s</section>' % (e(baslik), e(metin), cta(wa_metin))


def ic_baglanti(baslik, baglantilar):
    return '<section class="section"><div class="sec-tag amber">Diğer Sayfalar</div><h2 class="sec-h2">%s</h2><div class="gt-chips">%s</div></section>' % (
        e(baslik), "".join('<a href="%s">%s</a>' % (u, e(t)) for t, u in baglantilar))


# ── Laminat parke: görseller (WebP, 3 boy; 5 sitede aynı dosyalar) ─────────
PK_GORSEL = {  # ad: (oran, gerçek genişlikler)
    "salon": (16 / 9, (480, 960, 1440)), "kartela": (3 / 2, (480, 960, 1440)), "montaj": (3 / 2, (480, 960, 1279)),
    "silte": (3 / 2, (480, 960, 1440)), "paneller": (3 / 2, (480, 960, 1440)), "supurgelik": (3 / 2, (480, 960, 1170)),
    "kartela2": (3 / 2, (480, 960, 1440)), "mimari": (3 / 2, (480, 960, 1440)), "aydinlik": (3 / 2, (480, 960, 1440)), "koyu": (3 / 2, (480, 960, 1440)),
}


def pk_resim(ad, alt, sizes, eager=False, cls=""):
    oran, ws = PK_GORSEL[ad]
    adlar = ("480", "960", "1440")
    srcset = ", ".join("/assets/parke/%s-%s.webp %dw" % (ad, a, w) for a, w in zip(adlar, ws))
    return ('<img%s src="/assets/parke/%s-960.webp" srcset="%s" sizes="%s" width="960" height="%d" alt="%s" decoding="async"%s/>' % (
        ' class="%s"' % cls if cls else "", ad, srcset, sizes, round(960 / oran), e(alt),
        ' fetchpriority="high"' if eager else ' loading="lazy"'))


PK_FIYAT_BTN = ('<a href="%s" class="pk-fiyat-btn%%s"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                '<rect x="4.5" y="2" width="15" height="20" rx="2.5"/><rect x="7.5" y="5" width="9" height="4" rx="1"/><path d="M8.5 13h.01M12 13h.01M15.5 13h.01M8.5 17h.01M12 17h.01M15.5 17h.01"/></svg><span class="pk-fb-m">Fiyat Hesapla<small>İndirimlerimizi görmek için tıklayın</small></span><span class="pk-firsat">Fırsat</span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                'stroke-width="2.2" aria-hidden="true"><path d="M5 12h14M12 5l7 7-7 7"/></svg></a>') % D.PARKE_FIYAT_URL
PK_KREDI = ('<p class="pk-kredi">Görseller: kurulum fotoğrafı <a href="https://commons.wikimedia.org/wiki/File:CLASSEN_Verlegung_Laminat.jpg" target="_blank" rel="noopener">Raphael Mecke / CLASSEN Group</a>, '
            '<a href="https://creativecommons.org/licenses/by/4.0/deed.tr" target="_blank" rel="noopener">CC BY 4.0</a> (kırpılıp renk düzeltildi) · '
            'şilte görseli: Designed by <a href="https://www.magnific.com" target="_blank" rel="noopener">Magnific</a> · '
            'salon, kartela ve parke görselleri: <a href="https://www.vecteezy.com" target="_blank" rel="noopener">Vecteezy</a> · '
            'diğer görseller: <a href="https://unsplash.com" target="_blank" rel="noopener">Unsplash</a></p>')
PK_CSS = kucult("""
.pk-fiyat-btn{display:inline-flex;align-items:center;gap:10px;padding:1rem 1.6rem;border-radius:12px;background:linear-gradient(135deg,#D97706,#B45309);color:#fff !important;font:800 1.02rem/1 var(--fd,'Barlow Condensed',system-ui,sans-serif);letter-spacing:.06em;text-transform:uppercase;text-decoration:none;box-shadow:0 10px 26px rgba(180,83,9,.32);transition:transform .2s,box-shadow .25s}
.pk-fiyat-btn svg{width:18px;height:18px;flex:none}
.pk-fb-m{display:flex;flex-direction:column;align-items:center;line-height:1}
.pk-fb-m small{margin-top:5px;font:600 .56em/1.1 'Inter',system-ui,sans-serif;letter-spacing:.01em;text-transform:none;opacity:.95}
.pk-firsat{position:absolute;top:6px;right:8px;padding:3px 7px;border-radius:100px;background:#fff;color:#B45309;font:800 .56rem/1 'Inter',system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;box-shadow:0 2px 6px rgba(0,0,0,.15)}
.pk-fiyat-btn:hover{transform:translateY(-2px);box-shadow:0 14px 32px rgba(180,83,9,.42)}
.pk-fiyat-btn.buyuk{font-size:1.25rem;padding:1.2rem 2.1rem}
.pk-fiyat-btn{position:relative;overflow:hidden}
.pk-fiyat-btn::after{content:'';position:absolute;top:0;bottom:0;left:-60%;width:40%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.45),transparent);transform:skewX(-18deg);animation:pkParla 3.6s ease-in-out infinite}
@keyframes pkParla{0%,55%{left:-60%}85%,100%{left:130%}}
@media(prefers-reduced-motion:reduce){.pk-fiyat-btn::after{animation:none;display:none}}
#s-hero div:has(>.pk-fiyat-btn),.pk-btns{display:grid !important;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px !important;width:min(100%,620px)}
#s-hero div:has(>.pk-fiyat-btn)>*,.pk-btns>*{margin:0 !important;justify-content:center;text-align:center;min-width:0}
#s-hero div:has(>.pk-fiyat-btn)>.bmg,#s-hero div:has(>.pk-fiyat-btn)>.bcy,.pk-btns>.btn-tel,.pk-btns>.btn-wa{grid-column:span 3;order:1}
#s-hero div:has(>.pk-fiyat-btn)>.pk-fiyat-btn,.pk-btns>.pk-fiyat-btn{grid-column:1/-1;order:2;font-size:1.3rem;padding:1.15rem 1rem;letter-spacing:.08em;box-shadow:0 12px 30px rgba(180,83,9,.38),0 0 0 4px rgba(217,119,6,.14)}
#s-hero div:has(>.pk-fiyat-btn)>.gt-git,#s-hero div:has(>.pk-fiyat-btn)>.bgh{grid-column:span 2;order:3;padding:.7rem .45rem !important;font-size:.76rem !important;line-height:1.25;gap:6px;min-height:46px}
.pk-btns>.gt-git{grid-column:1/-1;order:3}
#s-hero div:has(>.pk-fiyat-btn)>.bmg,.pk-btns>.btn-wa{background:linear-gradient(135deg,#25D366,#16A34A) !important;border:0 !important;color:#fff !important;font-weight:700;box-shadow:0 10px 24px rgba(22,163,74,.32)}
#s-hero div:has(>.pk-fiyat-btn)>.bcy,.pk-btns>.btn-tel{background:linear-gradient(135deg,#1E3A8A,#0F1E3C) !important;border:0 !important;color:#fff !important;font-weight:700;box-shadow:0 10px 24px rgba(15,30,60,.30)}
#s-hero div:has(>.pk-fiyat-btn)>.bmg svg,#s-hero div:has(>.pk-fiyat-btn)>.bcy svg,.pk-btns>.btn-wa svg,.pk-btns>.btn-tel svg{color:#fff;fill:currentColor}
#s-hero div:has(>.pk-fiyat-btn)>.bcy svg,.pk-btns>.btn-tel svg{fill:none;stroke:#fff}
#s-hero div:has(>.pk-fiyat-btn)>.bmg:hover,#s-hero div:has(>.pk-fiyat-btn)>.bcy:hover,.pk-btns>.btn-wa:hover,.pk-btns>.btn-tel:hover{transform:translateY(-2px);filter:brightness(1.06)}
#s-hero div:has(>.pk-fiyat-btn){align-items:stretch !important}
#s-hero div:has(>.pk-fiyat-btn)>*{display:flex !important;align-items:center}
@media(max-width:600px){#s-hero div:has(>.pk-fiyat-btn)>.gt-git,#s-hero div:has(>.pk-fiyat-btn)>.bgh{font-size:.72rem !important;padding:.6rem .35rem !important}
#s-hero div:has(>.pk-fiyat-btn)>.gt-git>svg:last-child,#s-hero div:has(>.pk-fiyat-btn)>.bgh>svg:last-child{display:none}}
.pk-btns{margin:0 auto}
.pk-ust{padding-top:56px}
.pk-hero{margin:26px 0 0;border-radius:16px;overflow:hidden;box-shadow:0 20px 50px rgba(15,30,60,.18);aspect-ratio:16/9;background:#E7DCCB}
.pk-hero img,.pk-foto img,.pk-gal img,.svc-foto img{display:block;width:100%;height:100%;object-fit:cover}
@media(min-width:1100px){#s-hero .pk-hero{position:absolute;right:0;top:50%;width:40%;margin:0;transform:translateY(-50%)}
#s-hero:has(.pk-hero) .hero-h1{font-size:clamp(2.3rem,5.2vw,4.6rem);max-width:57%}#s-hero:has(.pk-hero) .hero-sub{max-width:52%}}
.pk-kartela{display:grid;gap:28px;align-items:center}
@media(min-width:900px){.pk-kartela{grid-template-columns:1fr 1.1fr;gap:56px}}
.pk-foto{border-radius:16px;overflow:hidden;aspect-ratio:3/2;box-shadow:0 18px 44px rgba(15,30,60,.16);background:#E7DCCB}
.pk-madde{list-style:none;margin:0 0 26px;padding:0;display:grid;gap:10px}
.pk-madde li{display:flex;gap:10px;align-items:flex-start;color:#334155;font-size:.95rem;line-height:1.55}
.pk-madde li::before{content:'';flex:none;width:8px;height:8px;margin-top:.5em;border-radius:50%;background:#D97706;box-shadow:0 0 0 4px rgba(217,119,6,.15)}
.pk-gal{display:grid;gap:18px;margin-top:28px}
@media(min-width:760px){.pk-gal{grid-template-columns:1.25fr 1fr}}
.pk-gal figure{margin:0;border-radius:14px;overflow:hidden;position:relative;aspect-ratio:3/2;background:#E7DCCB}
@media(min-width:760px){.pk-gal figure{aspect-ratio:auto;height:clamp(280px,30vw,440px)}}
.pk-gal figcaption{position:absolute;left:12px;bottom:12px;padding:6px 11px;border-radius:8px;background:rgba(12,22,16,.72);color:#F8FAFC;font-size:.74rem;letter-spacing:.04em}
.svc-foto{margin:-4px 0 18px;border-radius:10px;overflow:hidden;aspect-ratio:3/2;position:relative;z-index:1;background:#E7DCCB}
.pk-ikili{display:grid;gap:16px;margin-top:22px}
@media(min-width:700px){.pk-ikili{grid-template-columns:1fr 1fr}}
.pk-ikili figure{margin:0;border-radius:14px;overflow:hidden;aspect-ratio:3/2;background:#E7DCCB}
.pk-ikili img{display:block;width:100%;height:100%;object-fit:cover}
.pk-kredi{margin:0;padding:18px 5% 24px;text-align:center;font-size:.72rem;line-height:1.6;color:#64748B}
.pk-kredi a{color:inherit;text-decoration:underline}
.pk-renk{padding:30px 5% 0;position:relative;z-index:2}
.pk-renk-i{max-width:1100px;margin:0 auto;display:flex;gap:18px;align-items:flex-start;padding:22px 22px;border-radius:16px;background:linear-gradient(135deg,#FFF6E8,#FFFBF4);border:1px solid rgba(217,119,6,.28);box-shadow:0 10px 30px rgba(180,83,9,.08)}
.pk-renk-ik{flex:none;width:52px;height:52px;border-radius:14px;display:grid;place-items:center;background:linear-gradient(135deg,#D97706,#B45309);color:#fff;box-shadow:0 8px 20px rgba(180,83,9,.3)}
.pk-renk-ik svg{width:28px;height:28px}
.pk-renk-t{font:700 .7rem/1 'Inter',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#B45309;margin-bottom:6px}
.pk-renk h2{margin:0 0 6px;font:800 clamp(1.35rem,3.4vw,1.85rem)/1.1 var(--fd,'Barlow Condensed',system-ui,sans-serif);color:#0F1E3C}
.pk-renk p{margin:0;color:#475569;font-size:.95rem;line-height:1.6;max-width:760px}
@media(max-width:520px){.pk-renk-i{flex-direction:column;gap:12px;padding:18px}.pk-renk-ik{width:44px;height:44px}}
.pk-fiyat-kutu{display:flex;flex-direction:column;align-items:flex-start;gap:16px;padding:28px;border-radius:16px;background:#FFF8EE;border:1px solid rgba(217,119,6,.25)}
.pk-fiyat-kutu p{margin:0;color:#334155;line-height:1.65;max-width:640px}
""")


# Mobilde hero ilk ekranı doldurur: başlık büyür ama düğmeler ekranın içinde kalır; görsel ekranın hemen altından başlar
# ── Parke teması: sistem fontu (font dosyası yüklenmez), koyu ceviz + ahşap doku, ay adlı indirim bandı ──
SISTEM_FONT = "system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
CEVIZ = "62,42,31"
AYLAR_TR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
PK_TEMA_CSS = kucult("""
body.pk-tema{--fd:%(f)s;font-family:%(f)s}
body.pk-tema h1,body.pk-tema h2,body.pk-tema h3,body.pk-tema .hero-h1,body.pk-tema .sec-h2{letter-spacing:-.025em}
body.pk-tema .sec-h2{font-size:clamp(1.7rem,6.2vw,2.6rem);line-height:1.1}
body.pk-tema .hero-h1{line-height:1.02}
body.pk-tema .hero-badge{letter-spacing:.07em}
body.bt-parke .gt-bar,body.bt-parke .fh-bar{background-image:url(/assets/parke/doku.webp) !important;background-size:1200px 200px !important;background-position:center !important}
body.bt-parke .fh-toplam{background:rgba(%(c)s,.66) url(/assets/parke/doku.webp) center/1200px 200px !important}
body.bt-parke .fh-ara-btn:not(.fh-bizi){background:rgba(%(c)s,.72) url(/assets/parke/doku.webp) center/1200px 200px}
body.pk-tema #s-hero .bcy,body.pk-tema .pk-btns>.btn-tel,body.pk-tema .hero .cta-group .btn-tel{background:var(--bt-d) !important;border-color:transparent !important;color:var(--bt-dy) !important;box-shadow:0 10px 24px rgba(var(--bt-c),.28) !important}
body.pk-tema #s-hero .bcy svg,body.pk-tema .hero .cta-group .btn-tel svg{stroke:currentColor}
body.pk-tema #s-hero .bmg,body.pk-tema #s-hero .bcy,body.pk-tema .hero .cta-group .btn-wa,body.pk-tema .hero .cta-group .btn-tel,body.pk-tema .pk-btns>.btn-wa,body.pk-tema .pk-btns>.btn-tel{min-height:54px;padding:1rem 1.8rem !important;font-size:.98rem !important;gap:9px}
body.pk-tema #s-hero .bmg svg,body.pk-tema #s-hero .bcy svg,body.pk-tema .hero .cta-group a svg,body.pk-tema .pk-btns>.btn-wa svg,body.pk-tema .pk-btns>.btn-tel svg{width:19px !important;height:19px !important}
body.pk-tema #s-hero .bmg,body.pk-tema .hero .cta-group .btn-wa,body.pk-tema .pk-btns>.btn-wa{box-shadow:0 0 0 4px rgba(37,211,102,.13),0 8px 26px rgba(37,211,102,.34) !important}
body.pk-tema #s-hero .bcy,body.pk-tema .hero .cta-group .btn-tel,body.pk-tema .pk-btns>.btn-tel{box-shadow:0 0 0 4px rgba(var(--bt-c),.13),0 8px 26px rgba(var(--bt-c),.34) !important}
@media(max-width:600px){body.pk-tema #s-hero .bmg,body.pk-tema #s-hero .bcy,body.pk-tema .pk-btns>.btn-wa,body.pk-tema .pk-btns>.btn-tel{padding:.95rem 1rem !important;font-size:.95rem !important}}
body.pk-tema nav .nav-logo{font-size:1.25rem;gap:7px;font-weight:800;letter-spacing:-.02em}
body.pk-tema nav .nav-logo svg,body.pk-tema nav .nav-logo .nb{width:20px;height:27px}
body.pk-tema .pk-nav-tel,body.pk-tema .nav-tel{font-size:.86rem !important;gap:5px !important;padding:0 2px !important}
body.pk-tema .pk-nav-tel svg,body.pk-tema .nav-tel svg{width:14px !important;height:14px !important}
body.pk-tema nav .lang-pill a{font-size:.62rem;padding:0 .26rem}
@media(max-width:440px){body.pk-tema nav .nav-logo{font-size:1.08rem;gap:5px}body.pk-tema nav .nav-logo svg,body.pk-tema nav .nav-logo .nb{width:16px;height:22px}body.pk-tema .pk-nav-tel,body.pk-tema .nav-tel{font-size:.8rem !important}body.pk-tema .pk-nav-tel svg,body.pk-tema .nav-tel svg{display:inline-block !important;width:12px !important;height:12px !important}body.pk-tema nav .lang-pill a{padding:0 .18rem}}
@media(max-width:350px){body.pk-tema .pk-nav-tel svg,body.pk-tema .nav-tel svg{display:none !important}}
.pk-bant{position:absolute;top:58px;right:0;z-index:90;width:118px;height:118px;overflow:hidden;pointer-events:none}
.pk-bant span{position:absolute;top:27px;right:-44px;width:178px;transform:rotate(45deg);background:linear-gradient(135deg,#DC2626,#B91C1C);color:#fff;text-align:center;font:800 .6rem/1 %(f)s;letter-spacing:.09em;text-transform:uppercase;padding:7px 0;box-shadow:0 4px 12px rgba(127,29,29,.35);pointer-events:auto;text-decoration:none}
@media(max-width:899px){.pk-bant{width:104px;height:104px}.pk-bant span{top:24px;right:-42px;width:172px;font-size:.5rem;letter-spacing:.05em;padding:6px 0}body.pk-tema .h-badge{max-width:calc(100%% - 92px);letter-spacing:.1em;line-height:1.45}body.pk-tema .hero-badge{max-width:calc(100%% - 92px);white-space:normal;line-height:1.35;text-align:left}}
@media(min-width:900px){.pk-bant{width:150px;height:150px}.pk-bant span{top:36px;right:-50px;width:220px;font-size:.7rem;padding:9px 0}}
""" % {"f": SISTEM_FONT, "c": CEVIZ})


def pk_bant(fiyat_url, aylar, ek):
    ay = aylar[datetime.date.today().month - 1]
    return ('<a class="pk-bant" href="%s"><span id="pk-bant-y">%s %s</span></a>'
            '<script>(function(){var a=%s,e=document.getElementById("pk-bant-y");if(!e)return;var t=a[new Date().getMonth()]+" %s";if(e.textContent!==t)e.textContent=t;'
            'var n=document.querySelector("nav");if(n){var y=n.getBoundingClientRect().bottom+scrollY;if(y>0)e.parentNode.style.top=y+"px"}})()</script>') % (
        fiyat_url, ay, ek, json.dumps(aylar, ensure_ascii=False), ek)


AYLAR_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
PK_EN_YOL = lambda yol: yol.replace(".html", "-en.html")
PK_EKSIK = []
PK_KAYIT = {}


def en_link_harita():
    harita = {"/": "/index-en.html", "/landing/villa-bakim-paketi.html": "/landing/villa-maintenance-package-en.html"}
    for ad in os.listdir(os.path.join(KOK, "landing")):
        if ad.endswith("-en.html") and os.path.exists(os.path.join(KOK, "landing", ad.replace("-en.html", ".html"))):
            harita["/landing/" + ad.replace("-en.html", ".html")] = "/landing/" + ad
    for yol in ["landing/" + g for g in D.GENEL.values()] + [D.PARKE_FIYAT_URL.lstrip("/")] + ["landing/" + D.DOSYA[t] % bk for t in D.TUR for bk in D.BOLGE]:
        harita["/" + yol] = "/" + PK_EN_YOL(yol)
    return harita


def en_uret(tr_yol, h, bolge=None):
    """Türkçe branş sayfasından İngilizcesini üretip yazar."""
    import en_ceviri as PE
    import en_sozluk as PS
    en_yol = PK_EN_YOL(tr_yol)
    fy = "/" + D.PARKE_FIYAT_URL.lstrip("/")
    tr_bant = pk_bant(fy, AYLAR_TR, "İndirimleri") if 'class="pk-bant"' in h else ""
    en_bant = pk_bant(PK_EN_YOL(fy), AYLAR_EN, "Deals") if tr_bant else ""
    kayit = {} if os.environ.get("PK_CIKAR") else None
    h2, eksik = PE.ingilizce(h, PS.SOZ, tr_yol, en_yol, SITE, en_link_harita(), bolge, D.BOLGE.get(bolge), tr_bant, en_bant, kayit=kayit)
    if kayit is not None:
        PK_KAYIT[en_yol] = {k: sorted(v) for k, v in kayit.items()}
        return
    if "fiyat" in tr_yol:
        assert "reklam:reklamMi()}" in h2
        h2 = h2.replace("reklam:reklamMi()}", "reklam:reklamMi(),dil:'en'}", 1)
    PK_EKSIK.extend((en_yol,) + x for x in eksik)
    yaz(en_yol, h2)


# Branş renkleri: mavi tonların yerine geçecek değerler.
# metin: telefon, vurgu yazısı, h1 2. satır · bar: alt şerit (rgba) · d/dy: arama düğmesi zemini ve yazısı
BT = {
    "parke": {"metin": "#5A3A28", "bar": CEVIZ, "b72": "96,66,48",
              "esle": [("#1E40AF", "#5A3A28"), ("#1D4ED8", "#7A4B2C"), ("#3B82F6", "#B4733F"), ("#2563EB", "#8B5A35"), ("#1E3A8A", "#4A2F21"),
                       ("30,64,175", "90,58,40"), ("29,78,216", "122,75,44"), ("59,130,246", "180,115,63"), ("37,99,235", "139,90,53")],
              "d": "rgba(62,42,31,.92) url(/assets/parke/doku.webp) center/1200px 200px", "dy": "#fff", "c": CEVIZ},
    "elektrik": {"metin": "#2D6F8C", "bar": "38,94,119", "b72": "61,130,160",
                 "esle": [("#1E40AF", "#2D6F8C"), ("#1D4ED8", "#2A6C88"), ("#3B82F6", "#6FA9C2"), ("#2563EB", "#347C9C"), ("#1E3A8A", "#22566D"),
                          ("30,64,175", "45,111,140"), ("29,78,216", "42,108,136"), ("59,130,246", "111,169,194"), ("37,99,235", "52,124,156")],
                 "d": "rgba(45,111,140,.94)", "dy": "#fff", "c": "45,111,140"},
    "klima": {"metin": "#2C78A0", "bar": "120,185,215", "b72": "120,185,215",
              "esle": [("#1E40AF", "#2C78A0"), ("#1D4ED8", "#2A77A0"), ("#3B82F6", "#5AA3CB"), ("#2563EB", "#3A8BB6"), ("#1E3A8A", "#1F5A78"),
                       ("30,64,175", "44,120,160"), ("29,78,216", "42,119,160"), ("59,130,246", "90,163,203"), ("37,99,235", "58,139,182")],
              "d": "#9FD3EC", "dy": "#0F3A50", "c": "58,139,182"},
    "uydu": {"metin": "#2B3A6B", "bar": "36,48,90", "b72": "70,86,140",
             "esle": [("#1E40AF", "#2B3A6B"), ("#1D4ED8", "#3B4F8F"), ("#3B82F6", "#7484B8"), ("#2563EB", "#34467F"), ("#1E3A8A", "#1F2A50"),
                      ("30,64,175", "43,58,107"), ("29,78,216", "59,79,143"), ("59,130,246", "116,132,184"), ("37,99,235", "52,70,127")],
             "d": "rgba(43,58,107,.94)", "dy": "#fff", "c": "43,58,107"},
    "guvenlik": {"metin": "#9C4A35", "bar": "130,60,43", "b72": "176,104,84",
                 "esle": [("#1E40AF", "#9C4A35"), ("#1D4ED8", "#A4513A"), ("#3B82F6", "#D08A72"), ("#2563EB", "#A65039"), ("#1E3A8A", "#7A3828"),
                          ("30,64,175", "156,74,53"), ("29,78,216", "164,81,58"), ("59,130,246", "208,138,114"), ("37,99,235", "166,80,57")],
                 "d": "rgba(156,74,53,.94)", "dy": "#fff", "c": "156,74,53"},
    "montaj": {"metin": "#3B4249", "bar": "52,58,64", "b72": "96,104,112",
               "esle": [("#1E40AF", "#3B4249"), ("#1D4ED8", "#525B64"), ("#3B82F6", "#8A949E"), ("#2563EB", "#4A525A"), ("#1E3A8A", "#2B3035"),
                        ("30,64,175", "59,66,73"), ("29,78,216", "82,91,100"), ("59,130,246", "138,148,158"), ("37,99,235", "74,82,90")],
               "d": "rgba(59,66,73,.94)", "dy": "#fff", "c": "59,66,73"},
}


# Site ölçümü: ziyaret, süre ve arama / WhatsApp / Fiyat Hesapla / form tıklamaları → Supabase web_olay() → ERP Reklam › Site Trafiği.
# Kişisel veri yok: yalnızca sekme kapanınca silinen rastgele oturum numarası. Botlar ve ?ben=1 ile işaretlenen cihazlar sayılmaz.
OLC_JS = (
    "(function(){try{var U='%(sb)s/rest/v1/rpc/web_olay',K='%(key)s',L=location,S=sessionStorage,N=navigator;"
    "var m=/[?&]ben=([01])/.exec(L.search);if(m)localStorage.setItem('gt-ben',m[1]);"
    "if(localStorage.getItem('gt-ben')==='1'||N.webdriver||/bot|crawl|spider|slurp|lighthouse|headless|preview|facebookexternalhit/i.test(N.userAgent))return;"
    "var o=S.getItem('gt-fh-o');if(!o){o=Date.now().toString(36)+Math.random().toString(36).slice(2,10);S.setItem('gt-fh-o',o)}"
    "if(/[?&](gclid|gbraid|wbraid)=|utm_medium=(cpc|ppc|paid)/.test(L.search))S.setItem('gt_reklam','1');"
    "var k=S.getItem('gt-k'),rf=S.getItem('gt-kr')||'';if(!k){var h='';try{h=document.referrer?new URL(document.referrer).hostname:''}catch(e){}"
    "k=/(^|\\.)google\\./.test(h)?'google':(!h||/gunelektrikklima/.test(h))?'dogrudan':'diger';if(k==='diger'){rf=h.replace(/^www\\./,'');S.setItem('gt-kr',rf)}S.setItem('gt-k',k)}"
    "if(S.getItem('gt_reklam')==='1')k='reklam';"
    "var s=L.pathname.replace(/^\\//,''),c=/Mobi|Android|iPhone|iPad/i.test(N.userAgent)?'mobil':'masaustu';"
    "function g(t,x){var b={tur:t,oturum:o,sayfa:s,kaynak:k,ref:rf,cihaz:c};for(var i in x)b[i]=x[i];"
    "try{fetch(U,{method:'POST',keepalive:true,headers:{apikey:K,Authorization:'Bearer '+K,'Content-Type':'application/json'},body:JSON.stringify({p:b})}).catch(function(){})}catch(e){}}"
    "var gor=0,son=Date.now(),acik=document.visibilityState!=='hidden';"
    "document.addEventListener('visibilitychange',function(){if(document.visibilityState==='hidden'){if(acik){gor+=Date.now()-son;acik=false}g('sure',{sure:Math.round(gor/1000)})}else{acik=true;son=Date.now()}});"
    "function bas(){setTimeout(function(){g('giris')},800)}if(document.readyState==='complete')bas();else addEventListener('load',bas);"
    "document.addEventListener('click',function(e){var a=e.target&&e.target.closest&&e.target.closest('a');if(!a)return;var h=a.getAttribute('href')||'',t='';"
    "if(/^tel:/.test(h))t='tel';else if(/wa\\.me|api\\.whatsapp|whatsapp:/.test(h))t='wa';else if(/laminat-parke-fiyat/.test(h)&&!/laminat-parke-fiyat/.test(s))t='fiyat';if(!t)return;"
    "var z=a.closest('.gt-bar,.fh-bar')?'bar':a.closest('nav,header,.nav-drawer')?'menu':a.closest('#s-hero,.hero,.fh-hero')?'hero':a.closest('footer')?'alt':'sayfa';g(t,{konum:z})},true);"
    "document.addEventListener('submit',function(){g('form',{konum:'form'})},true)"
    "}catch(e){}})();"
) % {"sb": D.OLCUM["sb"], "key": D.OLCUM["sb_key"]}


def olc_ekle(h):
    """Ölçüm kodunu sayfanın sonuna ekler (varsa yeniler)."""
    h = re.sub(r'<script id="gt-olc">.*?</script>\n?', "", h, flags=re.S)
    return h.replace("</body>", '<script id="gt-olc">%s</script>\n</body>' % OLC_JS, 1)


# WhatsApp düğmelerinin hazır mesajı: branş ana sayfasında yalnız branş, bölge sayfasında bölge + branş
WA_AD = {"elektrik": "Elektrik", "klima": "Klima", "uydu": "Uydu ve Çanak Anten", "guvenlik": "Güvenlik Kamerası ve Alarm",
         "montaj": "Montaj", "parke": "Laminat Parke"}


def wa_metin(k, bolge_ad=None):
    return "Merhaba, %s%s hizmeti ile ilgili bilgi almak istiyorum." % ((bolge_ad + " ") if bolge_ad else "", WA_AD[k])


def brans_tema(h, k, bant=None):
    """Branş sayfalarına tema uygular: font dosyaları kalkar, mavi → branş rengi; parkede doku ve indirim bandı."""
    T = BT[k]
    if bant is None:
        bant = k == "parke"
    h = re.sub(r"@font-face\{[^}]*\}", "", h)
    h = re.sub(r'<link rel="preload" href="/fonts/[^"]+" as="font"[^>]*>\n?', "", h)
    h = re.sub(r"'(?:Inter|Barlow Condensed)',\s*", "", h)
    h = h.replace("Inter,system-ui", "system-ui").replace("Inter,Arial", "system-ui,Arial")
    h = h.replace("47,90,168", T["bar"]).replace("72,112,184", T["b72"]).replace("#2F5AA8", T["metin"])
    for mavi, yeni in T["esle"]:
        h = h.replace(mavi, yeni)
    h = h.replace("</head>", "<style>%s body.pk-tema{--bt-c:%s;--bt-d:%s;--bt-dy:%s}</style>\n</head>" % (PK_TEMA_CSS, T["c"], T["d"], T["dy"]), 1)
    h = h.replace("<body ", '<body class="pk-tema bt-%s" ' % k, 1)
    h = olc_ekle(h)
    # kapalı menü odak almasın (erişilebilirlik)
    h = h.replace('<div class="nav-drawer" id="navDrawer" aria-hidden="true">', '<div class="nav-drawer" id="navDrawer" aria-hidden="true" inert>', 1)
    h = h.replace("drawer.setAttribute('aria-hidden', String(!menuOpen));", "drawer.setAttribute('aria-hidden', String(!menuOpen));drawer.inert=!menuOpen;")
    h = h.replace("drawer.setAttribute('aria-hidden','true');", "drawer.setAttribute('aria-hidden','true');drawer.inert=true;")
    if bant:
        h = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + pk_bant("/" + D.PARKE_FIYAT_URL.lstrip("/"), AYLAR_TR, "İndirimleri"), h, count=1)
    return h


PK_HERO_JS = """<script>(function(){if(!matchMedia('(max-width:1099px)').matches)return;
var h=document.querySelector('#s-hero .hero-h1'),sub=document.querySelector('#s-hero .hero-sub'),f=document.querySelector('#s-hero .pk-hero'),b=f&&f.previousElementSibling,w=-1;
if(!h||!f||!b)return;function alt(el){var y=el.offsetHeight,e=el;while(e){y+=e.offsetTop;e=e.offsetParent;}return y;}
function ayarla(zorla){if(!zorla&&innerWidth===w)return;w=innerWidth;var vh=innerHeight,fs=Math.min(Math.max(innerWidth*.118,40),62);
h.style.marginBottom='';if(sub)sub.style.marginBottom='';h.style.fontSize=fs+'px';
while(alt(b)>vh-14&&fs>36){fs-=2;h.style.fontSize=fs+'px';}
var art=vh-28-alt(b);if(art>0&&sub){h.style.marginBottom=(19+Math.min(art*.35,60))+'px';sub.style.marginBottom=(32+Math.min(art*.45,80))+'px';}
f.style.marginTop=Math.max(26,vh-alt(b)+18)+'px';}
ayarla(1);addEventListener('resize',function(){ayarla()});addEventListener('load',function(){ayarla(1)});if(document.fonts)document.fonts.ready.then(function(){ayarla(1)});})();</script>"""


PK_RENK = ('<section class="pk-renk"><div class="pk-renk-i"><span class="pk-renk-ik" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
           '<path d="M12 3a9 9 0 100 18c1.1 0 1.7-.8 1.7-1.7 0-.5-.2-.9-.5-1.2-.3-.3-.5-.7-.5-1.2 0-.9.8-1.7 1.7-1.7H16a5 5 0 005-5c0-4-4-7.2-9-7.2z"/>'
           '<circle cx="7.5" cy="11" r="1.2"/><circle cx="10.5" cy="7" r="1.2"/><circle cx="15" cy="7.5" r="1.2"/></svg></span>'
           '<div><div class="pk-renk-t">Ücretsiz Hizmet</div><h2>Odanızda Hangi Renk Nasıl Durur?</h2>'
           '<p>Odanızın fotoğrafını WhatsApp\'tan gönderin; farklı parke renklerinin odanızda nasıl duracağını sizin için ücretsiz hazırlayalım. Karar vermeden önce görün.</p></div></div></section>')


def pk_galeri(sec_cls="section"):
    return ('<section class="%s"><div class="sec-tag cy navy">Bitmiş İşten İlham</div><h2 class="sec-h2">Evinize Yakışan Zemin</h2>'
            '<p class="sec-desc">Doğru zemin evin bütün havasını değiştirir. Keşifte odanın aldığı ışığı, genişliğini ve yüksekliğini, mobilyalarınızı ve duvar renklerinizi '
            'birlikte değerlendiriyoruz; küçük odayı ferahlatan açık tonları, geniş salona sıcaklık katan desenleri ve en doğru döşeme yönünü sizinle birlikte seçiyoruz.</p>'
            '<div class="pk-gal"><figure>%s<figcaption>Aydınlık salon, sıcak tonlu laminat</figcaption></figure><figure>%s<figcaption>Koyu tonlu laminat, doğal dokular</figcaption></figure></div></section>') % (
        sec_cls, pk_resim("aydinlik", "Sıcak tonlu laminat parke döşenmiş aydınlık ve geniş salon", "(min-width:760px) 55vw, 100vw"),
        pk_resim("koyu", "Koyu tonlu laminat parke döşenmiş, deri koltuklu oturma odası", "(min-width:760px) 45vw, 100vw"))


def pk_kartela_bolum(sec_cls="section"):
    return """<section class="%s"><div class="pk-kartela">
  <div><div class="sec-tag mg amber">Kartela ve Ürün</div><h2 class="sec-h2">Kartelalardan Seçin,<br>Ürünü Biz Getirelim</h2>
  <p class="sec-desc">Renk ve modeli evinizde, kendi ışığınızda seçersiniz. Seçtiğiniz parkeyi mağazadan alıp getirir, söküm ve şilteden süpürgeliğe kadar bütün işi tek ekiple bitiririz. İsterseniz kendi aldığınız ürünü de döşeriz.</p>
  <ul class="pk-madde"><li>Ücretsiz keşif: yerinde ölçü, zemin kontrolü ve net teklif</li><li>Işığa, mobilyaya ve duvar renklerine göre renk ve desen önerisi</li><li>Parke işi olmadan tek başına süpürgelik işi de alıyoruz</li></ul>
  </div>
  <div class="pk-foto">%s</div>
</div></section>""" % (sec_cls, pk_resim("kartela", "Elde tutulan laminat parke kartelası: farklı renk ve desen örnekleri", "(min-width:900px) 52vw, 100vw"))


URETILEN = []  # (yol, en_yol, oncelik)

# ── Şehir sayfaları ───────────────────────────────────────────────────────
DOSYA = D.DOSYA
GENEL = D.GENEL
for tur_k, tur in D.TUR.items():
    for b_k, b in D.BOLGE.items():
        yol = "landing/" + DOSYA[tur_k] % b_k
        en = "landing/" + (DOSYA[tur_k] % b_k).replace(".html", "-en.html")
        ad = "%s %s" % (b["ad"], tur["baslik"])
        if tur_k in ("klima", "elektrik"):
            title = "%s | 7/24 %s — %s" % (ad, "Özel Klima Servisi" if tur_k == "klima" else "Acil Elektrikçi", F["ad"])
        else:
            title = "%s | %s — %s" % (ad, tur["title_ek"], F["ad"])
        desc = tur["ozet"].format(de=b["de"]) + " %s %s içinde." % (b["ye"], b["sure"])
        wa_m = wa_metin(tur_k, b["ad"])
        pk = tur_k == "parke"
        sorular = sss_coz(D.SSS[tur_k], b_k)
        baglar = [("%s %s" % (b["ad"], D.TUR[t]["baslik"]), "/landing/" + DOSYA[t] % b_k) for t in D.TUR if t != tur_k]
        baglar += [("%s %s" % (x["ad"], tur["baslik"]), "/landing/" + DOSYA[tur_k] % k) for k, x in D.BOLGE.items() if k != b_k]
        baglar += [("Tüm Bölgeler: %s" % D.GENEL_AD[tur_k], "/landing/" + GENEL[tur_k]), ("Gün Teknik Ana Sayfa", "/")]
        govde = "\n".join([
            kahraman(tur["rozet"].format(ye=b["ye"], sure=b["sure"]) if tur.get("rozet") else "7/24 · %s %s içinde" % (b["ye"], b["sure"]),
                     b["ad"], tur["baslik"], tur["ozet"].format(de=b["de"]), wa_m,
                     ek='<figure class="pk-hero">%s</figure>' % pk_resim("salon", "Laminat parke döşenmiş aydınlık salon", "(min-width:900px) 820px, 100vw", eager=True) if pk else "",
                     pk=pk),
            PK_RENK if pk else "",
            pk_kartela_bolum() if pk else "",
            istatistik(b["sure"], "%s ulaşım" % b["ye"], pk=pk),
            '<section class="section bg2" style="padding-top:48px;"><div class="sec-tag amber">Hizmetlerimiz</div><h2 class="sec-h2">%s %s</h2>%s%s</section>' % (
                e(b["de"]), e(tur["h2"]), kart_html(tur["kartlar"]),
                ('<div class="pk-ikili"><figure>%s</figure><figure>%s</figure></div>' % (
                    pk_resim("montaj", "Usta laminat parke panellerini kilitleyerek döşüyor", "(min-width:700px) 46vw, 100vw"),
                    pk_resim("silte", "Yeşil şilte üzerine döşenen gri laminat parke", "(min-width:700px) 46vw, 100vw"))) if pk else ""),
            pk_galeri() if pk else
            '<section class="section"><div class="sec-tag navy">Fiyatlar</div><h2 class="sec-h2">%s</h2>%s</section>' % (
                "Güncel Klima Fiyatları" if tur_k == "klima" else "Keşif ve Fiyat", fiyat_html(tur["fiyatlar"])),
            """<section class="section bg2"><div class="sec-tag amber">%s</div><h2 class="sec-h2">%s %s</h2>
  <p class="sec-desc">%s</p>
  <div class="bolge-grid">
    <div class="bolge-kutu gt-bel"><h3>Bu bölgede sık karşılaştığımız işler</h3><ul>%s</ul></div>
    <div class="bolge-kutu gt-bel"><h3>Geldiğimiz mahalleler</h3><div class="gt-chips">%s</div>
      <div class="bolge-sure"><b>%s</b><span>%s ortalama ulaşım süremiz. 7/24 arayabilirsiniz.</span></div></div>
  </div></section>""" % (e(b["ad"]), e(b["de"]), "Hizmet Bölgemiz", e(b["tanitim"]),
                         "".join("<li>%s</li>" % e(i) for i in tur["isler"][b_k]),
                         "".join("<span>%s</span>" % e(m) for m in b["mahalle"]), e(b["sure"]), e(b["ye"])),
            marka_bolumu() if tur_k == "klima" else "",
            '<section class="section%s"><div class="sec-tag navy">Neden %s?</div><h2 class="sec-h2">Hızlı, Açık Fiyatlı, Garantili</h2>%s</section>' % (" bg2" if tur_k == "klima" else "", e(F["ad"]), neden_html(PK_NEDEN if pk else None)),
            yorum_bolumu() if tur_k != "klima" else yorum_bolumu().replace('class="section bg2"', 'class="section"'),
            '<section class="section%s"><div class="sec-tag amber">Sık Sorulanlar</div><h2 class="sec-h2">%s Hakkında Sorular</h2>%s</section>' % (" bg2" if tur_k == "klima" else "", e(ad), sss_html(sorular)),
            ic_baglanti("Diğer Bölgeler ve Hizmetler", baglar),
            son_cta("%s Hemen Ulaşın" % b["de"], "%s %s içinde yanınızdayız. Arayın ya da WhatsApp'tan fotoğraf gönderin." % (b["ye"], b["sure"]), wa_m),
            ("<style>%s</style>%s" % (PK_CSS, PK_KREDI)) if pk else "",
        ])
        hizmet = {"@type": "Service", "name": ad, "serviceType": tur["hizmet_adi"], "provider": {"@id": SITE + "/#isletme"},
                  "areaServed": {"@type": "City", "name": b["ad"]}, "url": SITE + "/" + yol}
        if tur_k == "klima":
            hizmet["offers"] = [{"@type": "Offer", "name": D.FIYAT[k]["ad"], "price": D.FIYAT[k]["sayi"], "priceCurrency": "TRY"} for k in ("bakim", "montaj")]
        graph = [isletme_schema(tur["schema"]), hizmet, sss_schema(sorular),
                 {"@type": "BreadcrumbList", "itemListElement": [
                     {"@type": "ListItem", "position": 1, "name": "Ana Sayfa", "item": SITE + "/"},
                     {"@type": "ListItem", "position": 2, "name": D.GENEL_AD[tur_k], "item": SITE + "/landing/" + GENEL[tur_k]},
                     {"@type": "ListItem", "position": 3, "name": ad, "item": SITE + "/" + yol}]}]
        en_var = True
        html_ = sayfa(yol, title, desc, govde, graph, en=en if en_var else None, wa_metin=wa_m, uyari=tur.get("uyari", tur_k))
        html_ = brans_tema(html_, tur_k)
        if pk:
            html_ = html_.replace(SITE + "/og-image.jpg", SITE + "/assets/parke/parke-og.jpg").replace("ortalama ulaşım süremiz. 7/24 arayabilirsiniz.", "ortalama ulaşım süremiz. Keşif randevusu için arayabilirsiniz.").replace("<body data-gt-wa=", '<body data-gt-etiket="Ücretsiz Keşif" data-gt-wa=', 1)
        yaz(yol, html_)
        en_uret(yol, html_, b_k)
        URETILEN.append((yol, en, "0.8"))

# ── Branş genel siteleri (eski ana sayfanın tek branşlı hâli) ─────────────
BRANS_SABLON = oku("_build/templates/brans.html")
IKON_RENK = {"mg": "#D97706", "cy": "#1A3060"}


def ikon(ad, renk=None, kalin="1.5"):
    return '<svg viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="%s">%s</svg>' % (renk or "currentColor", kalin, BV.IKON[ad])


PANEL = """    <div class="svc-panel %(r)s px" data-from="bottom" data-speed="1.0" data-delay="%(d)s" role="button" tabindex="0" aria-expanded="false">
      <div class="svc-preview" aria-hidden="true">%(ikp)s</div>%(foto)s
      <div class="svc-num %(r)s">%(no)s</div>
      <div class="svc-icon %(r)s">%(ik)s</div>
      <h3 class="svc-h3">%(bas)s</h3>
      <p class="svc-short">%(kisa)s</p>
      <div class="svc-more"><p>%(uzun)s</p></div>
      <div class="svc-tog"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M6 9l6 6 6-6"/></svg>Detay</div>
    </div>"""


def paneller_html(liste):
    c = []
    for i, p_ in enumerate(liste):
        ik, bas, kisa, uzun = p_[:4]
        r = "mg" if i % 4 in (0, 3) else "cy"
        if len(p_) > 4:
            foto = '\n      <div class="svc-foto">%s</div>' % pk_resim(p_[4], bas.replace("&amp;", "ve"), "(min-width:900px) 30vw, 100vw")
        else:
            foto = ""
        c.append(PANEL % dict(r=r, d=(i % 4) * 60, ikp=ikon(ik, kalin="0.8"), no="%02d" % (i + 1), ik=ikon(ik, IKON_RENK[r]),
                              bas=bas, kisa=kisa, uzun=uzun, foto=foto))
    return "\n".join(c)


NEDEN_BLOK = """  <div class="sorb sorb-%(kr)s" aria-hidden="true"></div>
  <div class="two-col%(rev)s" style="margin-bottom:100px;">
    <div class="kpi-card kpi-%(kr)s px" data-from="%(yon)s" data-speed="1.0">
      <div class="kpi-l">%(kl)s</div>
      <div class="kpi-n" data-count="%(sayi)s" data-suffix="%(ek)s">%(gor)s</div>
      <div class="kpi-s">%(alt)s</div>
      <div class="kpi-trend up">%(trend)s</div>
      <div class="kpi-progress"><div class="kpi-progress-fill" data-fill="%(dolu)s"></div></div>
    </div>
    <div class="feat-col">
      <div class="px" data-from="bottom" data-speed="1.0"><div class="sec-tag %(renk)s">%(etiket)s</div></div>
      <div class="px" data-from="bottom" data-speed="0.95" data-delay="60"><h2 class="sec-h2">%(h2)s</h2></div>
%(maddeler)s
    </div>
  </div>"""
NEDEN_MADDE = """      <div class="feat-pt px" data-from="bottom" data-speed="1.0" data-delay="%d">
        <div class="fdot %s"></div>
        <div><h3>%s</h3><p>%s</p></div>
      </div>"""


def neden_brans_html(bloklar):
    c = []
    for i, bl in enumerate(bloklar):
        kl, sayi, ek, gor, alt, trend, dolu = bl["kpi"]
        renk, etiket = bl["tag"]
        kr = "mg" if i % 2 == 0 else "cy"
        c.append(NEDEN_BLOK % dict(kr=kr, rev="" if i % 2 == 0 else " rev", yon="left" if i % 2 == 0 else "right", kl=kl, sayi=sayi, ek=ek,
                                   gor=gor, alt=alt, trend=trend, dolu=dolu, renk=renk, etiket=etiket, h2=bl["h2"],
                                   maddeler="\n".join(NEDEN_MADDE % (80 + j * 60, renk, a, b) for j, (a, b) in enumerate(bl["maddeler"]))))
    return "\n\n".join(c)


DETAY = """    <div class="acc-item %s">
      <button class="acc-btn" aria-expanded="false">%s<span class="acc-arr"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 5v14M5 12l7 7 7-7"/></svg></span></button>
      <div class="acc-body"><div class="acc-inner">
        %s
      </div></div>
    </div>"""


def detay_html(liste):
    return "\n".join(DETAY % x for x in liste)


H1_STIL = [
    "display:block;color:#0F1E3C;font-size:1.12em;opacity:1;letter-spacing:.01em;",
    "display:block;color:#1E40AF;font-size:1.04em;opacity:0.92;text-shadow:0 0 20px rgba(30,64,175,.18), 0 0 60px rgba(30,64,175,.08);letter-spacing:-.005em;",
    "display:block;color:#1D4ED8;font-size:0.97em;opacity:0.82;text-shadow:0 0 30px rgba(29,78,216,.30), 0 0 80px rgba(29,78,216,.14);letter-spacing:-.01em;",
    "display:block;color:#3B82F6;font-size:0.88em;opacity:0.68;text-shadow:0 0 20px rgba(59,130,246,.35), 0 0 60px rgba(59,130,246,.18), 0 0 120px rgba(59,130,246,.08);letter-spacing:-.015em;",
]
H1_SATIR = """      <span class="px h1-line" data-px-y="0" data-speed-exit="%.1f" id="h%d">
        <span id="h%di" style="%s">%s</span>
      </span>"""
MARKA_BOLUM = """<!-- ═══ MARKALAR ═══ -->
<section id="s-markalar" class="section bg2">
  <div class="px" data-from="bottom" data-speed="1.0"><div class="sec-tag cy">Tüm Markalar</div></div>
  <div class="px" data-from="bottom" data-speed="0.95" data-delay="40"><h2 class="sec-h2">Tüm Markalar İçin Özel Servis</h2></div>
  <div class="px" data-from="bottom" data-speed="0.95" data-delay="60"><p class="sec-desc" style="margin-bottom:22px;">Aşağıdakiler dahil tüm marka klimalara bakım, arıza ve montaj hizmeti veriyoruz. Yetkili servis değiliz; garanti ve sıfır ürün için direkt marka ile görüşünüz.</p></div>
  <div class="gt-chips px" data-from="bottom" data-speed="0.9" data-delay="80">%s</div>
</section>"""
LS_KUTU = """<div class="ls-box" id="lsBox" role="dialog" aria-label="Dil önerisi">
  <p>Tarayıcı diliniz Türkçe değil. Bu sayfayı İngilizce görüntülemek ister misiniz?</p>
  <div class="ls-btns">
    <a href="/%s" class="ls-yes rip">View in English</a>
    <button class="ls-no" onclick="dismissLang()">Hayır, teşekkürler</button>
  </div>
</div>"""

BRANS_URET = []
for k, B in BV.BRANS.items():
    yol = "landing/" + GENEL[k]
    kanonik = SITE + "/" + yol
    tur = D.TUR[k]
    ad_genel = D.GENEL_AD[k]
    pk = k == "parke"
    sorular = sss_coz(D.SSS[k]) + sss_coz(["sure_genel"] if pk else ["sure_genel", "saat"])
    wa_m = wa_metin(k)
    en = B["en"]
    if en:
        hreflang = ('<link rel="alternate" hreflang="tr" href="%s"/>\n<link rel="alternate" hreflang="en" href="%s/%s"/>\n'
                    '<link rel="alternate" hreflang="x-default" href="%s"/>') % (kanonik, SITE, en, kanonik)
        dil = '<div class="lang-pill"><a href="/%s" class="on">TR</a><a href="/%s">EN</a></div>' % (yol, en)
        ls = LS_KUTU % en
    else:
        hreflang = dil = ls = ""
    bolge_link = ('<div class="px" data-from="bottom" data-speed="0.95" data-delay="60" style="margin-top:28px;">'
                  '<p class="sec-desc" style="margin-bottom:14px;">Bölgenize özel sayfamız: geldiğimiz mahalleler, ulaşım süremiz ve o bölgede sık yaptığımız işler.</p>'
                  '<div class="gt-chips">%s</div></div>') % "".join(
        '<a href="/landing/%s">%s %s</a>' % (DOSYA[k] % bk, e(D.BOLGE[bk]["ad"]), e(tur["baslik"])) for bk in BV.BOLGE_SIRA)
    diger = '<div class="gt-chips" style="margin-top:12px;">%s<a href="/">Gün Teknik Ana Sayfa</a></div>' % "".join(
        '<a href="/landing/%s">%s</a>' % (GENEL[t], e(D.GENEL_AD[t])) for t in GENEL if t != k)
    bolge_detay = "<p>%s; Dalyan dahil.</p><ul>%s</ul><p>Diğer hizmetlerimiz:</p>%s" % (
        e(F["bolge_metin"]),
        "".join('<li><a href="/landing/%s" style="color:var(--mg);text-decoration:underline;">%s %s</a>: %s %s içinde.</li>' % (
            DOSYA[k] % bk, e(D.BOLGE[bk]["ad"]), e(tur["baslik"]), e(D.BOLGE[bk]["ye"]), e(D.BOLGE[bk]["sure"])) for bk in BV.BOLGE_SIRA),
        diger)
    detay = B["detay"] + [("cy" if len(B["detay"]) % 2 == 0 else "mg", "Hizmet Bölgemiz — %s" % e(ad_genel), bolge_detay)]
    markalar = MARKA_BOLUM % ("".join("<span>%s</span>" % e(m) for m in D.MARKALAR) + "<span>ve diğer tüm markalar</span>") if k == "klima" else ""
    h1 = "\n".join(H1_SATIR % (.5 + i * .1, i + 1, i + 1, H1_STIL[i], t) for i, t in enumerate(B["h1"]))
    hizmet = {"@type": "Service", "name": ad_genel, "serviceType": tur["hizmet_adi"], "provider": {"@id": SITE + "/#isletme"}, "url": kanonik,
              "areaServed": [{"@type": "City", "name": n} for n in ("Ortaca", "Dalyan", "Dalaman", "Köyceğiz")]}
    teklif = [{"@type": "Offer", "name": D.FIYAT[f]["ad"], "price": D.FIYAT[f]["sayi"], "priceCurrency": "TRY"} for f in B["fiyatlar"] if D.FIYAT[f]["sayi"]]
    if teklif:
        hizmet["offers"] = teklif
    graph = [isletme_schema(B["schema"]), hizmet, sss_schema(sorular),
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Ana Sayfa", "item": SITE + "/"},
                 {"@type": "ListItem", "position": 2, "name": ad_genel, "item": kanonik}]}]
    degis = {
        "{{B_TITLE}}": e(B["title"]), "{{B_DESC}}": e(B["desc"]), "{{B_KANONIK}}": kanonik, "{{B_HREFLANG}}": hreflang,
        "{{B_LD}}": ld(graph), "{{B_CSS}}": GT_CSS + (PK_CSS if pk else ""),
        "{{B_WA}}": e(wa_m), "{{B_WA_HREF}}": wa_href(wa_m), "{{B_DIL}}": dil, "{{B_LS}}": ls, "{{B_H1}}": h1, "{{B_SUB}}": B["sub"],
        "{{B_GT_BTN}}": gt_buton(" rip px", ' data-px-y="0" data-speed-exit="0.45" data-exit-x="18"'),
        "{{B_UYARI}}": D.UYARI[B["uyari"]], "{{B_SVC_H2}}": B["svc_h2"], "{{B_SVC_DESC}}": B["svc_desc"],
        "{{B_PANELLER}}": paneller_html(B["paneller"]), "{{B_NEDEN}}": neden_brans_html(B["neden"]),
        "{{B_ACIL_DESC}}": B["acil_desc"], "{{B_ACIL}}": B["acil"], "{{B_BOLGE_LINK}}": bolge_link,
        "{{B_FORM_OPT}}": "".join("<option>%s</option>" % e(o) for o in B["form"]),
        "{{B_MARKALAR}}": markalar, "{{B_FIYAT_H2}}": B["fiyat_h2"],
        "{{B_FIYAT}}": ('<div class="pk-fiyat-kutu"><p>Ölçünüzü ve istediğiniz hizmetleri girin; montaj, söküm, süpürgelik, şilte ve ek işlerin size özel fırsat fiyatını Fiyat Hesapla sayfamızda hemen görün. '
                        'Teklifinizi tek dokunuşla WhatsApp\'tan bize gönderebilirsiniz.</p>%s</div>' % (PK_FIYAT_BTN % " buyuk")) if pk else fiyat_html(B["fiyatlar"]),
        "{{B_HERO_BTN}}": (PK_FIYAT_BTN % " px" ).replace('class="pk-fiyat-btn px"', 'class="pk-fiyat-btn px" data-px-y="0" data-speed-exit="0.5" data-exit-x="0"') if pk else "",
        "{{B_HERO_GORSEL}}": ('<figure class="pk-hero">%s</figure>' % pk_resim("salon", "Laminat parke döşenmiş aydınlık salon", "(min-width:1100px) 40vw, 100vw", eager=True) + PK_HERO_JS) if pk else "",
        "{{B_EK_BOLUM}}": (PK_RENK + pk_kartela_bolum("section pk-ust")) if pk else "",
        "{{B_GALERI}}": pk_galeri() if pk else "",
        "{{B_KREDI}}": PK_KREDI if pk else "",
        "{{B_NAV_TEL}}": '<a href="tel:%s" class="pk-nav-tel" aria-label="Telefonla ara: %s">%s<span>%s</span></a>' % (F["tel"], F["tel_gorunen"], IKON_TEL, F["tel_kisa"]),
        "{{B_SSS}}": sss_html(sorular), "{{B_DETAY}}": detay_html(detay),
        "{{ALT_BAGLANTI}}": '<div class="gt-ft-links" role="navigation" aria-label="Alt bağlantılar"><a href="/">Ana Sayfa</a>%s<a href="/landing/villa-bakim-paketi.html">Villa Bakım</a><a href="/kvkk.html">KVKK</a><a href="/gizlilik.html">Gizlilik ve Çerezler</a></div>' % brans_linkleri(),
    }
    h_ = BRANS_SABLON
    for a_, b_ in degis.items():
        assert a_ in h_, a_
        h_ = h_.replace(a_, b_)
    if pk:  # parkede acil hizmet yok: 7/24 ve acil ifadeleri keşif ve randevuya çevrilir
        h_ = h_.replace(SITE + "/og-image.jpg", SITE + "/assets/parke/parke-og.jpg")
        for a_, b_ in (('<span class="h-dot" aria-hidden="true"></span>7/24 Acil Hizmet', '<span class="h-dot" aria-hidden="true"></span>Ücretsiz Görselleştirme ve Projelendirme'),
                       ('<div class="stat-n mg">7/24</div>\n      <div class="stat-l">Acil Servis</div>',
                        '<div class="stat-n mg" style="font-size:1.4rem;letter-spacing:-.03em;">Ücretsiz</div>\n      <div class="stat-l">Keşif ve Teklif</div>'),
                       ('<div class="sec-tag mg" style="justify-content:center;">Acil Servis</div>', '<div class="sec-tag mg" style="justify-content:center;">Keşif Randevusu</div>'),
                       ('<span class="amg">7/24</span> Her Zaman Yanınızdayız', '<span class="amg">Ücretsiz</span> Keşif İçin Arayın'),
                       ("Acil servis için arayın, teklif için WhatsApp'a yazın.", "Keşif randevusu için arayın; oda ölçülerini ve fotoğrafını WhatsApp'tan gönderin."),
                       ('7/24 <span style="color:var(--tx3);font-size:.75rem;">(mesai saatimiz yok)</span>', 'Size uygun gün ve saatte <span style="color:var(--tx3);font-size:.75rem;">(randevuyla)</span>'),
                       ('<body data-gt-wa=', '<body data-gt-etiket="Ücretsiz Keşif" data-gt-wa=')):
            assert a_ in h_, a_
            h_ = h_.replace(a_, b_)
    BRANS_URET.append((yol, h_))
    URETILEN.append((yol, en, "0.9"))


# ── Kapatılan sayfalar: yönlendirme (reklam tıkları boşa gitmesin) ─────────
YONLENDIR = """<!DOCTYPE html>
<html lang="tr"><head><meta charset="UTF-8"/>
<title>Taşındı — %(ad)s</title>
<meta name="robots" content="noindex, follow"/>
<link rel="canonical" href="%(site)s%(hedef)s"/>
<meta http-equiv="refresh" content="0; url=%(hedef)s"/>
<script>location.replace(%(hedef_js)s+location.search+location.hash);</script>
</head><body><p>Bu sayfa taşındı: <a href="%(hedef)s">%(site)s%(hedef)s</a></p></body></html>
"""
for eski, hedef in D.KAPANAN.items():
    yaz(eski, YONLENDIR % dict(ad=e(F["ad"]), site=SITE, hedef=hedef, hedef_js=json.dumps(hedef)))


# ── KVKK, gizlilik, 404 ───────────────────────────────────────────────────
def metin_sayfa(yol, title, desc, baslik, icerik, noindex=False):
    govde = '<section class="section" style="max-width:860px;margin:0 auto;"><h1 class="sec-h2" style="margin-bottom:1.2rem;">%s</h1><div class="gt-metin">%s</div></section>' % (e(baslik), icerik)
    yaz(yol, sayfa(yol, title, desc, govde, None, uyari=None, noindex=noindex))


ILET = '<a href="tel:%s">%s</a> · <a href="mailto:%s">%s</a>' % (F["tel"], F["tel_gorunen"], F["eposta"], F["eposta"])
metin_sayfa("kvkk.html", "KVKK Aydınlatma Metni — %s" % F["ad"], "Gün Teknik kişisel verilerin korunması aydınlatma metni.", "KVKK Aydınlatma Metni", """
<p>Bu metin, 6698 sayılı Kişisel Verilerin Korunması Kanunu'nun 10. maddesi uyarınca sizi bilgilendirmek için hazırlanmıştır.</p>
<h2>Veri sorumlusu</h2><p>%(sorumlu)s (%(ad)s) · %(ilet)s</p>
<h2>Hangi verileri işliyoruz?</h2>
<ul><li><b>Teklif formu:</b> adınız, telefon numaranız, seçtiğiniz hizmet ve bölge, yazdığınız açıklama ve formu gönderdiğiniz sayfa.</li>
<li><b>Telefon ve WhatsApp:</b> bizimle paylaştığınız ad, numara, adres, fotoğraf ve mesajlar.</li>
<li><b>Site kullanımı:</b> çerezler aracılığıyla toplanan anonimleştirilmiş ziyaret ve reklam ölçüm verileri.</li></ul>
<h2>Neden işliyoruz?</h2>
<p>Talebinize dönüş yapmak, keşif ve fiyat teklifi vermek, hizmeti sunmak, işçilik garantisi kapsamındaki başvuruları takip etmek ve reklamlarımızın işe yarayıp yaramadığını ölçmek için.</p>
<h2>Hukuki sebep</h2>
<p>Sözleşmenin kurulması ve ifası, meşru menfaatimiz ve ölçüm çerezleri bakımından sizin tercihiniz (KVKK m. 5).</p>
<h2>Kimlerle paylaşıyoruz?</h2>
<p>Verilerinizi satmıyor ve pazarlama amacıyla üçüncü kişilere vermiyoruz. Teklif talepleri, yalnızca ekibimizin erişebildiği iş takip sistemimizde saklanır; bu sistemin altyapı hizmeti (Supabase) ve ölçüm araçları (Google Analytics, Google Ads) yurt dışında sunucu kullanabilir. Form gönderdiğinizde, izin vermişseniz telefon numaranız reklam dönüşümünün doğru eşleşmesi için şifrelenmiş (özetlenmiş) olarak Google'a iletilir.</p>
<h2>Ne kadar saklıyoruz?</h2>
<p>İşe dönüşmeyen talepler en geç bir yıl içinde silinir. Yapılan işlere ait kayıtlar yasal saklama süreleri boyunca tutulur.</p>
<h2>Haklarınız</h2>
<p>KVKK'nın 11. maddesi uyarınca verilerinizin işlenip işlenmediğini öğrenme, düzeltilmesini ya da silinmesini isteme ve işlemeye itiraz etme hakkına sahipsiniz. Başvurularınızı yukarıdaki telefon ya da e-posta üzerinden iletebilirsiniz; en geç 30 gün içinde yanıtlarız.</p>
<p style="color:#64748B;font-size:.8rem;">Son güncelleme: %(bugun)s</p>""" % dict(sorumlu=e(F["sorumlu"]), ad=e(F["ad"]), ilet=ILET, bugun=BUGUN))

metin_sayfa("gizlilik.html", "Gizlilik ve Çerezler — %s" % F["ad"], "Gün Teknik gizlilik politikası ve çerez bilgilendirmesi.", "Gizlilik ve Çerezler", """
<p>%(ad)s olarak sitemizi ziyaret ettiğinizde ve bizimle iletişime geçtiğinizde paylaştığınız bilgileri yalnızca size hizmet vermek için kullanırız. Ayrıntılar için <a href="/kvkk.html">KVKK Aydınlatma Metni</a>'ne bakabilirsiniz.</p>
<h2>Kullandığımız çerezler</h2>
<ul><li><b>Google Analytics:</b> hangi sayfaların ziyaret edildiğini anonim olarak ölçer.</li>
<li><b>Google Ads:</b> reklamdan gelen ziyaretçinin bizi arayıp aramadığını ya da form gönderip göndermediğini ölçer.</li>
<li><b>Tercih kaydı:</b> çerez tercihinizi tarayıcınızda saklar.</li></ul>
<p>Sitemizde reklam gösterilmez; veriler üçüncü kişilere satılmaz.</p>
<h2>Tercihinizi değiştirme</h2>
<p>Ölçüm çerezlerini istemiyorsanız aşağıdaki düğmeyle reddedebilirsiniz. Tercihiniz bu tarayıcıda saklanır.</p>
<p><button type="button" class="gt-yorum-btn" style="margin:0;" onclick="try{localStorage.setItem('gt_cerez','no')}catch(e){};if(window.gtag)gtag('consent','update',{ad_storage:'denied',analytics_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});this.textContent='Ölçüm çerezleri reddedildi';">Ölçüm çerezlerini reddet</button>
<button type="button" class="gt-yorum-btn" style="margin:0 0 0 8px;" onclick="try{localStorage.setItem('gt_cerez','ok')}catch(e){};if(window.gtag)gtag('consent','update',{ad_storage:'granted',analytics_storage:'granted',ad_user_data:'granted',ad_personalization:'granted'});this.textContent='Ölçüm çerezlerine izin verildi';">İzin ver</button></p>
<h2>İletişim</h2><p>%(sorumlu)s (%(ad)s) · %(ilet)s</p>
<p style="color:#64748B;font-size:.8rem;">Son güncelleme: %(bugun)s</p>""" % dict(sorumlu=e(F["sorumlu"]), ad=e(F["ad"]), ilet=ILET, bugun=BUGUN))

metin_sayfa("404.html", "Sayfa Bulunamadı — %s" % F["ad"], "Aradığınız sayfa bulunamadı.", "Sayfa bulunamadı", """
<p>Aradığınız sayfa taşınmış ya da kaldırılmış olabilir. Aşağıdaki sayfalardan devam edebilir ya da bizi doğrudan arayabilirsiniz.</p>
<div class="gt-chips" style="margin:1.2rem 0;"><a href="/">Ana Sayfa</a>%s</div>
%s""" % (brans_linkleri(), cta("Merhaba, bilgi almak istiyorum.")), noindex=True)

import fiyat_hesap as FH  # noqa: E402
_fh_link = '<a href="/landing/laminat-parke.html">Laminat Parke</a>' + "".join(
    '<a href="/landing/%s">%s Laminat Parke</a>' % (D.DOSYA["parke"] % bk, e(D.BOLGE[bk]["ad"])) for bk in BV.BOLGE_SIRA)
_fh_yol = D.PARKE_FIYAT_URL.lstrip("/")
_fh = sayfa(_fh_yol, "Laminat Parke Fiyat Hesapla — %s" % F["ad"],
            "Laminat parke montajı, söküm, süpürgelik, şilte ve ek işler için size özel net fiyatı hesaplayın, teklifinizi WhatsApp'tan gönderin.",
            FH.govde(F["wa"], IKON_WA, _fh_link, F["tel"], F["tel_kisa"], IKON_TEL, LOGO, D.OLCUM["sb"], D.OLCUM["sb_key"]), None, en=PK_EN_YOL(_fh_yol), wa_metin=wa_metin("parke"), uyari=None, noindex=True, bar=False)
_fh = _fh.replace(SITE + "/og-image.jpg", SITE + "/assets/parke/parke-og.jpg").replace("<body data-gt-wa=", '<body data-gt-etiket="Ücretsiz Keşif" data-gt-wa=', 1)
_fh = brans_tema(_fh, "parke", bant=False)
yaz(_fh_yol, _fh)
en_uret(_fh_yol, _fh)

# ── Şablondan üretilen sayfalar: ana sayfa, villa, teklif onayı ───────────
def doldur(s):
    degis = {
        "{{AD}}": e(F["ad"]), "{{TEL}}": F["tel"], "{{TEL_GORUNEN}}": F["tel_gorunen"], "{{WA}}": F["wa"],
        "{{EPOSTA}}": F["eposta"], "{{SITE_CSS}}": SITE_CSS, "{{YIL}}": str(YIL), "{{V}}": V, "{{YORUM_LINK}}": F["yorum_link"],
        "{{BOLGE_KISA}}": e(F["bolge_kisa"]), "{{BOLGE_METIN}}": e(F["bolge_metin"]),
        "{{UYARI_GENEL}}": D.UYARI["genel"],
        "{{ANA_SSS}}": sss_html(D.ANA_SSS),
        "{{ANA_FIYAT}}": fiyat_html(["bakim", "montaj", "gaz", "kesif"]),
        "{{ANA_MARKA}}": "".join("<span>%s</span>" % e(m) for m in D.MARKALAR) + "<span>ve diğer tüm markalar</span>",
        "{{ANA_LD}}": ld([isletme_schema(["Electrician", "HVACBusiness"]), sss_schema(D.ANA_SSS),
                          {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": F["ad"], "inLanguage": "tr"}]),
        "{{ALT_BAGLANTI}}": '<div class="gt-ft-links" role="navigation" aria-label="Alt bağlantılar"><a href="/landing/klima-bakim-temizlik.html">Klima Bakım</a><a href="/landing/klima-ariza-gaz-dolumu.html">Klima Arıza</a><a href="/landing/klima-montaj.html">Klima Montaj</a><a href="/landing/ortaca-elektrikci.html">Elektrikçi</a><a href="/landing/hidrofor-pompa.html">Hidrofor</a><a href="/landing/uydu-canak-anten.html">Uydu</a><a href="/landing/villa-bakim-paketi.html">Villa Bakım</a><a href="/kvkk.html">KVKK</a><a href="/gizlilik.html">Gizlilik ve Çerezler</a></div>',
    }
    for k, v in degis.items():
        s = s.replace(k, v)
    kalan = re.findall(r"\{\{[A-Z_]+\}\}", s)
    if kalan:
        raise SystemExit("Doldurulmamış alan: %s" % set(kalan))
    return s


# Ana sayfa (index.html) artık _build/ana/yap.py --yayin ile üretilir; eski şablon yalnızca branş sitelerinin kaynağıdır.
for sablon, hedef in (("villa-bakim-paketi.html", "landing/villa-bakim-paketi.html"), ("onay.html", "onay.html")):
    _h = doldur(oku("_build/templates/" + sablon))
    yaz(hedef, olc_ekle(_h) if "villa" in hedef else _h)
# Villa İngilizcesi elle yazılmış sabit dosya: yalnızca ölçüm kodu eklenir/yenilenir
yaz("landing/villa-maintenance-package-en.html", olc_ekle(oku("landing/villa-maintenance-package-en.html")))

GENEL_TERS = {"landing/" + v: k for k, v in GENEL.items()}
for yol, h in BRANS_URET:
    h = brans_tema(doldur(h), GENEL_TERS[yol])
    yaz(yol, h)
    en_uret(yol, h)

# ── Ortak dosyalar, site haritası, robots ─────────────────────────────────
yaz("assets/site.css", SITE_CSS)
yaz("assets/landing.css", LANDING_CSS)
yaz("assets/site.js", SITE_JS)

satirlar = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']


def url_ekle(yol, en, oncelik, sik="monthly"):
    tr_u = SITE + "/" + ("" if yol == "index.html" else yol)
    alt = ""
    if en:
        en_u = SITE + "/" + en
        alt = ('<xhtml:link rel="alternate" hreflang="tr" href="%s"/><xhtml:link rel="alternate" hreflang="en" href="%s"/>'
               '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>') % (tr_u, en_u, tr_u)
    satirlar.append("<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority>%s</url>" % (tr_u, BUGUN, sik, oncelik, alt))
    if en:
        en_tarih = "2026-11-12"  # İngilizce sayfalar bu tarihten beri değişmedi; güncellenince burası da güncellenir
        if "laminat-parke" in en:
            en_tarih = BUGUN  # parke İngilizceleri Türkçeden her derlemede üretilir
        satirlar.append("<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority>%s</url>" % (en_u, en_tarih, sik, oncelik, alt))


url_ekle("index.html", "index-en.html", "1.0", "weekly")
url_ekle("landing/villa-bakim-paketi.html", "landing/villa-maintenance-package-en.html", "0.9")
for yol, en, onc in sorted(URETILEN, key=lambda x: (-float(x[2]), x[0])):
    url_ekle(yol, en, onc)
url_ekle("kvkk.html", None, "0.2", "yearly")
url_ekle("gizlilik.html", None, "0.2", "yearly")
satirlar.append("</urlset>")
yaz("sitemap.xml", "\n".join(satirlar) + "\n")

yaz("robots.txt", """User-agent: *
Allow: /
Disallow: /onay.html

Sitemap: %s/sitemap.xml

User-agent: MJ12bot
Disallow: /
""" % SITE)
if PK_KAYIT:
    json.dump(PK_KAYIT, open("/tmp/pk_kayit.json", "w"), ensure_ascii=False, indent=0)
    print("EN metinleri çıkarıldı:", sum(len(v) for v in PK_KAYIT.values()))
if PK_EKSIK:
    with open("/tmp/pk_eksik.txt", "w") as f_:
        f_.write("\n".join("%s\t%s\t%s" % x for x in PK_EKSIK))
    print("UYARI: EN sözlüğünde eksik metin:", len(PK_EKSIK), "(/tmp/pk_eksik.txt)")
print("Bitti. Sürüm:", V)
