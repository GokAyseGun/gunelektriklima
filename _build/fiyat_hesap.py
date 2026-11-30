# -*- coding: utf-8 -*-
"""Laminat parke Fiyat Hesapla sayfası (yalnızca parke sitelerindeki düğmeyle ulaşılır, Google'a kapalı).

FİYATLAR BURADA: birim fiyatlar ve çarpanlar yalnızca FIYAT sözlüğünden okunur.
"""
import json
import cizim as CZ

FIYAT = {
    "minimum": 2500,   # toplam bunun altında kalırsa minimum iş bedeli uygulanır
    "alan_min": 20,    # bunun altı: "Minimum ... m² girmelisiniz"
    "alan_max": 200,   # bunun üstü: özel teklif mesajı, form kilitlenir
    "hizmet": {
        "montaj":     {"ad": "Parke Montaj",              "birim": "m²",   "fiyat": 150},
        "supurgelik": {"ad": "Süpürgelik Montaj",         "birim": "m",    "fiyat": 100},
        "kombi":      {"ad": "Parke + Süpürgelik Montaj", "birim": "m²",   "fiyat": 200},  # montaj ve süpürgelik birlikte seçilince
        "silte":      {"ad": "Şilte Serimi",              "birim": "m²",   "fiyat": 20},   # parke montajının alt seçeneği
        "sokme":      {"ad": "Parke Sökme",               "birim": "m²",   "fiyat": 50},
        "atik":       {"ad": "Atık Götürme",              "birim": "m²",   "fiyat": 50},   # parke sökmenin alt seçeneği
        "kapi":       {"ad": "Kapı Altı Kesme",           "birim": "adet", "fiyat": 300},
    },
    # döşeme şekli çarpanı: yalnızca parke işçiliğine uygulanır (Parke + Süpürgelik'te süpürgelik payı çarpılmaz)
    "sekil": {"duz": {"ad": "Düz", "carpan": 1}, "balik": {"ad": "Balıksırtı", "carpan": 1.5}, "macar": {"ad": "Macar", "carpan": 1.7}},
    # sökmede mevcut zemin çarpanı
    "mevcut": {"Laminat": 1, "PVC / vinil": 1.5, "Halı": 1, "Masif ahşap": 1.7, "Diğer": 1},
    # "Eşyalı, siz taşıyın" seçilince metrekare başına ek ücret
    "esya_m2": 20,
    # "Hayır, keşif sonrası sizin getirmenizi istiyorum" seçilince sabit ek ücret
    "urun_getir": 1000,
}

IKON = {
    "montaj": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9.3h18M3 14.6h18M10 4v5.3M16 9.3v5.3M8 14.6V20"/>',
    "supurgelik": '<path d="M5 3v18h15"/><path d="M5 15.5h15v5.5"/><path d="M9 18.2h7"/>',
    "sokme": '<rect x="3" y="15" width="18" height="5" rx="1"/><path d="M12 12V3M8.5 6.5L12 3l3.5 3.5"/>',
    "kapi": '<path d="M6 21V4a1 1 0 011-1h10a1 1 0 011 1v17"/><path d="M3 21h18"/><circle cx="14.5" cy="12" r=".9"/>',
}

HIZMET_SIRA = [
    ("montaj", "Laminat parkenin döşenmesi"),
    ("supurgelik", "Tüm süpürgelik çeşitleri, tek başına da"),
    ("sokme", "Zemin kırmadan eski kaplamanın sökümü"),
    ("kapi", "Kapıların yeni zemine göre kesilmesi"),
]

TIK = '<svg viewBox="0 0 24 24" fill="none" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7"/></svg>'


def _desen(tur):
    """Döşeme şekli için küçük desen şeması (72×44)."""
    W, H, L = 72, 44, []
    if tur == "duz":
        ofs = [22, 10, 30, 16, 4]
        for i in range(5):
            y = i * 8.8
            if i:
                L.append("M0 %.1fH%d" % (y, W))
            x = ofs[i]
            while x < W:
                L.append("M%d %.1fv8.8" % (x, y)); x += 30
    elif tur == "macar":
        for x in range(12, W, 12):
            L.append("M%d 0V%d" % (x, H))
        for y in range(-14, H + 7, 7):
            L.append("M" + " L".join("%d %d" % (x, y + (7 if (x // 12) % 2 else 0)) for x in range(0, W + 1, 12)))
    else:  # balıksırtı: 2:1 tahtalar, merdiven dizilim, 45° döndürülmüş
        u, cx, cy, R = 5.5, W / 2, H / 2, 50
        for i in range(-14, 15):
            for j in range(-9, 10):
                ox, oy = cx + (i + 2 * j) * u, cy + (i - 2 * j) * u
                for (x, y, w, h) in ((ox, oy, 2 * u, u), (ox, oy + u, u, 2 * u)):
                    if (x + w / 2 - cx) ** 2 + (y + h / 2 - cy) ** 2 < R * R:
                        L.append("M%.1f %.1fh%.1fv%.1fh-%.1fz" % (x, y, w, h, w))
        return ('<svg viewBox="0 0 %d %d" aria-hidden="true"><defs><clipPath id="fhd-%s"><rect width="%d" height="%d" rx="6"/></clipPath></defs>'
                '<g clip-path="url(#fhd-%s)"><rect width="%d" height="%d" fill="#EBCB9E"/><path transform="rotate(45 %d %d)" d="%s" fill="none" stroke="#A8723F" stroke-width="1.1"/></g></svg>') % (
            W, H, tur, W, H, tur, W, H, cx, cy, " ".join(L))
    return ('<svg viewBox="0 0 %d %d" aria-hidden="true"><defs><clipPath id="fhd-%s"><rect width="%d" height="%d" rx="6"/></clipPath></defs>'
            '<g clip-path="url(#fhd-%s)"><rect width="%d" height="%d" fill="#EBCB9E"/><path d="%s" fill="none" stroke="#A8723F" stroke-width="1.2"/></g></svg>') % (
        W, H, tur, W, H, tur, W, H, " ".join(L))


def _secim(ad, secenekler, sinif="", bas=None):
    """Tek seçimlik hap düğmeler. secenekler: [(deger, etiket)]"""
    return '<div class="fh-sec%s" role="radiogroup">%s</div>' % (
        (" " + sinif) if sinif else "",
        "".join('<label><input type="radio" name="%s" value="%s"%s><span>%s</span></label>' % (
            ad, d, ' checked' if d == bas else "", t) for d, t in secenekler))


def _grup(etiket, ic, ad=""):
    return '<div class="fh-k"%s><span class="fh-l">%s</span>%s</div>' % (' data-alan="%s"' % ad if ad else "", etiket, ic)


def _adet(id_, etiket, ph="0"):
    return ('<div class="fh-k" data-alan="%s"><label class="fh-l" for="%s">%s</label><div class="fh-giris fh-step">'
            '<button type="button" data-adim="-1" aria-label="Azalt">−</button><input id="%s" type="number" inputmode="numeric" min="0" max="99" step="1" placeholder="%s">'
            '<button type="button" data-adim="1" aria-label="Artır">+</button></div></div>') % (id_, id_, etiket, id_, ph)


def _alt_sec(id_, baslik, alt):
    return ('<label class="fh-alt-sec"><input type="checkbox" id="%s"><span class="fh-kutu">%s</span><span><b>%s</b><small>%s</small></span></label>') % (id_, TIK, baslik, alt)


def govde(wa_no, ikon_wa, parke_linkleri, tel, tel_gorunen, ikon_tel, logo, sb="", sb_key=""):
    from urllib.parse import quote
    H = FIYAT["hizmet"]
    sekil = '<div class="fh-desen" role="radiogroup">%s</div>' % "".join(
        '<label><input type="radio" name="sekil" value="%s"%s><span>%s<b>%s</b>%s</span></label>' % (k, " checked" if k == "duz" else "", _desen(k), v["ad"], '' if k == 'duz' else '<small>(+ücret)</small>')
        for k, v in FIYAT["sekil"].items())
    detay = {
        "montaj": _alt_sec("fh-silte", "Şilte serimi de yapılsın", "Parke altına ses ve nem yalıtımı")
                  + _grup("Döşeme şekli <span class=\"fh-ops\">(Döşeme şekli parkenize bağlıdır. Lütfen ürün bilginizi kontrol edin.)</span>", sekil)
                  + _grup("Parkenin altındaki zemin", _secim("zemin", [("Şap / beton", "Şap / beton"), ("Seramik", "Seramik"), ("Eski parke", "Eski parke"), ("Bilmiyorum", "Bilmiyorum")])),
        "supurgelik": '<div class="fh-k" data-alan="supm"><label class="fh-l" for="fh-supm">Süpürgelik uzunluğu</label><div class="fh-giris"><input id="fh-supm" type="number" inputmode="decimal" min="0" step="any" placeholder="Metre" autocomplete="off"><span class="fh-bir">m</span></div><p class="fh-ipucu-k" id="fh-sup-not"></p></div>'
                      + _grup("Süpürgelik türü", _secim("suptur", [("MDF", "MDF"), ("PVC", "PVC"), ("Ahşap", "Ahşap"), ("Karar vermedim", "Karar vermedim")])),
        "sokme": _grup("Şu an zeminde ne var?", _secim("mevcut", [(k, k) for k in FIYAT["mevcut"]]), ad="mevcut")
                 + _alt_sec("fh-atik", "Sökülen ürünü de götürelim", "Zeminden sökülen eski ürününüzün götürülmesi"),
        "kapi": _adet("fh-kapi", "Kaç kapı?") + '<p class="fh-ipucu-k" id="fh-kapi-not"></p>',
    }
    kartlar = "".join(
        '<div class="fh-hz-k"><label><input type="checkbox" name="hz" value="%s"><span class="fh-kutu">%s</span><span class="fh-hz-ik"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg></span><span><b>%s</b><small>%s</small></span></label><div class="fh-detay" data-detay="%s" hidden>%s</div></div>' % (
            k, TIK, IKON[k], H[k]["ad"], alt, k, detay[k])
        for k, alt in HIZMET_SIRA)

    urun = [("Evet, ürün adreste", "Evet, ürün adreste"), ("Evet, ürün gelecek", "Evet, ürün gelecek"), ("Hayır, ama ben alacağım", "Hayır, ama ben alacağım"),
            ("Hayır, keşif sonrası alacağım", "Hayır, keşif sonrası alacağım"), ("getir", "Hayır, keşif sonrası sizin getirmenizi istiyorum")]
    logo2 = logo.replace('id="lg1"', 'id="fl1"').replace('id="lg2"', 'id="fl2"').replace("url(#lg1)", "url(#fl1)").replace("url(#lg2)", "url(#fl2)")

    html = """<section class="fh-hero"><div class="fh-hero-ic">
  <div class="hero-badge">Laminat Parke</div>
  <h1>Fiyat <em>Hesapla</em></h1>
  <p>Ölçünüzü ve istediğiniz hizmetleri girin, size özel fırsat fiyatını hemen görün. Teklifinizi tek dokunuşla WhatsApp'tan bize gönderin.</p>
  <div class="fh-hero-btn"><button type="button" class="fh-ara-btn" id="fh-ara-ac">%(ikon_tel)s Sizi Arayalım</button><a href="tel:%(tel)s" class="fh-ara-btn fh-bizi">%(ikon_tel)s Bizi Arayın</a></div>
</div></section>
<div class="fh-wrap">
<p class="fh-lead">Detaylı fiyat bilgisi için hizmet ve ürün seçiniz</p>
<form class="fh-form" id="fh" novalidate onsubmit="return false">

  <div class="fh-adim">
    <div class="fh-adim-b"><span class="fh-no">1</span><h2>Ölçüler</h2></div>
    <div class="fh-iki">
      <div class="fh-k" data-alan="alan"><label class="fh-l" for="fh-alan">Toplam alan</label><div class="fh-giris"><input id="fh-alan" type="number" inputmode="decimal" min="%(amin)s" step="any" placeholder="Örn. 45" autocomplete="off"><span class="fh-bir">m²</span></div></div>
      %(oda)s
    </div>
    %(ya_ac)s
    <div class="fh-ozel" id="fh-ozel" role="alert" hidden><b>%(ust)s m² ve üzeri size özel tekliflerimiz için lütfen bizimle iletişime geçin.</b>
      <div class="fh-ozel-b"><a href="tel:%(tel)s" class="fh-ozel-tel">%(ikon_tel)s %(telg)s</a><a href="https://wa.me/%(wa)s?text=%(ozel_wa)s" class="fh-ozel-wa" target="_blank" rel="noopener">%(ikon_wa)s WhatsApp</a></div></div>
  </div>

  <div class="fh-adim" data-alan="hz">
    <div class="fh-adim-b"><span class="fh-no">2</span><h2>Hizmetler</h2><span class="fh-ipucu">Birden fazla seçebilirsiniz</span></div>
    <div class="fh-hz">%(kartlar)s</div>
  </div>

  <div class="fh-adim" id="fh-urun-adim" hidden>
    <div class="fh-adim-b"><span class="fh-no">3</span><h2>Ürün satın aldınız mı?</h2></div>
    <div class="fh-k" data-alan="urun">%(urun)s</div>
  </div>

  <div class="fh-adim">
    <div class="fh-adim-b"><span class="fh-no" data-no>3</span><h2>Mekân</h2></div>
    %(mekan)s
    %(esya)s
  </div>

  <div class="fh-adim">
    <div class="fh-adim-b"><span class="fh-no" data-no>4</span><h2>Zaman</h2></div>
    <div class="fh-k">%(zaman)s<div class="fh-giris fh-tarih" id="fh-tarih-k" hidden><input id="fh-tarih" type="date" aria-label="Tarih"></div></div>
  </div>

  <div class="fh-adim">
    <div class="fh-adim-b"><span class="fh-no" data-no>5</span><h2>Aklınızdaki Bir Bütçe Var mı?</h2></div>
    <div class="fh-k"><label class="fh-l" for="fh-butce">Bütçeniz <span class="fh-ops">(isteğe bağlı)</span></label><div class="fh-giris"><input id="fh-butce" type="number" inputmode="numeric" min="0" step="1" placeholder="Örn. 15000" autocomplete="off"><span class="fh-bir">₺</span></div></div>
  </div>

  <div class="fh-adim">
    <div class="fh-adim-b"><span class="fh-no" data-no>6</span><h2>Size Nasıl Hitap Edelim?</h2></div>
    <div class="fh-k" data-alan="ad"><label class="fh-l" for="fh-ad">Ad soyad</label><div class="fh-giris"><input id="fh-ad" type="text" autocomplete="name" placeholder="Adınız ve soyadınız"></div></div>
    <div class="fh-k" data-alan="tel"><label class="fh-l" for="fh-tel">Telefon <span class="fh-ops">(isteğe bağlı)</span></label><div class="fh-giris"><input id="fh-tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="05xx xxx xx xx"></div></div>
    <div class="fh-k"><label class="fh-l" for="fh-not">Not <span class="fh-ops">(isteğe bağlı)</span></label><textarea id="fh-not" rows="3" placeholder="Eklemek istediğiniz bir şey varsa yazın"></textarea></div>
    <label class="fh-renk"><input type="checkbox" id="fh-renk"><span class="fh-kutu">%(tik)s</span><span><b>Ücretsiz renk denemesi istiyorum</b><small>Odanızın fotoğrafını gönderin, farklı parke renklerinin odanızda nasıl duracağını sizin için ücretsiz hazırlayalım.</small></span></label>
  </div>
</form>

<aside class="fh-ozet" id="fh-ozet" aria-live="polite">
  <div class="fh-fis-b">
    <div class="fh-fis-marka">%(logo)s<div><b>Gün Teknik</b><span>Laminat Parke Teklifi</span></div></div>
    <div class="fh-fis-no"><span>Teklif No</span><b id="fh-no">—</b><span id="fh-tarih-fis"></span></div>
  </div>
  <div id="fh-satirlar"><p class="fh-bos">Fiyatı görmek için toplam alanı girip hizmet seçin.</p></div>
  <div class="fh-cizimler" id="fh-cizimler" hidden></div>
  <div class="fh-ara" id="fh-ara" hidden><span>Ara toplam</span><span id="fh-ara-t"></span></div>
  <p class="fh-min" id="fh-min" hidden>Minimum iş bedeli uygulandı.</p>
  <div class="fh-toplam">
    <div class="fh-liste" id="fh-liste" hidden><span>Liste fiyatı</span><s id="fh-liste-t"></s></div>
    <div class="fh-firsat"><span id="fh-firsat-l">Toplam</span><b id="fh-toplam">0 ₺</b></div>
    <p class="fh-kazanc" id="fh-kazanc" hidden></p>
  </div>
  <div class="fh-ara" id="fh-butce-s" hidden><span>Bütçeniz</span><span id="fh-butce-t"></span></div>
  <ul class="fh-notlar" id="fh-notlar"></ul>
  <a href="https://wa.me/%(wa)s" class="fh-gonder" id="fh-gonder" target="_blank" rel="noopener">%(ikon_wa)s Teklifi WhatsApp'tan Gönder</a>
  <p class="fh-hata-ozet" id="fh-hata-ozet" hidden>Lütfen işaretli alanları doldurun.</p>
  <div class="fh-tamam" id="fh-tamam" hidden role="status"></div>
  <p class="fh-kvkk">Gönderdiğiniz bilgiler teklifinizi hazırlamak için <a href="/kvkk.html" target="_blank" rel="noopener">KVKK Aydınlatma Metni</a> kapsamında işlenir.</p>
  <p class="fh-alt">Keşif ve teklif ücretsizdir. Zemin düzeltme (şap, tesviye) hizmetimiz yoktur; zeminin parkeye uygunluğunu keşif sonunda size bildiriyoruz.</p>
  <button type="button" class="fh-sifirla" id="fh-sifirla">Formu temizle</button>
</aside>

<div class="fh-bar" id="fh-bar"><div class="fh-bar-t"><span id="fh-bar-l">Toplam</span><span class="fh-bar-f"><s id="fh-bar-liste" hidden></s><b id="fh-bar-t">0 ₺</b></span></div><a href="#fh-ozet" class="fh-bar-git">Özet ve Gönder<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M12 5v14M5 12l7 7 7-7"/></svg></a></div>
<div class="fh-m" id="fh-ara-m" hidden role="dialog" aria-modal="true" aria-labelledby="fh-ara-bas"><div class="fh-m-kutu">
  <div class="fh-m-ust"><h2 id="fh-ara-bas">Sizi Arayalım</h2><button type="button" class="fh-m-kapat" data-m-kapat aria-label="Kapat">✕</button></div>
  <div id="fh-ara-form"><p class="fh-m-alt">Adınızı ve numaranızı bırakın, en kısa sürede sizi arayalım.</p>
   <div class="fh-k"><label class="fh-l" for="fh-ara-ad">Ad soyad</label><div class="fh-giris"><input id="fh-ara-ad" type="text" autocomplete="name" placeholder="Adınız ve soyadınız"></div></div>
   <div class="fh-k"><label class="fh-l" for="fh-ara-tel">Telefon</label><div class="fh-giris"><input id="fh-ara-tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="05xx xxx xx xx"></div></div>
   <p class="fh-hata" id="fh-ara-hata" hidden></p>
   <button type="button" class="fh-m-gonder" id="fh-ara-gonder">Beni Arayın</button>
   <p class="fh-kvkk">Bilgileriniz yalnızca sizi aramak için <a href="/kvkk.html" target="_blank" rel="noopener">KVKK Aydınlatma Metni</a> kapsamında işlenir.</p></div>
  <div id="fh-ara-ok" class="fh-m-ok" hidden><b>Talebiniz bize ulaştı.</b><p>En kısa sürede sizi arayacağız. Bu arada fiyatınızı hesaplamaya devam edebilirsiniz.</p><button type="button" class="fh-m-gonder" data-m-kapat>Tamam</button></div>
 </div></div>
%(ya_modal)s
<div class="fh-linkler" role="navigation" aria-label="Laminat parke sayfaları">%(linkler)s</div>
</div>""" % dict(
        oda=_adet("fh-oda", "Oda / bölüm sayısı").replace("</div></div>", "</div><p class=\"fh-ipucu-k fh-oda-not\">Örnek: 3+1 ev = 4 bölüm</p></div>", 1),
        kartlar=kartlar,
        urun=_secim("urun", urun, sinif="dikey"),
        mekan=_grup("Mekân türü", _secim("mekan", [("Ev / daire", "Ev / daire"), ("Villa", "Villa"), ("İşyeri / ofis", "İşyeri / ofis"), ("Otel / pansiyon", "Otel / pansiyon")])),
        esya=_grup("Eşya durumu", _secim("esya", [("bos", "Odalar boş"), ("bosaltirim", "Eşyalı, ben boşaltırım"), ("tasima", "Eşyalı, siz taşıyın")]), ad="esya"),
        zaman=_secim("zaman", [("Esnek", "Esnek"), ("Bu hafta", "Bu hafta"), ("Bu ay", "Bu ay"), ("tarih", "Belirli bir tarih")]),
        tik=TIK, wa=wa_no, ikon_wa=ikon_wa, ya_ac=CZ.LAUNCHER, ya_modal=CZ.MODAL, linkler=parke_linkleri, tel=tel, telg=tel_gorunen, ikon_tel=ikon_tel, logo=logo2,
        ust=FIYAT['alan_max'] + 1, amin=FIYAT['alan_min'],
        ozel_wa=quote("Merhaba, %d m²'nin üzerinde bir alan için laminat parke teklifi almak istiyorum." % FIYAT['alan_max']))
    C = dict(FIYAT, sb=sb, sbKey=sb_key, tel=tel, telG=tel_gorunen)
    return html + "<style>%s%s</style>" % (CSS, CZ.CSS) + JS.replace("__C__", json.dumps(C, ensure_ascii=False)).replace("__WA__", wa_no) + CZ.JS


CSS = """
[hidden]{display:none !important}
.fh-hero{position:relative;isolation:isolate;padding:26px 4% 30px;text-align:center}
.fh-wrap{position:relative;z-index:1}
.fh-hero-ic{max-width:600px;margin:0 auto;padding:20px 18px 18px;border-radius:20px;background:rgba(255,255,255,.42);-webkit-backdrop-filter:blur(7px) saturate(1.2);backdrop-filter:blur(7px) saturate(1.2);border:1px solid rgba(255,255,255,.6);box-shadow:0 18px 40px rgba(60,40,20,.16)}
@media(min-width:768px){.fh-hero{padding:48px 4% 54px}.fh-hero::before{background-image:url(/assets/parke/salon-1440.webp)!important}}
.fh-hero::before,.fh-hero::after{content:'';position:absolute;left:0;right:0;top:0;height:calc(100% + 300px);pointer-events:none;-webkit-mask-image:linear-gradient(180deg,#000 0%,#000 52%,rgba(0,0,0,.82) 62%,rgba(0,0,0,.55) 72%,rgba(0,0,0,.3) 81%,rgba(0,0,0,.12) 89%,rgba(0,0,0,.03) 95%,transparent 100%);mask-image:linear-gradient(180deg,#000 0%,#000 52%,rgba(0,0,0,.82) 62%,rgba(0,0,0,.55) 72%,rgba(0,0,0,.3) 81%,rgba(0,0,0,.12) 89%,rgba(0,0,0,.03) 95%,transparent 100%)}
.fh-hero::before{z-index:-2;background:url(/assets/parke/salon-960.webp) center 58%/cover}
.fh-hero::after{z-index:-1;background:linear-gradient(180deg,rgba(255,246,232,.08) 0%,rgba(248,250,252,.18) 60%,rgba(248,250,252,.45) 100%)}
.fh-hz-k>label,.fh-renk,.fh-alt-sec{position:relative;display:flex;gap:12px;align-items:flex-start;padding:14px;cursor:pointer;-webkit-tap-highlight-color:transparent}
.fh-hz-k>label input,.fh-renk input,.fh-alt-sec input{position:absolute;opacity:0;width:1px;height:1px;pointer-events:none}
.fh-hz-k>label b,.fh-renk b,.fh-alt-sec b{display:block;font:800 1.08rem/1.15 var(--fd);color:#0F1E3C;letter-spacing:.01em}
.fh-hz-k>label small,.fh-renk small,.fh-alt-sec small{display:block;margin-top:3px;font-size:.78rem;line-height:1.4;color:#64748B}
.fh-hz-ik{flex:none;width:38px;height:38px;margin-top:-6px;border-radius:10px;display:grid;place-items:center;background:#FFF4E2;color:#B45309}
.fh-hz-ik svg{width:22px;height:22px}
.fh-hz-k:has(>label input:checked) .fh-hz-ik{background:#D97706;color:#fff}
.fh-alt-sec{padding:12px;border:1.5px solid #E8D5B5;border-radius:12px;background:#fff}
.fh-alt-sec b{font-size:1rem}
.fh-alt-sec:has(input:checked){border-color:#D97706;background:#FFF8EE}
.fh-ipucu-k{margin:0;font-size:.78rem;line-height:1.45;color:#92400E}
.fh-ipucu-k:empty{display:none}
.fh-ipucu-k button{border:0;background:none;padding:0;color:#B45309;font:inherit;font-weight:700;text-decoration:underline;cursor:pointer}
.fh-desen{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.fh-desen label{position:relative;cursor:pointer;-webkit-tap-highlight-color:transparent}
.fh-desen input{position:absolute;opacity:0;width:1px;height:1px;pointer-events:none}
.fh-desen span{display:grid;gap:6px;justify-items:center;padding:8px 6px 9px;border:1.5px solid #CBD5E1;border-radius:12px;background:#fff;transition:border-color .15s,box-shadow .15s,background .15s}
.fh-desen svg{width:100%;max-width:96px;height:auto;display:block}
.fh-desen b{font-size:.84rem;font-weight:700;color:#334155}
.fh-desen small{margin-top:-4px;font-size:.7rem;font-weight:600;color:#B45309}
.fh-oda-not{color:#64748B !important}
.fh-desen input:checked+span{border-color:#D97706;background:#FFF8EE;box-shadow:0 0 0 3px rgba(217,119,6,.15)}
.fh-desen input:checked+span b{color:#0F1E3C}
.fh-desen input:focus-visible+span{outline:3px solid rgba(217,119,6,.45);outline-offset:2px}
.fh-ozet{position:relative;scroll-margin-top:70px;background:#FFFDF9;color:#0F1E3C;border:1px solid #EADFCB;border-top:6px solid #D97706;border-radius:16px;padding:20px 18px 22px;box-shadow:0 20px 50px rgba(15,30,60,.14);min-width:0;font-variant-numeric:tabular-nums}
@media(min-width:620px){.fh-ozet{padding:24px 26px}}
.fh-fis-b{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;padding-bottom:14px;margin-bottom:4px;border-bottom:2px dashed #E5D6BC}
.fh-fis-marka{display:flex;align-items:center;gap:8px}
.fh-fis-marka svg{width:22px;height:30px;flex:none}
.fh-fis-marka b{display:block;font:800 1.35rem/1 var(--fd);color:#0F1E3C}
.fh-fis-marka span{display:block;margin-top:3px;font-size:.72rem;font-weight:600;color:#92400E;letter-spacing:.04em}
.fh-fis-no{text-align:right;display:grid;gap:2px}
.fh-fis-no span{font-size:.66rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#94A3B8}
.fh-fis-no span+b+span{letter-spacing:.02em;text-transform:none;font-size:.74rem;font-weight:600;color:#64748B}
.fh-fis-no b{font:800 1rem/1.1 'Inter',system-ui,sans-serif;color:#0F1E3C;letter-spacing:.02em}
.fh-bos{margin:12px 0 4px;font-size:.88rem;line-height:1.5;color:#64748B}
.fh-satir{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;padding:11px 0;border-bottom:1px dotted #DCCDB2;font-size:.92rem;line-height:1.35}
.fh-satir small{display:block;margin-top:2px;font-size:.76rem;color:#64748B}
.fh-satir>span:last-child{flex:none;font-weight:700;white-space:nowrap}
.fh-ara{display:flex;justify-content:space-between;padding:10px 0 0;font-size:.86rem;color:#475569}
.fh-min{margin:6px 0 0;font-size:.8rem;font-weight:600;color:#B45309}
.fh-toplam{margin-top:14px;padding:14px 14px 12px;border-radius:12px;background:linear-gradient(135deg,rgba(47,90,168,.86),rgba(72,112,184,.8));-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);color:#fff;box-shadow:0 10px 26px rgba(47,90,168,.22)}
.fh-liste{display:flex;justify-content:space-between;align-items:baseline;font-size:.84rem;color:rgba(255,255,255,.6)}
.fh-liste s{font-weight:700;text-decoration-thickness:2px;text-decoration-color:#F87171}
.fh-firsat{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin-top:4px}
.fh-firsat span{font:700 .74rem/1.2 'Inter',system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#FCD34D}
.fh-firsat b{font:800 2.5rem/1 var(--fd);color:#FCD34D;letter-spacing:-.01em;white-space:nowrap}
.fh-kazanc{margin:8px 0 0;display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:100px;background:rgba(34,197,94,.16);color:#86EFAC;font-size:.78rem;font-weight:700}
.fh-notlar{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:6px}
.fh-notlar li{position:relative;padding-left:14px;font-size:.78rem;line-height:1.5;color:#475569}
.fh-notlar li::before{content:'';position:absolute;left:0;top:.6em;width:6px;height:6px;border-radius:50%;background:#D97706}
.fh-hata-ozet{margin:10px 0 0;font-size:.82rem;font-weight:600;color:#DC2626;text-align:center}
.fh-alt{margin:14px 0 0;font-size:.74rem;line-height:1.55;color:#64748B}
.fh-hero-btn{display:flex;justify-content:center;flex-wrap:wrap;gap:8px;margin-top:14px}
.fh-ara-btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:34px;padding:0 12px;text-decoration:none;border:1px solid rgba(255,255,255,.3);border-radius:12px;background:rgba(47,90,168,.7);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);color:#fff !important;font:700 .78rem 'Inter',system-ui,sans-serif;cursor:pointer;box-shadow:0 6px 14px rgba(47,90,168,.22)}
.fh-ara-btn svg{width:13px;height:13px;stroke:#fff;fill:none}
.fh-bizi{background:rgba(217,119,6,.86)}
.fh-m{position:fixed;inset:0;z-index:2100;display:flex;align-items:flex-end;justify-content:center;background:rgba(15,30,60,.45);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px)}
@media(min-width:620px){.fh-m{align-items:center;padding:20px}}
.fh-m[hidden]{display:none !important}
.fh-m-kutu{width:100%;max-width:440px;padding:18px 18px calc(18px + env(safe-area-inset-bottom,0px));border-radius:20px 20px 0 0;background:#fff;display:grid;gap:12px;box-shadow:0 -10px 40px rgba(15,30,60,.25)}
@media(min-width:620px){.fh-m-kutu{border-radius:20px}}
.fh-m-kutu>div{display:grid;gap:12px}
.fh-m-ust{display:flex;justify-content:space-between;align-items:center}
.fh-m-ust h2{margin:0;font:800 1.45rem/1 var(--fd);color:#0F1E3C}
.fh-m-kapat{width:40px;height:40px;border-radius:10px;border:1px solid #E2E8F0;background:#fff;font-size:1.1rem;cursor:pointer;color:#334155}
.fh-m-alt{margin:0;font-size:.88rem;line-height:1.5;color:#475569}
.fh-m-gonder{min-height:52px;border:0;border-radius:12px;background:linear-gradient(135deg,#D97706,#B45309);color:#fff;font:800 1.08rem/1 var(--fd);letter-spacing:.06em;text-transform:uppercase;cursor:pointer}
.fh-m-gonder:disabled{opacity:.6}
.fh-m-ok b{font:800 1.2rem/1.2 var(--fd);color:#15803D}
.fh-m-ok p{margin:0;font-size:.9rem;line-height:1.5;color:#475569}
.fh-kvkk{margin:8px 0 0;font-size:.7rem;line-height:1.5;color:#94A3B8;text-align:center}
.fh-kvkk a{color:#64748B;text-decoration:underline}
.fh-tamam{margin-top:12px;padding:12px 14px;border-radius:12px;background:#ECFDF5;border:1px solid #6EE7B7;color:#065F46;font-size:.84rem;line-height:1.5}
.fh-tamam b{display:block;font-size:.9rem}
.fh-sifirla{display:block;margin:12px auto 0;border:0;background:none;padding:6px;font:600 .78rem 'Inter',system-ui,sans-serif;color:#94A3B8;text-decoration:underline;cursor:pointer}
.fh-sifirla:hover{color:#B45309}

.fh-hero .hero-badge{margin-bottom:.8rem}
.fh-hero h1{font-family:var(--fd);font-weight:800;font-size:clamp(2.4rem,9vw,3.8rem);line-height:1;letter-spacing:-.01em;color:#0F1E3C;margin:0 0 .55rem}
.fh-hero h1 em{font-style:normal;color:#D97706}
.fh-hero p{max-width:560px;margin:0 auto;color:#475569;font-size:.95rem;line-height:1.55}
.fh-wrap{max-width:760px;margin:0 auto;padding:14px 5% 72px;display:grid;gap:16px}
.fh-lead{grid-column:1/-1;margin:4px 0 2px;text-align:center;font:700 .72rem/1.4 'Inter',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#B45309;display:flex;align-items:center;justify-content:center;gap:10px}
.fh-lead::before,.fh-lead::after{content:'';flex:none;width:24px;height:1.5px;background:#D97706;opacity:.6}
.fh-form{display:grid;gap:14px;min-width:0}
.fh-adim{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:18px 16px;box-shadow:0 1px 3px rgba(15,30,60,.05);display:grid;gap:14px;scroll-margin-top:80px}
@media(min-width:620px){.fh-adim{padding:22px 22px}}
.fh-adim-b{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.fh-no{width:28px;height:28px;border-radius:8px;background:#0F1E3C;color:#fff;font:800 1rem/28px var(--fd);text-align:center;flex:none}
.fh-adim h2{margin:0;font:800 1.32rem/1.1 var(--fd);color:#0F1E3C;letter-spacing:.01em}
.fh-ipucu{margin-left:auto;font-size:.74rem;color:#64748B}
.fh-iki{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.fh-iki-gen{grid-template-columns:1fr}
@media(min-width:620px){.fh-iki-gen{grid-template-columns:1.6fr 1fr}}
.fh-k{display:grid;gap:7px;min-width:0;scroll-margin-top:90px}
.fh-l{font-size:.8rem;font-weight:700;color:#334155}
.fh-ops{font-weight:500;color:#94A3B8}
.fh-giris{display:flex;align-items:center;height:52px;border:1.5px solid #CBD5E1;border-radius:12px;background:#F8FAFC;overflow:hidden;transition:border-color .2s,box-shadow .2s,background .2s}
.fh-giris:focus-within{border-color:#D97706;box-shadow:0 0 0 4px rgba(217,119,6,.15);background:#fff}
.fh-giris input{flex:1;min-width:0;height:100%;border:0;background:transparent;padding:0 12px;font:700 1.1rem 'Inter',system-ui,sans-serif;color:#0F1E3C;outline:0;-moz-appearance:textfield}
.fh-giris input::-webkit-outer-spin-button,.fh-giris input::-webkit-inner-spin-button{-webkit-appearance:none;margin:0}
.fh-giris input::placeholder{color:#94A3B8;font-weight:500}
.fh-bir{padding:0 14px 0 4px;color:#64748B;font-weight:700}
.fh-step button{flex:none;width:44px;height:100%;border:0;background:transparent;font:500 1.5rem/1 'Inter',system-ui,sans-serif;color:#0F1E3C;cursor:pointer;touch-action:manipulation}
.fh-step button:active{background:rgba(217,119,6,.12)}
.fh-step input{text-align:center;padding:0 2px}
.fh-tarih{margin-top:4px;max-width:260px}
.fh-k textarea{width:100%;border:1.5px solid #CBD5E1;border-radius:12px;background:#F8FAFC;padding:12px;font:500 1rem/1.5 'Inter',system-ui,sans-serif;color:#0F1E3C;resize:vertical;outline:0}
.fh-k textarea:focus{border-color:#D97706;box-shadow:0 0 0 4px rgba(217,119,6,.15);background:#fff}
.fh-hz{display:grid;gap:10px;align-items:start}
.fh-hz-k{border:1.5px solid #E2E8F0;border-radius:14px;background:#fff;transition:border-color .2s,background .2s,box-shadow .2s}
.fh-hz-k:has(>label input:checked){border-color:#D97706;background:#FFFBF4;box-shadow:0 0 0 3px rgba(217,119,6,.12)}
.fh-kutu{width:24px;height:24px;margin-top:1px;border-radius:7px;border:2px solid #94A3B8;background:#fff;flex:none;display:grid;place-items:center;transition:background .15s,border-color .15s}
.fh-kutu svg{width:15px;height:15px;stroke:#fff;opacity:0;transition:opacity .15s}
input:checked+.fh-kutu{background:#D97706;border-color:#D97706}
input:checked+.fh-kutu svg{opacity:1}
input:focus-visible+.fh-kutu{outline:3px solid rgba(217,119,6,.45);outline-offset:2px}
.fh-detay{display:grid;gap:12px;margin:0 14px;padding:12px 0 14px;border-top:1px dashed #F0D3A4}
.fh-sec{display:flex;flex-wrap:wrap;gap:8px}
.fh-sec label{position:relative;cursor:pointer;-webkit-tap-highlight-color:transparent}
.fh-sec input{position:absolute;opacity:0;width:1px;height:1px;pointer-events:none}
.fh-sec span{display:inline-flex;align-items:center;min-height:42px;padding:0 14px;border-radius:10px;border:1.5px solid #CBD5E1;background:#fff;font-size:.88rem;font-weight:600;color:#334155;transition:background .15s,border-color .15s,color .15s}
.fh-sec label:hover span{border-color:#94A3B8}
.fh-sec input:checked+span{background:#0F1E3C;border-color:#0F1E3C;color:#fff}
.fh-sec input:focus-visible+span{outline:3px solid rgba(217,119,6,.45);outline-offset:2px}
.fh-sec.dikey{flex-direction:column}
.fh-sec.dikey span{width:100%;min-height:50px;gap:12px;padding:10px 14px;line-height:1.35}
.fh-sec.dikey span::before{content:'';flex:none;width:20px;height:20px;border-radius:50%;border:2px solid #94A3B8;background:#fff;box-sizing:border-box}
.fh-sec.dikey input:checked+span{background:#FFFBF4;border-color:#D97706;color:#0F1E3C}
.fh-sec.dikey input:checked+span::before{border:6px solid #D97706}
.fh-ozel{display:grid;gap:12px;padding:14px;border-radius:12px;background:#FFF4E2;border:1.5px solid #F0C27A;color:#7C2D12;font-size:.92rem;line-height:1.5}
.fh-ozel b{font-weight:700}
.fh-ozel-b{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.fh-ozel-b a{display:flex;align-items:center;justify-content:center;gap:7px;min-height:46px;border-radius:10px;color:#fff !important;font-weight:700;font-size:.9rem;white-space:nowrap}
.fh-ozel-tel{background:linear-gradient(135deg,#1E3A8A,#0F1E3C)}.fh-ozel-wa{background:linear-gradient(135deg,#25D366,#16A34A)}
.fh-ozel-b svg{flex:none}
.fh-kilit{opacity:.32;pointer-events:none;filter:grayscale(.6);transition:opacity .25s,filter .25s;user-select:none}
.fh-uyari-alan{margin:0;font-size:.8rem;font-weight:600;color:#B45309}
.fh-bilgi{margin:0;font-size:.82rem;line-height:1.5;color:#92400E;background:#FFF4E2;border-radius:10px;padding:9px 12px}
.fh-bilgi:empty{display:none}
.fh-renk{margin-top:2px;border:1.5px dashed #F0C27A;border-radius:14px;background:#FFF8EE}
.fh-renk:has(input:checked){border-style:solid;border-color:#D97706}
.fh-hata{margin:0;font-size:.8rem;font-weight:600;color:#DC2626}
.fh-k.hata .fh-giris{border-color:#DC2626;box-shadow:0 0 0 4px rgba(220,38,38,.12)}
.fh-k.hata .fh-sec span{border-color:#FCA5A5}
.fh-adim.hata{border-color:#FCA5A5;box-shadow:0 0 0 4px rgba(220,38,38,.08)}
.fh-gonder{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;min-height:58px;margin-top:18px;padding:0 14px;border-radius:12px;background:linear-gradient(135deg,#25D366,#16A34A);color:#fff !important;font:800 1.12rem/1.1 var(--fd);letter-spacing:.05em;text-transform:uppercase;text-align:center;box-shadow:0 12px 28px rgba(22,163,74,.35);transition:transform .2s,filter .2s}
.fh-gonder:hover{transform:translateY(-2px);filter:brightness(1.06)}
.fh-gonder svg{flex:none;width:22px;height:22px}
.fh-linkler{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}
.fh-linkler a{display:inline-flex;align-items:center;min-height:38px;padding:0 13px;border-radius:100px;border:1px solid #E2E8F0;background:#fff;font-size:.8rem;font-weight:600;color:#475569}
.fh-linkler a:hover{border-color:#D97706;color:#B45309}
.float-btns{display:none !important}
.fh-bar{display:flex;align-items:center;justify-content:space-between;gap:12px;position:fixed;left:0;right:0;bottom:0;z-index:900;padding:9px max(12px,calc((100% - 760px)/2 + 5%)) calc(9px + env(safe-area-inset-bottom,0px)) max(16px,calc((100% - 760px)/2 + 5%));background:rgba(47,90,168,.64);-webkit-backdrop-filter:blur(14px) saturate(1.5);backdrop-filter:blur(14px) saturate(1.5);border-top:2px solid rgba(245,158,11,.85);transition:transform .35s cubic-bezier(.16,1,.3,1),opacity .3s}
.fh-bar.gizli{transform:translateY(110%);opacity:0;pointer-events:none}
.fh-bar-t{display:flex;flex-direction:column;gap:3px}
.fh-bar-t span{font:700 .62rem/1 'Inter',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:rgba(255,255,255,.9)}
.fh-bar-t b{font:800 1.75rem/1 var(--fd);color:#FDE68A;letter-spacing:-.01em;text-shadow:0 1px 3px rgba(20,30,60,.45)}
.fh-bar-t>span{text-shadow:0 1px 2px rgba(20,30,60,.4)}
.fh-bar-f{display:flex !important;align-items:baseline;gap:8px;letter-spacing:0 !important;text-transform:none !important}
.fh-bar-f s{font:700 .95rem/1 'Inter',system-ui,sans-serif;color:rgba(255,255,255,.7);text-decoration-color:#F87171;text-decoration-thickness:2px}
.fh-bar-git{display:inline-flex;align-items:center;gap:8px;min-height:46px;padding:0 16px;border-radius:10px;background:rgba(187,247,208,.88);border:1px solid rgba(255,255,255,.5);color:#14532D !important;font:700 .9rem/1 'Inter',system-ui,sans-serif;white-space:nowrap}
.fh-bar-git svg{width:16px;height:16px}
body{padding-bottom:calc(72px + env(safe-area-inset-bottom,0px))}
.gt-cerez{bottom:calc(78px + env(safe-area-inset-bottom,0px)) !important}
@media print{.fh-ozet,.fh-form,.fh-bar{display:none !important}}
"""

JS = r"""<script>(function(){
var C=__C__,WA='__WA__',f=document.getElementById('fh');if(!f)return;
var ANAH='gt-fh-v2';
function q(s,r){return (r||document).querySelector(s)}function qa(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))}
var NF=new Intl.NumberFormat('tr-TR',{maximumFractionDigits:0}),NF1=new Intl.NumberFormat('tr-TR',{maximumFractionDigits:1});
function tl(x){return NF.format(Math.round(x))+' ₺'}
function sayi(el){if(!el)return 0;var v=parseFloat(String(el.value).replace(/\s/g,'').replace(',','.'));return isFinite(v)&&v>0?v:0}
function tam(el){var v=parseInt(el&&el.value,10);return isFinite(v)&&v>0?v:0}
function sec(n){var r=q('input[name="'+n+'"]:checked',f);return r?r.value:''}
function secAd(n){var r=q('input[name="'+n+'"]:checked',f);if(!r)return '';var s=r.nextElementSibling,b=s.querySelector('b');return (b||s).textContent}
function hz(k){var c=q('input[name="hz"][value="'+k+'"]',f);return !!(c&&c.checked)}
function isa(id){var c=document.getElementById(id);return !!(c&&c.checked)}
function miktar(x,b){return NF1.format(x)+' '+b}
var alan=q('#fh-alan'),oda=q('#fh-oda'),kapi=q('#fh-kapi'),supm=q('#fh-supm');

/* teklif numarası ve tarih */
var B=new Date(),GUN=B.getFullYear()+'-'+('0'+(B.getMonth()+1)).slice(-2)+'-'+('0'+B.getDate()).slice(-2);
var TARIH=GUN.split('-').reverse().join('.'),NO='';
function yeniNo(){NO='GT-'+GUN.slice(5,7)+GUN.slice(8,10)+'-'+(1000+Math.floor(Math.random()*9000))}

/* ERP bağlantısı (Supabase web_parke): ziyaret, ilk hesap, numara, arama talebi, teklif */
var OTURUM=(function(){try{var o=sessionStorage.getItem('gt-fh-o');if(!o){o='fh'+Date.now().toString(36)+Math.random().toString(36).slice(2,8);sessionStorage.setItem('gt-fh-o',o)}return o}catch(e){return ''}})();
var BEN=(function(){try{var m=location.search.match(/[?&]ben=([01])/);if(m)localStorage.setItem('gt-ben',m[1]);return localStorage.getItem('gt-ben')==='1'}catch(e){return false}})();
var GELIS=(function(){try{var g=sessionStorage.getItem('gt-fh-g');if(g==null){var r=document.referrer?new URL(document.referrer):null;g=r?(r.host===location.host?r.pathname:r.host):'';sessionStorage.setItem('gt-fh-g',g)}return g}catch(e){return ''}})();
function reklamMi(){try{return sessionStorage.getItem('gt_reklam')==='1'||/[?&](gclid|gbraid|wbraid)=/.test(location.search)}catch(e){return false}}
function erp(tur,veri){var b={tur:tur,oturum:OTURUM,gelis:GELIS,reklam:reklamMi()};for(var k in veri)b[k]=veri[k];var g=JSON.stringify({p:b});
  if(!C.sb)return Promise.resolve({ok:false});
  return fetch(C.sb+'/rest/v1/rpc/web_parke',{method:'POST',keepalive:g.length<60000,headers:{'Content-Type':'application/json',apikey:C.sbKey,Authorization:'Bearer '+C.sbKey},body:g})
    .then(function(r){return r.ok?r.json():{ok:false}}).catch(function(){return {ok:false}})}
var ODALAR=[];

function alanDurum(){var a=sayi(alan);return !a?'bos':a<C.alan_min?'az':a>C.alan_max?'cok':'ok'}
function alanGecerli(){return alanDurum()==='ok'?sayi(alan):0}
function otoDoldur(){
  if(kapi.dataset.elle!=='1'){var n=tam(oda);kapi.value=n?n:1}
  if(supm.dataset.elle!=='1'){var A=alanGecerli(),N=tam(oda),K=hz('kapi')&&tam(kapi)?tam(kapi):N;
    supm.value=(A&&N)?Math.max(1,Math.ceil(N*4*Math.sqrt(A/N)-K*0.9)):''}
}

function hesap(){
  var A=alanGecerli(),H=C.hizmet,s={kalem:[],not:[],A:A,N:tam(oda)};
  var mon=hz('montaj'),sup=hz('supurgelik'),kombi=mon&&sup,sk=C.sekil[sec('sekil')||'duz'],ag=false;
  function ekle(ad,mik,birim,fiyat,alt){if(mik>0)s.kalem.push({ad:ad,mik:mik,birim:birim,tutar:Math.round(mik*fiyat),alt:alt||''})}
  if(kombi){ag=true;ekle(H.kombi.ad,A,'m²',H.montaj.fiyat*sk.carpan+(H.kombi.fiyat-H.montaj.fiyat),'Döşeme: '+sk.ad)}
  else{
    if(mon){ag=true;ekle(H.montaj.ad,A,'m²',H.montaj.fiyat*sk.carpan,'Döşeme: '+sk.ad)}
    if(sup){s.supOto=supm.dataset.elle!=='1';ekle(H.supurgelik.ad,sayi(supm),'m',H.supurgelik.fiyat,s.supOto?'Tahmini uzunluk':'')}
  }
  if(mon&&isa('fh-silte')){ag=true;ekle(H.silte.ad,A,'m²',H.silte.fiyat)}
  if(hz('sokme')){ag=true;var mv=sec('mevcut');ekle(H.sokme.ad,A,'m²',H.sokme.fiyat*(C.mevcut[mv]||1),mv?'Mevcut: '+secAd('mevcut'):'');
    if(isa('fh-atik'))ekle(H.atik.ad,A,'m²',H.atik.fiyat)}
  if(hz('kapi'))ekle(H.kapi.ad,tam(kapi),'adet',H.kapi.fiyat);
  if(sec('esya')==='tasima'){ag=true;ekle('Eşya taşıma',A,'m²',C.esya_m2)}
  s.urunVar=mon||sup;
  if(s.urunVar&&sec('urun')==='getir'&&s.kalem.length)s.kalem.push({ad:'Ürün temini ve getirme',mik:0,birim:'',tutar:C.urun_getir,alt:'Mağazadan adresinize'});
  s.alanGerek=ag;
  s.ara=s.kalem.reduce(function(t,k){return t+k.tutar},0);
  s.min=s.kalem.length>0&&s.ara<C.minimum;
  s.liste=s.kalem.length?Math.max(s.ara,C.minimum):0;
  s.firsat=s.liste?Math.min(s.liste,Math.max(Math.floor(s.liste/1000)*1000,C.minimum)):0;
  s.indirim=s.liste-s.firsat;
  if(s.urunVar&&sec('urun')==='getir')s.not.push('Ürün bedeli, keşifte birlikte seçeceğimiz modele göre ayrıca bildirilir.');
  if(sup&&!kombi&&s.supOto&&sayi(supm))s.not.push('Süpürgelik uzunluğu alan ve oda sayısından tahmin edildi.');
  if(s.kalem.length)s.not.push('Fiyat girdiğiniz bilgilere göre hesaplandı; ölçüler ücretsiz keşifte doğrulanır.');
  return s;
}

function kilit(){var cok=alanDurum()==='cok';q('#fh-ozel').hidden=!cok;
  qa('.fh-adim',f).slice(1).concat([q('#fh-ozet'),q('#fh-bar')]).forEach(function(el){el.classList.toggle('fh-kilit',cok);if(cok)el.setAttribute('inert','');else el.removeAttribute('inert')});
  var u=q('.fh-uyari-alan');if(u&&alanDurum()!=='az')u.remove()}
function azUyar(){var ak=q('[data-alan="alan"]');if(alanDurum()==='az'&&!q('.fh-uyari-alan',ak)&&!ak.classList.contains('hata')){var p=document.createElement('p');p.className='fh-uyari-alan';p.textContent='Minimum '+C.alan_min+' m² girmelisiniz.';ak.appendChild(p)}}

function goster(){kilit();
  var mon=hz('montaj'),sup=hz('supurgelik');
  qa('[data-detay]',f).forEach(function(d){d.hidden=!hz(d.getAttribute('data-detay'))});
  q('[data-alan="supm"]').hidden=mon&&sup;
  var ur=mon||sup;q('#fh-urun-adim').hidden=!ur;
  qa('[data-no]',f).forEach(function(n,i){n.textContent=(ur?4:3)+i});
  q('#fh-tarih-k').hidden=sec('zaman')!=='tarih';
  var sn=q('#fh-sup-not');
  if(supm.dataset.elle==='1')sn.innerHTML='Girdiğiniz uzunluk kullanılıyor. <button type="button" data-oto="fh-supm">Tahmine dön</button>';
  else sn.textContent=supm.value?'Alan ve oda sayısından tahmin edildi; biliyorsanız değiştirin.':'Alanı ve oda sayısını girin, uzunluğu tahmin edelim ya da metreyi kendiniz yazın.';
  var kn=q('#fh-kapi-not');
  if(kapi.dataset.elle==='1')kn.innerHTML=tam(oda)?'<button type="button" data-oto="fh-kapi">Oda sayısına eşitle</button>':'';
  else kn.textContent=tam(oda)?'Oda sayısına göre dolduruldu; farklıysa değiştirin.':'Kapı sayınızı yazın ya da + / − ile değiştirin.';
}

var gos=0,anim=0;
function say(hedef){var el1=q('#fh-toplam'),el2=q('#fh-bar-t'),bas=gos,t0=0;cancelAnimationFrame(anim);
  function yaz(v){gos=v;el1.textContent=el2.textContent=tl(v)}
  if(bas===hedef||!window.requestAnimationFrame||(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)){yaz(hedef);return}
  function ad(ts){if(!t0)t0=ts;var p=Math.min(1,(ts-t0)/380);yaz(bas+(hedef-bas)*(1-Math.pow(1-p,3)));if(p<1)anim=requestAnimationFrame(ad);else yaz(hedef)}
  anim=requestAnimationFrame(ad)}

function ciz(){
  otoDoldur();goster();var s=hesap(),h='';
  s.kalem.forEach(function(k){h+='<div class="fh-satir"><span>'+k.ad+'<small>'+[k.mik?miktar(k.mik,k.birim):'',k.alt].filter(Boolean).join(' · ')+'</small></span><span>'+tl(k.tutar)+'</span></div>'});
  if(!h){var bos;
    if(alanDurum()==='az')bos='Fiyat için en az '+C.alan_min+' m² girin.';
    else if(!q('input[name="hz"]:checked',f))bos='Fiyatı görmek için toplam alanı girip hizmet seçin.';
    else if(s.alanGerek&&!s.A)bos='Fiyatı görmek için toplam alanı girin.';
    else bos='Fiyatı görmek için seçtiğiniz hizmetin miktarını girin.';
    h='<p class="fh-bos">'+bos+'</p>'}
  else if(s.alanGerek&&!s.A)h+='<p class="fh-bos">Metrekareye bağlı kalemler için toplam alanı girin.</p>';
  q('#fh-satirlar').innerHTML=h;
  q('#fh-ara').hidden=!s.min;q('#fh-ara-t').textContent=tl(s.ara);q('#fh-min').hidden=!s.min;
  var ind=s.indirim>0;
  q('#fh-liste').hidden=!ind;q('#fh-liste-t').textContent=tl(s.liste);
  q('#fh-firsat-l').textContent=ind?'Size özel fırsat fiyatı':'Toplam';
  q('#fh-bar-l').textContent=ind?'Fırsat fiyatı':'Toplam';var bl=q('#fh-bar-liste');bl.hidden=!ind;bl.textContent=tl(s.liste);
  var kz=q('#fh-kazanc');kz.hidden=!ind;kz.textContent=tl(s.indirim)+' indirim kazandınız';
  say(s.firsat);
  var bt=tam(q('#fh-butce'));q('#fh-butce-s').hidden=!bt;q('#fh-butce-t').textContent=tl(bt);
  q('#fh-notlar').innerHTML=s.not.map(function(n){return '<li>'+n+'</li>'}).join('');
  q('#fh-no').textContent=NO;q('#fh-tarih-fis').textContent=TARIH;
  cizimOzet();
  if(s.kalem.length&&!BEN){clearTimeout(hesapZ);hesapZ=setTimeout(hesapBildir,4000)}
}
var hesapZ=0;
function kisaOzet(s){return (s.A?NF1.format(s.A)+' m² · ':'')+s.kalem.map(function(k){return k.ad}).join(', ')}
function hesapBildir(){try{if(sessionStorage.getItem('gt-fh-h'))return;sessionStorage.setItem('gt-fh-h','1')}catch(e){}var s=hesap();if(s.kalem.length)erp('hesap',{toplam:s.firsat,ozet:kisaOzet(s)})}
function cizimOzet(){var k=q('#fh-cizimler'),a=q('#ya-ac'),alt=q('#ya-ac-alt');
  if(!ODALAR.length){k.hidden=true;k.innerHTML='';if(a)a.classList.remove('dolu');if(alt)alt.textContent='Odanız düzgün değil mi? Çizerek hesaplayın.';return}
  k.hidden=false;k.innerHTML=ODALAR.map(function(o){return '<figure>'+o.svg+'<figcaption>'+o.ad.replace(/[<>&]/g,'')+' · '+NF1.format(o.alan)+' m²</figcaption></figure>'}).join('');
  var t=ODALAR.reduce(function(x,o){return x+o.alan},0);if(a)a.classList.add('dolu');if(alt)alt.textContent=ODALAR.length+' oda aktarıldı · '+NF1.format(Math.round(t*10)/10)+' m² · düzenlemek için dokunun'}
window.FHC={aktar:function(d){alan.value=d.alan;oda.value=d.oda;if(d.supm){supm.value=d.supm;supm.dataset.elle='1'}if(d.kapi){kapi.value=d.kapi;kapi.dataset.elle='1'}
  ODALAR=d.odalar||[];hataTemizle();var u=q('.fh-uyari-alan');if(u)u.remove();azUyar();ciz();kaydet();
  setTimeout(function(){q('[data-alan="hz"]').scrollIntoView({behavior:'smooth',block:'start'})},200)}};

/* form hafızası: yalnızca bu cihazda saklanır */
function kaydet(){try{var d={no:NO,gun:GUN,v:{},r:{},c:{},hz:[],elle:{}};
  qa('input[type=number],input[type=text],input[type=date],textarea',f).forEach(function(i){if(i.id&&i.value)d.v[i.id]=i.value});
  qa('input[type=radio]:checked',f).forEach(function(i){d.r[i.name]=i.value});
  qa('input[type=checkbox]:checked',f).forEach(function(i){if(i.name==='hz')d.hz.push(i.value);else if(i.id)d.c[i.id]=1});
  [supm,kapi].forEach(function(i){if(i.dataset.elle==='1')d.elle[i.id]=1});d.odalar=ODALAR;
  localStorage.setItem(ANAH,JSON.stringify(d))}catch(e){}}
function yukle(){var d=null;try{d=JSON.parse(localStorage.getItem(ANAH)||'null')}catch(e){}
  if(!d){yeniNo();return}
  if(d.gun===GUN&&d.no)NO=d.no;else yeniNo();
  Object.keys(d.v||{}).forEach(function(id){var i=document.getElementById(id);if(i)i.value=d.v[id]});
  Object.keys(d.r||{}).forEach(function(n){qa('input[name="'+n+'"]',f).forEach(function(i){i.checked=i.value===d.r[n]})});
  qa('input[name="hz"]',f).forEach(function(i){i.checked=(d.hz||[]).indexOf(i.value)>-1});
  Object.keys(d.c||{}).forEach(function(id){var i=document.getElementById(id);if(i)i.checked=true});
  Object.keys(d.elle||{}).forEach(function(id){var i=document.getElementById(id);if(i)i.dataset.elle='1'});
  if(Array.isArray(d.odalar))ODALAR=d.odalar;
}

function hataTemizle(){qa('.hata',f).forEach(function(x){x.classList.remove('hata')});qa('.fh-hata',f).forEach(function(x){x.remove()});q('#fh-hata-ozet').hidden=true}
function denetle(){
  hataTemizle();var s=hesap(),E=[];
  function hata(ad,msg){var k=q('[data-alan="'+ad+'"]',f);if(!k)return;k.classList.add('hata');var p=document.createElement('p');p.className='fh-hata';p.textContent=msg;k.appendChild(p);E.push(k)}
  if(!q('input[name="hz"]:checked',f))hata('hz','En az bir hizmet seçin.');
  if(alanDurum()==='az')hata('alan','Minimum '+C.alan_min+' m² girmelisiniz.');else if(s.alanGerek&&!s.A)hata('alan','Toplam alanı girin.');
  if(hz('supurgelik')&&!hz('montaj')&&!sayi(supm))hata('supm','Süpürgelik uzunluğunu girin.');
  if(hz('sokme')&&!sec('mevcut'))hata('mevcut','Mevcut zemini seçin.');
  if(hz('kapi')&&!tam(kapi))hata('fh-kapi','Kapı sayısını girin.');
  if(!q('#fh-urun-adim').hidden&&!sec('urun'))hata('urun','Bir seçenek işaretleyin.');
  if(!sec('esya'))hata('esya','Eşya durumunu seçin.');
  if(!q('#fh-ad').value.trim())hata('ad','Adınızı yazın.');
  return E;
}

function mesaj(){
  var s=hesap(),L=['Merhaba, laminat parke fiyat hesaplama sayfasından teklif gönderiyorum.',''];
  L.push('*Teklif No:* '+NO+' ('+TARIH+')');
  L.push('*Ad soyad:* '+q('#fh-ad').value.trim());
  var tl2=q('#fh-tel').value.trim();if(tl2)L.push('*Telefon:* '+tl2);
  L.push('*Toplam alan:* '+(s.A?NF1.format(s.A)+' m²':'-')+(s.N?' · '+s.N+' oda/bölüm':''));
  L.push('','*Hizmetler:*');
  s.kalem.forEach(function(k){L.push('• '+k.ad+(k.alt?' ('+k.alt+')':'')+': '+(k.mik?miktar(k.mik,k.birim)+' → ':'')+tl(k.tutar))});
  if(s.min)L.push('Ara toplam '+tl(s.ara)+', minimum iş bedeli uygulandı.');
  if(s.indirim>0){L.push('Liste fiyatı: '+tl(s.liste));L.push('*Fırsat fiyatı: '+tl(s.firsat)+'*')}else L.push('*Toplam: '+tl(s.firsat)+'*');
  var bt=tam(q('#fh-butce'));if(bt)L.push('*Bütçem: '+tl(bt)+'*');
  L.push('');
  if(hz('montaj')&&sec('zemin'))L.push('Alttaki zemin: '+secAd('zemin'));
  if(hz('supurgelik')&&sec('suptur'))L.push('Süpürgelik türü: '+secAd('suptur'));
  if(!q('#fh-urun-adim').hidden&&sec('urun'))L.push('Ürün: '+secAd('urun'));
  if(sec('mekan'))L.push('Mekân: '+secAd('mekan'));
  if(sec('esya'))L.push('Eşya: '+secAd('esya'));
  var z=sec('zaman');if(z)L.push('Zaman: '+(z==='tarih'?(q('#fh-tarih').value?q('#fh-tarih').value.split('-').reverse().join('.'):'Belirli bir tarih'):secAd('zaman')));
  var n=q('#fh-not').value.trim();if(n)L.push('Not: '+n);
  if(ODALAR.length){L.push('','*Oda ölçüleri:*');ODALAR.forEach(function(o){L.push('• '+o.ad+': '+NF1.format(o.alan)+' m² ('+o.ozet+')')})}
  if(isa('fh-renk'))L.push('','Ücretsiz renk denemesi istiyorum, oda fotoğraflarını bu mesajın ardından gönderiyorum.');
  return L.join('\n');
}

function ozetGizle(){if(!q('.hata',f))q('#fh-hata-ozet').hidden=true}
function degisti(e){var t=e.target;
  if(t===supm||t===kapi){if(t.value==='')delete t.dataset.elle;else t.dataset.elle='1'}
  var k=t.closest&&t.closest('.hata');if(k){k.classList.remove('hata');var p=q('.fh-hata',k);if(p)p.remove()}
  ozetGizle();ciz();kaydet()}
f.addEventListener('input',degisti);f.addEventListener('change',degisti);
f.addEventListener('click',function(e){
  var o=e.target.closest('[data-oto]');if(o){var i=document.getElementById(o.getAttribute('data-oto'));delete i.dataset.elle;ciz();kaydet();return}
  var b=e.target.closest('[data-adim]');if(!b)return;var i=b.parentNode.querySelector('input'),v=(parseInt(i.value,10)||0)+parseInt(b.getAttribute('data-adim'),10);
  i.value=Math.max(0,Math.min(99,v));i.dispatchEvent(new Event('input',{bubbles:true}))});
alan.addEventListener('blur',azUyar);alan.addEventListener('change',azUyar);
var tr=q('#fh-tarih');if(tr)tr.min=GUN;
q('#fh-gonder').addEventListener('click',function(e){var E=denetle();
  if(E.length){e.preventDefault();e.stopImmediatePropagation();q('#fh-hata-ozet').hidden=false;E[0].scrollIntoView({behavior:'smooth',block:'center'});var i=q('input:not([type=radio]):not([type=checkbox]),textarea',E[0]);if(i)setTimeout(function(){i.focus({preventScroll:true})},350);return}
  var m=mesaj();this.href='https://wa.me/'+WA+'?text='+encodeURIComponent(m);teklifGonder(m);},true);
var sonPaket='';
function paket(m){var s=hesap(),d={alan:s.A,oda:s.N,hizmetler:qa('input[name="hz"]:checked',f).map(function(i){return i.value}),
   sekil:hz('montaj')?secAd('sekil'):'',silte:hz('montaj')&&isa('fh-silte'),zemin:sec('zemin'),mevcut:sec('mevcut'),atik:hz('sokme')&&isa('fh-atik'),
   kapi:hz('kapi')?tam(kapi):0,supurgelik_m:hz('supurgelik')?sayi(supm):0,suptur:sec('suptur'),urun:!q('#fh-urun-adim').hidden?secAd('urun'):'',
   mekan:sec('mekan'),esya:secAd('esya'),zaman:sec('zaman')==='tarih'?(q('#fh-tarih').value||'Belirli bir tarih'):sec('zaman'),not:q('#fh-not').value.trim(),
   renk:isa('fh-renk'),minimum:s.min,ara:s.ara,indirim:s.indirim};
  var P={teklif_no:NO,ad:q('#fh-ad').value.trim(),tel:q('#fh-tel').value.trim(),toplam:s.firsat,liste:s.liste,alan:s.A,butce:tam(q('#fh-butce'))||null,
   ozet:kisaOzet(s),kalemler:s.kalem,detay:d,cizimler:ODALAR,mesaj:m||''};return P}
function teklifGonder(m){var P=paket(m);
  var imza=JSON.stringify(P),k=q('#fh-tamam');k.hidden=false;
  k.innerHTML='<b>WhatsApp açılıyor…</b>Açılan mesajı göndermeyi unutmayın.';
  if(imza===sonPaket){k.innerHTML='<b>Teklifiniz bize ulaştı ('+NO+').</b>WhatsApp\'ta açılan mesajı göndermeyi unutmayın; fotoğraf eklemek isterseniz oradan iletebilirsiniz.';return}
  erp('teklif',P).then(function(r){if(r&&r.ok){sonPaket=imza;k.innerHTML='<b>Teklifiniz bize ulaştı ('+NO+').</b>WhatsApp\'ta açılan mesajı göndermeyi unutmayın; fotoğraf eklemek isterseniz oradan iletebilirsiniz.'}
    else k.innerHTML='<b>WhatsApp\'ta açılan mesajı gönderin.</b>Teklifiniz mesajla birlikte bize ulaşacak.'})}

/* numara yazılınca (gönderilmese de) bildirim */
var telInp=q('#fh-tel'),telZ=0,telGiden={};
function telTam(r){return (r.length===10&&/^[2-5]/.test(r))||(r.length===11&&r[0]==='0')||(r.length===12&&r.slice(0,2)==='90')}
function telKontrol(){var t=telInp.value.replace(/[^0-9+]/g,''),r=t.replace(/\D/g,'');if(BEN||!(telTam(r)||(/^(\+|00)/.test(t)&&r.length>=11&&r.length<=15))||telGiden[r])return;telGiden[r]=1;
  var P=paket('');delete P.mesaj;P.tel=t;erp('numara',P)}
telInp.addEventListener('input',function(){clearTimeout(telZ);var r=telInp.value.replace(/\D/g,'');telZ=setTimeout(telKontrol,telTam(r)?700:2500)});telInp.addEventListener('blur',telKontrol);

/* Sizi Arayalım penceresi */
var aM=q('#fh-ara-m'),aOnce=null;
function aAc(){aOnce=document.activeElement;aM.hidden=false;q('#fh-ara-form').hidden=false;q('#fh-ara-ok').hidden=true;q('#fh-ara-hata').hidden=true;
  if(!q('#fh-ara-ad').value)q('#fh-ara-ad').value=q('#fh-ad').value;if(!q('#fh-ara-tel').value)q('#fh-ara-tel').value=telInp.value;setTimeout(function(){q('#fh-ara-ad').focus()},40)}
function aKapat(){aM.hidden=true;if(aOnce&&aOnce.focus)aOnce.focus()}
q('#fh-ara-ac').addEventListener('click',aAc);
aM.addEventListener('click',function(e){if(e.target===aM||e.target.closest('[data-m-kapat]'))aKapat()});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!aM.hidden)aKapat()});
q('#fh-ara-gonder').addEventListener('click',function(){var ad=q('#fh-ara-ad').value.trim(),t=q('#fh-ara-tel').value.trim(),r=t.replace(/\D/g,''),h=q('#fh-ara-hata'),b=this;
  if(ad.length<2||r.length<10){h.textContent=ad.length<2?'Adınızı yazın.':'Telefon numaranızı eksiksiz yazın.';h.hidden=false;return}
  h.hidden=true;b.disabled=true;b.textContent='Gönderiliyor…';
  erp('ara',{ad:ad,tel:t}).then(function(s){b.disabled=false;b.textContent='Beni Arayın';
    if(s&&s.ok){q('#fh-ara-form').hidden=true;q('#fh-ara-ok').hidden=false;try{if(window.gtag)gtag('event','arama_talebi')}catch(e){}}
    else{h.innerHTML='Talep şu an iletilemedi. Lütfen bizi arayın: <a href="tel:'+C.tel+'">'+C.telG+'</a>';h.hidden=false}})});
(function(){if(BEN)return;try{var z=+localStorage.getItem('gt-fh-z')||0;if(Date.now()-z<12*3600*1000)return;localStorage.setItem('gt-fh-z',String(Date.now()))}catch(e){}erp('ziyaret',{})})();
q('#fh-sifirla').addEventListener('click',function(){try{localStorage.removeItem(ANAH)}catch(e){}
  try{localStorage.removeItem('gt-fh-ya')}catch(e){}ODALAR=[];q('#fh-tamam').hidden=true;
  f.reset();delete supm.dataset.elle;delete kapi.dataset.elle;hataTemizle();yeniNo();gos=0;ciz();f.scrollIntoView({behavior:'smooth',block:'start'})});
yukle();ciz();
var oz=q('#fh-ozet'),bar=q('#fh-bar');
if(window.IntersectionObserver)new IntersectionObserver(function(en){bar.classList.toggle('gizli',en[0].isIntersecting)},{threshold:0.15}).observe(oz);
bar.querySelector('a').addEventListener('click',function(e){e.preventDefault();oz.scrollIntoView({behavior:'smooth',block:'start'})});
})();</script>"""
