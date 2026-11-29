# -*- coding: utf-8 -*-
"""Laminat parke Fiyat Hesapla sayfası (yalnızca parke sitelerindeki düğmeyle ulaşılır, Google'a kapalı).

FİYATLAR BURADA: birim fiyatlar ve çarpanlar yalnızca FIYAT sözlüğünden okunur.
"""
import json

FIYAT = {
    "minimum": 2000,  # toplam bunun altında kalırsa minimum iş bedeli uygulanır
    "hizmet": {
        "montaj":     {"ad": "Parke Montaj",              "birim": "m²",   "fiyat": 1},
        "supurgelik": {"ad": "Süpürgelik Montaj",         "birim": "m",    "fiyat": 1},
        "kombi":      {"ad": "Parke + Süpürgelik Montaj", "birim": "m²",   "fiyat": 1},  # montaj ve süpürgelik birlikte seçilince
        "silte":      {"ad": "Şilte Serimi",              "birim": "m²",   "fiyat": 1},
        "sokme":      {"ad": "Parke Sökme",               "birim": "m²",   "fiyat": 1},
        "atik":       {"ad": "Atık Götürme",              "birim": "m²",   "fiyat": 50},
        "kapi":       {"ad": "Kapı Altı Kesme",           "birim": "adet", "fiyat": 1},
    },
    # döşeme şekli çarpanı: parke montajına (ve parke + süpürgelik fiyatına) uygulanır
    "sekil": {"duz": {"ad": "Düz", "carpan": 1}, "balik": {"ad": "Balıksırtı", "carpan": 1}, "macar": {"ad": "Macar", "carpan": 1}},
    # eşyalı evde (eşyaları biz taşıyoruz) metrekare başına ek ücret; kat çarpanı bu tutara uygulanır
    "esya_m2": 1,
    "kat": {"giris": {"ad": "Giriş / bahçe katı", "carpan": 1}, "k1": {"ad": "1. kat", "carpan": 1}, "k2": {"ad": "2. kat", "carpan": 1},
            "k3": {"ad": "3. kat", "carpan": 1}, "k4": {"ad": "4. kat ve üstü", "carpan": 1}},
    "asansor_varsa_kat_carpani_yok": True,  # asansör varsa kat çarpanı uygulanmaz (1 sayılır)
}

HIZMET_SIRA = [
    ("montaj", "Laminat parkenin döşenmesi"),
    ("supurgelik", "Tüm süpürgelik çeşitleri, tek başına da"),
    ("silte", "Parke altına şilte serimi"),
    ("sokme", "Zemin kırmadan eski kaplamanın sökümü"),
    ("atik", "Zeminden sökülen eski ürününüzün götürülmesi"),
    ("kapi", "Kapıların yeni zemine göre kesilmesi"),
]

TIK = '<svg viewBox="0 0 24 24" fill="none" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7"/></svg>'


def _secim(ad, secenekler, sinif="", bas=None, zorunlu=False):
    """Tek seçimlik hap düğmeler. secenekler: [(deger, etiket)]"""
    return '<div class="fh-sec%s" role="radiogroup">%s</div>' % (
        (" " + sinif) if sinif else "",
        "".join('<label><input type="radio" name="%s" value="%s"%s%s><span>%s</span></label>' % (
            ad, d, ' checked' if d == bas else "", ' required' if zorunlu and i == 0 else "", t) for i, (d, t) in enumerate(secenekler)))


def _grup(etiket, ic, ad="", ek=""):
    return '<div class="fh-k"%s%s><span class="fh-l">%s</span>%s</div>' % (' data-alan="%s"' % ad if ad else "", ek, etiket, ic)


def _adet(id_, etiket, bas="", ph="0"):
    return ('<div class="fh-k" data-alan="%s"><label class="fh-l" for="%s">%s</label><div class="fh-giris fh-step">'
            '<button type="button" data-adim="-1" aria-label="Azalt">−</button><input id="%s" type="number" inputmode="numeric" min="0" max="99" step="1" value="%s" placeholder="%s">'
            '<button type="button" data-adim="1" aria-label="Artır">+</button></div></div>') % (id_, id_, etiket, id_, bas, ph)


def govde(wa_no, ikon_wa, parke_linkleri, tel, tel_gorunen, ikon_tel):
    from urllib.parse import quote
    H = FIYAT["hizmet"]
    detay = {
        "montaj": _grup("Döşeme şekli", _secim("sekil", [(k, v["ad"]) for k, v in FIYAT["sekil"].items()], bas="duz"))
                  + _grup("Parkenin altındaki zemin", _secim("zemin", [("Şap / beton", "Şap / beton"), ("Seramik", "Seramik"), ("Eski parke", "Eski parke"), ("Bilmiyorum", "Bilmiyorum")])),
        "supurgelik": '<div id="fh-sup-uzun">' + _grup("Süpürgelik uzunluğu", _secim("supuz", [("metre", "Metresini biliyorum"), ("tahmin", "Bilmiyorum, tahmin edilsin")], bas="tahmin"), ad="supuz")
                      + '<div class="fh-k" data-alan="supm" id="fh-supm-k" hidden><label class="fh-l" for="fh-supm">Süpürgelik uzunluğu (metre)</label><div class="fh-giris"><input id="fh-supm" type="number" inputmode="decimal" min="0" step="any" placeholder="Örn. 42" autocomplete="off"><span class="fh-bir">m</span></div></div>'
                      + '<p class="fh-bilgi" id="fh-sup-tahmin"></p></div>'
                      + _grup("Süpürgelik türü", _secim("suptur", [("MDF", "MDF"), ("PVC", "PVC"), ("Ahşap", "Ahşap"), ("Karar vermedim", "Karar vermedim")])),
        "sokme": _grup("Şu an zeminde ne var?", _secim("mevcut", [("Laminat", "Laminat"), ("PVC / vinil", "PVC / vinil"), ("Halı", "Halı"), ("Masif ahşap", "Masif ahşap"), ("Diğer", "Diğer")])),
        "kapi": _adet("fh-kapi", "Kaç kapı?", ph="0"),
    }
    kartlar = "".join(
        '<div class="fh-hz-k"><label><input type="checkbox" name="hz" value="%s"><span class="fh-kutu">%s</span><span><b>%s</b><small>%s</small></span></label>%s</div>' % (
            k, TIK, H[k]["ad"], alt, ('<div class="fh-detay" data-detay="%s" hidden>%s</div>' % (k, detay[k])) if k in detay else "")
        for k, alt in HIZMET_SIRA)

    urun = [("Evet, ürün adreste", "Evet, ürün adreste"), ("Evet, ürün gelecek", "Evet, ürün gelecek"), ("Hayır, ama ben alacağım", "Hayır, ama ben alacağım"),
            ("Hayır, keşif sonrası alacağım", "Hayır, keşif sonrası alacağım"), ("getir", "Hayır, keşif sonrası sizin getirmenizi istiyorum")]

    html = """<section class="fh-hero">
  <div class="hero-badge">Laminat Parke</div>
  <h1>Fiyat <em>Hesapla</em></h1>
  <p>Ölçünüzü ve istediğiniz hizmetleri girin, size özel net fiyatı hemen görün. Teklifinizi tek dokunuşla WhatsApp'tan bize gönderin.</p>
</section>
<div class="fh-wrap">
<p class="fh-lead">Detaylı fiyat bilgisi için hizmet ve ürün seçiniz</p>
<form class="fh-form" id="fh" novalidate onsubmit="return false">

  <div class="fh-adim">
    <div class="fh-adim-b"><span class="fh-no">1</span><h2>Ölçüler</h2></div>
    <div class="fh-iki">
      <div class="fh-k" data-alan="alan"><label class="fh-l" for="fh-alan">Toplam alan</label><div class="fh-giris"><input id="fh-alan" type="number" inputmode="decimal" min="10" step="any" placeholder="Örn. 45" autocomplete="off"><span class="fh-bir">m²</span></div></div>
      %(oda)s
    </div>
    <div class="fh-ozel" id="fh-ozel" role="alert" hidden><b>201 m² ve üzeri size özel tekliflerimiz için lütfen bizimle iletişime geçin.</b>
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
    <div class="fh-iki fh-iki-gen">%(kat)s%(asansor)s</div>
  </div>

  <div class="fh-adim">
    <div class="fh-adim-b"><span class="fh-no" data-no>4</span><h2>Zaman</h2></div>
    <div class="fh-k">%(zaman)s<div class="fh-giris fh-tarih" id="fh-tarih-k" hidden><input id="fh-tarih" type="date" aria-label="Tarih"></div></div>
  </div>

  <div class="fh-adim">
    <div class="fh-adim-b"><span class="fh-no" data-no>5</span><h2>Sizin Bir Fiyat Teklifiniz Var mı?</h2></div>
    <div class="fh-k"><label class="fh-l" for="fh-teklif">Teklif ettiğiniz tutar <span class="fh-ops">(isteğe bağlı)</span></label><div class="fh-giris"><input id="fh-teklif" type="number" inputmode="numeric" min="0" step="1" placeholder="Örn. 15000" autocomplete="off"><span class="fh-bir">₺</span></div></div>
  </div>

  <div class="fh-adim">
    <div class="fh-adim-b"><span class="fh-no" data-no>6</span><h2>Size Nasıl Hitap Edelim?</h2></div>
    <div class="fh-k" data-alan="ad"><label class="fh-l" for="fh-ad">Ad soyad</label><div class="fh-giris"><input id="fh-ad" type="text" autocomplete="name" placeholder="Adınız ve soyadınız"></div></div>
    <div class="fh-k"><label class="fh-l" for="fh-not">Not <span class="fh-ops">(isteğe bağlı)</span></label><textarea id="fh-not" rows="3" placeholder="Eklemek istediğiniz bir şey varsa yazın"></textarea></div>
    <label class="fh-renk"><input type="checkbox" id="fh-renk"><span class="fh-kutu">%(tik)s</span><span><b>Ücretsiz renk denemesi istiyorum</b><small>Odanızın fotoğrafını gönderin, farklı parke renklerinin odanızda nasıl duracağını sizin için ücretsiz hazırlayalım.</small></span></label>
  </div>
</form>

<aside class="fh-ozet" id="fh-ozet" aria-live="polite">
  <div class="fh-ozet-b">Teklif Özeti</div>
  <div id="fh-satirlar"><p class="fh-bos">Fiyatı görmek için toplam alanı girip hizmet seçin.</p></div>
  <div class="fh-ara" id="fh-ara" hidden><span>Ara toplam</span><span id="fh-ara-t"></span></div>
  <p class="fh-min" id="fh-min" hidden>Minimum iş bedeli uygulandı.</p>
  <div class="fh-toplam"><span>Toplam</span><b id="fh-toplam">0 ₺</b></div>
  <div class="fh-ara" id="fh-teklif-s" hidden><span>Sizin teklifiniz</span><span id="fh-teklif-t"></span></div>
  <ul class="fh-notlar" id="fh-notlar"></ul>
  <a href="https://wa.me/%(wa)s" class="fh-gonder" id="fh-gonder" target="_blank" rel="noopener">%(ikon_wa)s Teklifi WhatsApp'tan Gönder</a>
  <p class="fh-hata-ozet" id="fh-hata-ozet" hidden>Lütfen işaretli alanları doldurun.</p>
  <p class="fh-alt">Keşif ve teklif ücretsizdir. Zemin düzeltme (şap, tesviye) hizmetimiz yoktur; zeminin parkeye uygunluğunu keşif sonunda size bildiriyoruz.</p>
</aside>

<div class="fh-bar" id="fh-bar"><div class="fh-bar-t"><span>Toplam</span><b id="fh-bar-t">0 ₺</b></div><a href="#fh-ozet" class="fh-bar-git">Özet ve Gönder<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M12 5v14M5 12l7 7 7-7"/></svg></a></div>
<div class="fh-linkler" role="navigation" aria-label="Laminat parke sayfaları">%(linkler)s</div>
</div>""" % dict(
        oda=_adet("fh-oda", "Oda / bölüm sayısı", ph="0"),
        kartlar=kartlar,
        urun=_secim("urun", urun, sinif="dikey"),
        mekan=_grup("Mekân türü", _secim("mekan", [("Ev / daire", "Ev / daire"), ("Villa", "Villa"), ("İşyeri / ofis", "İşyeri / ofis"), ("Otel / pansiyon", "Otel / pansiyon")])),
        esya=_grup("Eşya durumu", _secim("esya", [("bos", "Odalar boş"), ("bosaltirim", "Eşyalı, ben boşaltırım"), ("tasima", "Eşyalı, siz taşıyın")]), ad="esya"),
        kat=_grup("Kat", _secim("kat", [(k, v["ad"]) for k, v in FIYAT["kat"].items()]), ad="kat"),
        asansor=_grup("Asansör", _secim("asansor", [("var", "Var"), ("yok", "Yok")]), ad="asansor"),
        zaman=_secim("zaman", [("Esnek", "Esnek"), ("Bu hafta", "Bu hafta"), ("Bu ay", "Bu ay"), ("tarih", "Belirli bir tarih")]),
        tik=TIK, wa=wa_no, ikon_wa=ikon_wa, linkler=parke_linkleri, tel=tel, telg=tel_gorunen, ikon_tel=ikon_tel,
        ozel_wa=quote('Merhaba, 200 m²\'nin üzerinde bir alan için laminat parke teklifi almak istiyorum.'))
    return html + "<style>%s</style>" % CSS + JS.replace("__C__", json.dumps(FIYAT, ensure_ascii=False)).replace("__WA__", wa_no)


CSS = """
[hidden]{display:none !important}
.fh-hero{padding:30px 5% 6px;text-align:center;background:radial-gradient(110% 100% at 50% 0%,#FFF1DC 0%,#F8FAFC 72%)}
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
.fh-hz-k>label,.fh-renk{position:relative;display:flex;gap:12px;align-items:flex-start;padding:14px;cursor:pointer;-webkit-tap-highlight-color:transparent}
.fh-hz-k>label input,.fh-renk input{position:absolute;opacity:0;width:1px;height:1px;pointer-events:none}
.fh-kutu{width:24px;height:24px;margin-top:1px;border-radius:7px;border:2px solid #94A3B8;background:#fff;flex:none;display:grid;place-items:center;transition:background .15s,border-color .15s}
.fh-kutu svg{width:15px;height:15px;stroke:#fff;opacity:0;transition:opacity .15s}
input:checked+.fh-kutu{background:#D97706;border-color:#D97706}
input:checked+.fh-kutu svg{opacity:1}
input:focus-visible+.fh-kutu{outline:3px solid rgba(217,119,6,.45);outline-offset:2px}
.fh-hz-k b,.fh-renk b{display:block;font:800 1.08rem/1.15 var(--fd);color:#0F1E3C;letter-spacing:.01em}
.fh-hz-k small,.fh-renk small{display:block;margin-top:3px;font-size:.78rem;line-height:1.4;color:#64748B}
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
.fh-ozet{scroll-margin-top:70px;background:#0F1E3C;color:#fff;border-radius:18px;padding:22px 20px;box-shadow:0 20px 50px rgba(15,30,60,.25);min-width:0}
.fh-ozet-b{font:800 1.4rem/1 var(--fd);letter-spacing:.02em;margin-bottom:10px;color:#fff}
.fh-bos{margin:6px 0 4px;font-size:.88rem;line-height:1.5;color:rgba(255,255,255,.65)}
.fh-satir{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;padding:10px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:.9rem;line-height:1.35}
.fh-satir small{display:block;margin-top:2px;font-size:.76rem;color:rgba(255,255,255,.55)}
.fh-satir>span:last-child{flex:none;font-weight:700;white-space:nowrap}
.fh-ara{display:flex;justify-content:space-between;padding:10px 0 0;font-size:.86rem;color:rgba(255,255,255,.7)}
.fh-min{margin:6px 0 0;font-size:.8rem;color:#FCD34D}
.fh-toplam{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin-top:14px;padding-top:12px;border-top:1px solid rgba(255,255,255,.18)}
.fh-toplam span{font:700 .78rem/1 'Inter',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:rgba(255,255,255,.7)}
.fh-toplam b{font:800 2.5rem/1 var(--fd);color:#FCD34D;letter-spacing:-.01em}
.fh-notlar{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:6px}
.fh-notlar li{position:relative;padding-left:14px;font-size:.78rem;line-height:1.5;color:rgba(255,255,255,.72)}
.fh-notlar li::before{content:'';position:absolute;left:0;top:.6em;width:6px;height:6px;border-radius:50%;background:#D97706}
.fh-gonder{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;min-height:58px;margin-top:18px;padding:0 14px;border-radius:12px;background:linear-gradient(135deg,#25D366,#16A34A);color:#fff !important;font:800 1.12rem/1.1 var(--fd);letter-spacing:.05em;text-transform:uppercase;text-align:center;box-shadow:0 12px 28px rgba(22,163,74,.35);transition:transform .2s,filter .2s}
.fh-gonder:hover{transform:translateY(-2px);filter:brightness(1.06)}
.fh-gonder svg{flex:none;width:22px;height:22px}
.fh-hata-ozet{margin:10px 0 0;font-size:.82rem;font-weight:600;color:#FCA5A5;text-align:center}
.fh-alt{margin:14px 0 0;font-size:.74rem;line-height:1.55;color:rgba(255,255,255,.5)}
.fh-linkler{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}
.fh-linkler a{display:inline-flex;align-items:center;min-height:38px;padding:0 13px;border-radius:100px;border:1px solid #E2E8F0;background:#fff;font-size:.8rem;font-weight:600;color:#475569}
.fh-linkler a:hover{border-color:#D97706;color:#B45309}
.float-btns{display:none !important}
.fh-bar{display:flex;align-items:center;justify-content:space-between;gap:12px;position:fixed;left:0;right:0;bottom:0;z-index:900;padding:9px max(12px,calc((100% - 760px)/2 + 5%)) calc(9px + env(safe-area-inset-bottom,0px)) max(16px,calc((100% - 760px)/2 + 5%));background:linear-gradient(90deg,rgba(15,30,60,.98),rgba(26,48,96,.98));border-top:2px solid #F59E0B;transition:transform .35s cubic-bezier(.16,1,.3,1),opacity .3s}
.fh-bar.gizli{transform:translateY(110%);opacity:0;pointer-events:none}
.fh-bar-t{display:flex;flex-direction:column;gap:3px}
.fh-bar-t span{font:700 .62rem/1 'Inter',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:rgba(255,255,255,.65)}
.fh-bar-t b{font:800 1.75rem/1 var(--fd);color:#FCD34D;letter-spacing:-.01em}
.fh-bar-git{display:inline-flex;align-items:center;gap:8px;min-height:46px;padding:0 16px;border-radius:10px;background:#25D366;color:#06301A !important;font:700 .9rem/1 'Inter',system-ui,sans-serif;white-space:nowrap}
.fh-bar-git svg{width:16px;height:16px}
body{padding-bottom:calc(72px + env(safe-area-inset-bottom,0px))}
.gt-cerez{bottom:calc(78px + env(safe-area-inset-bottom,0px)) !important}
@media print{.fh-ozet,.fh-form,.fh-bar{display:none !important}}
"""

JS = """<script>(function(){
var C=__C__,WA='__WA__',f=document.getElementById('fh');if(!f)return;
function q(s,r){return (r||document).querySelector(s)}function qa(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))}
var NF=new Intl.NumberFormat('tr-TR',{maximumFractionDigits:0}),NF1=new Intl.NumberFormat('tr-TR',{maximumFractionDigits:1});
function tl(x){return NF.format(Math.round(x))+' \\u20BA'}
function sayi(el){if(!el)return 0;var v=parseFloat(String(el.value).replace(/\\s/g,'').replace(',','.'));return isFinite(v)&&v>0?v:0}
function tam(el){var v=parseInt(el&&el.value,10);return isFinite(v)&&v>0?v:0}
function sec(n){var r=q('input[name="'+n+'"]:checked',f);return r?r.value:''}
function secAd(n){var r=q('input[name="'+n+'"]:checked',f);return r?r.nextElementSibling.textContent:''}
function hz(k){var c=q('input[name="hz"][value="'+k+'"]',f);return !!(c&&c.checked)}
function miktar(x,b){return NF1.format(x)+' '+b}
var alan=q('#fh-alan'),oda=q('#fh-oda'),kapi=q('#fh-kapi'),supm=q('#fh-supm');

function alanHam(){return sayi(alan)}
function alanDurum(){var a=alanHam();return !a?'bos':a<10?'az':a>200?'cok':'ok'}
function alanGecerli(){return alanDurum()==='ok'?alanHam():0}
function supTahmin(A,N,K){if(!A)return 0;N=Math.max(1,N||1);var c=N*4*Math.sqrt(A/N)-(K||N)*0.9;return Math.max(1,Math.ceil(c))}

function hesap(){
  var A=alanGecerli(),N=tam(oda),H=C.hizmet,s={kalem:[],not:[],A:A,N:N};
  var mon=hz('montaj'),sup=hz('supurgelik'),kombi=mon&&sup,sk=C.sekil[sec('sekil')||'duz'];
  function ekle(ad,mik,birim,fiyat,alt){if(mik>0)s.kalem.push({ad:ad,mik:mik,birim:birim,tutar:Math.round(mik*fiyat),alt:alt||''})}
  var alanGerek=false;
  if(kombi){alanGerek=true;ekle(H.kombi.ad,A,'m\\u00B2',H.kombi.fiyat*sk.carpan,'D\\u00F6\\u015Feme: '+sk.ad)}
  else{
    if(mon){alanGerek=true;ekle(H.montaj.ad,A,'m\\u00B2',H.montaj.fiyat*sk.carpan,'D\\u00F6\\u015Feme: '+sk.ad)}
    if(sup){var m=0,alt='';if(sec('supuz')==='metre'){m=sayi(supm)}else{m=supTahmin(A,N,hz('kapi')?tam(kapi):0);alt='Tahmini uzunluk';if(!A)alanGerek=true}
      s.supM=m;s.supTahmin=sec('supuz')!=='metre';ekle(H.supurgelik.ad,m,'m',H.supurgelik.fiyat,alt)}
  }
  if(hz('silte')){alanGerek=true;ekle(H.silte.ad,A,'m\\u00B2',H.silte.fiyat)}
  if(hz('sokme')){alanGerek=true;ekle(H.sokme.ad,A,'m\\u00B2',H.sokme.fiyat,sec('mevcut')?'Mevcut: '+sec('mevcut'):'')}
  if(hz('atik')){alanGerek=true;ekle(H.atik.ad,A,'m\\u00B2',H.atik.fiyat)}
  if(hz('kapi'))ekle(H.kapi.ad,tam(kapi),'adet',H.kapi.fiyat);
  if(sec('esya')==='tasima'){alanGerek=true;var kat=C.kat[sec('kat')],kc=kat?kat.carpan:1;
    if(sec('asansor')==='var'&&C.asansor_varsa_kat_carpani_yok)kc=1;
    ekle('E\\u015Fya ta\\u015F\\u0131ma',A,'m\\u00B2',C.esya_m2*kc,[kat?kat.ad:'',sec('asansor')?'asans\\u00F6r '+(sec('asansor')==='var'?'var':'yok'):''].filter(Boolean).join(', '))}
  s.alanGerek=alanGerek;
  s.ara=s.kalem.reduce(function(t,k){return t+k.tutar},0);
  s.min=s.kalem.length>0&&s.ara<C.minimum;
  s.toplam=s.kalem.length?Math.max(s.ara,C.minimum):0;
  if(sec('urun')==='getir'&&(mon||sup||hz('silte')))s.not.push('\\u00DCr\\u00FCn bedeli, ke\\u015Fifte birlikte se\\u00E7ece\\u011Fimiz modele g\\u00F6re ayr\\u0131ca bildirilir.');
  if(s.supTahmin&&s.supM)s.not.push('S\\u00FCp\\u00FCrgelik uzunlu\\u011Fu alan ve oda say\\u0131s\\u0131ndan tahmin edildi.');
  if(s.kalem.length)s.not.push('Fiyat girdi\\u011Finiz bilgilere g\\u00F6re hesapland\\u0131; \\u00F6l\\u00E7\\u00FCler \\u00FCcretsiz ke\\u015Fifte do\\u011Frulan\\u0131r.');
  return s;
}

function kilit(){var cok=alanDurum()==='cok';q('#fh-ozel').hidden=!cok;
  qa('.fh-adim',f).slice(1).concat([q('#fh-ozet'),q('#fh-bar')]).forEach(function(el){el.classList.toggle('fh-kilit',cok);if(cok)el.setAttribute('inert','');else el.removeAttribute('inert')});
  var u=q('.fh-uyari-alan');if(u&&alanDurum()!=='az')u.remove();return cok}
function azUyar(){var ak=q('[data-alan="alan"]');if(alanDurum()==='az'&&!q('.fh-uyari-alan',ak)&&!ak.classList.contains('hata')){var p=document.createElement('p');p.className='fh-uyari-alan';p.textContent='Minimum 10 m\\u00B2 girmelisiniz.';ak.appendChild(p)}}
function goster(){kilit();
  var mon=hz('montaj'),sup=hz('supurgelik');
  qa('[data-detay]',f).forEach(function(d){d.hidden=!hz(d.getAttribute('data-detay'))});
  q('#fh-sup-uzun').hidden=mon&&sup;
  q('#fh-supm-k').hidden=sec('supuz')!=='metre';
  var ur=mon||sup||hz('silte');q('#fh-urun-adim').hidden=!ur;
  qa('[data-no]',f).forEach(function(n,i){n.textContent=(ur?4:3)+i});
  q('#fh-tarih-k').hidden=sec('zaman')!=='tarih';
}

function ciz(){
  goster();var s=hesap(),h='';
  s.kalem.forEach(function(k){h+='<div class="fh-satir"><span>'+k.ad+'<small>'+miktar(k.mik,k.birim)+(k.alt?' \\u00B7 '+k.alt:'')+'</small></span><span>'+tl(k.tutar)+'</span></div>'});
  if(!h&&alanDurum()==='az')h='<p class="fh-bos">Fiyat i\\u00E7in en az 10 m\\u00B2 girin.</p>';
  if(!h){var bos=!q('input[name="hz"]:checked',f)?'Fiyat\\u0131 g\\u00F6rmek i\\u00E7in toplam alan\\u0131 girip hizmet se\\u00E7in.':(s.alanGerek&&!s.A?'Fiyat\\u0131 g\\u00F6rmek i\\u00E7in toplam alan\\u0131 girin.':'Fiyat\\u0131 g\\u00F6rmek i\\u00E7in se\\u00E7ti\\u011Finiz hizmetin miktar\\u0131n\\u0131 girin.');h='<p class="fh-bos">'+bos+'</p>'}
  else if(s.alanGerek&&!s.A)h+='<p class="fh-bos">Metrekareye ba\\u011Fl\\u0131 kalemler i\\u00E7in toplam alan\\u0131 girin.</p>';
  q('#fh-satirlar').innerHTML=h;
  q('#fh-ara').hidden=!s.min;q('#fh-ara-t').textContent=tl(s.ara);q('#fh-min').hidden=!s.min;
  q('#fh-toplam').textContent=tl(s.toplam);q('#fh-bar-t').textContent=tl(s.toplam);
  var tk=tam(q('#fh-teklif'));q('#fh-teklif-s').hidden=!tk;q('#fh-teklif-t').textContent=tl(tk);
  q('#fh-notlar').innerHTML=s.not.map(function(n){return '<li>'+n+'</li>'}).join('');
  var t=q('#fh-sup-tahmin');t.textContent=(hz('supurgelik')&&!hz('montaj')&&sec('supuz')!=='metre')?(s.supM?'Tahmini s\\u00FCp\\u00FCrgelik uzunlu\\u011Fu: yakla\\u015F\\u0131k '+s.supM+' m':'Tahmin i\\u00E7in toplam alan\\u0131 ve oda say\\u0131s\\u0131n\\u0131 girin.'):'';
}

function hataTemizle(){qa('.hata',f).forEach(function(x){x.classList.remove('hata')});qa('.fh-hata',f).forEach(function(x){x.remove()});q('#fh-hata-ozet').hidden=true}
function denetle(){
  hataTemizle();var s=hesap(),E=[];
  function hata(ad,msg){var k=q('[data-alan="'+ad+'"]',f);if(!k)return;k.classList.add('hata');var p=document.createElement('p');p.className='fh-hata';p.textContent=msg;k.appendChild(p);E.push(k)}
  if(!q('input[name="hz"]:checked',f))hata('hz','En az bir hizmet se\\u00E7in.');
  if(alanDurum()==='az')hata('alan','Minimum 10 m\\u00B2 girmelisiniz.');else if(s.alanGerek&&!s.A)hata('alan','Toplam alan\\u0131 girin.');
  if(hz('supurgelik')&&!hz('montaj')){if(sec('supuz')==='metre'&&!sayi(supm))hata('supm','S\\u00FCp\\u00FCrgelik uzunlu\\u011Funu girin.');if(sec('supuz')!=='metre'&&!tam(oda))hata('fh-oda','Tahmin i\\u00E7in oda say\\u0131s\\u0131n\\u0131 girin.')}
  if(hz('kapi')&&!tam(kapi))hata('fh-kapi','Kap\\u0131 say\\u0131s\\u0131n\\u0131 girin.');
  if(!q('#fh-urun-adim').hidden&&!sec('urun'))hata('urun','Bir se\\u00E7enek i\\u015Faretleyin.');
  if(!sec('esya'))hata('esya','E\\u015Fya durumunu se\\u00E7in.');
  if(sec('esya')==='tasima'){if(!sec('kat'))hata('kat','Kat\\u0131 se\\u00E7in.');if(!sec('asansor'))hata('asansor','Se\\u00E7in.')}
  if(!q('#fh-ad').value.trim())hata('ad','Ad\\u0131n\\u0131z\\u0131 yaz\\u0131n.');
  return E;
}

function mesaj(){
  var s=hesap(),L=['Merhaba, laminat parke fiyat hesaplama sayfas\\u0131ndan teklif g\\u00F6nderiyorum.',''];
  L.push('*Ad soyad:* '+q('#fh-ad').value.trim());
  L.push('*Toplam alan:* '+(s.A?NF1.format(s.A)+' m\\u00B2':'-')+(s.N?' \\u00B7 '+s.N+' oda/b\\u00F6l\\u00FCm':''));
  L.push('','*Hizmetler:*');
  s.kalem.forEach(function(k){L.push('\\u2022 '+k.ad+(k.alt?' ('+k.alt+')':'')+': '+miktar(k.mik,k.birim)+' \\u2192 '+tl(k.tutar))});
  if(s.min)L.push('Ara toplam '+tl(s.ara)+', minimum i\\u015F bedeli uyguland\\u0131.');
  L.push('*Toplam: '+tl(s.toplam)+'*');
  var tk=tam(q('#fh-teklif'));if(tk)L.push('*Benim teklifim: '+tl(tk)+'*');
  L.push('');
  var d=[];
  if(hz('montaj')&&sec('zemin'))d.push('Alttaki zemin: '+sec('zemin'));
  if(hz('supurgelik')&&sec('suptur'))d.push('S\\u00FCp\\u00FCrgelik t\\u00FCr\\u00FC: '+sec('suptur'));
  if(!q('#fh-urun-adim').hidden&&sec('urun'))d.push('\\u00DCr\\u00FCn: '+secAd('urun'));
  if(sec('mekan'))d.push('Mek\\u00E2n: '+sec('mekan'));
  if(sec('esya'))d.push('E\\u015Fya: '+secAd('esya'));
  if(sec('kat')||sec('asansor'))d.push('Eri\\u015Fim: '+[secAd('kat'),sec('asansor')?'asans\\u00F6r '+sec('asansor'):''].filter(Boolean).join(', '));
  var z=sec('zaman');if(z)d.push('Zaman: '+(z==='tarih'?(q('#fh-tarih').value?q('#fh-tarih').value.split('-').reverse().join('.'):'Belirli bir tarih'):z));
  var n=q('#fh-not').value.trim();if(n)d.push('Not: '+n);
  L=L.concat(d);
  if(q('#fh-renk').checked)L.push('','\\u00DCcretsiz renk denemesi istiyorum, oda foto\\u011Fraflar\\u0131n\\u0131 bu mesaj\\u0131n ard\\u0131ndan g\\u00F6nderiyorum.');
  return L.join('\\n');
}

function ozetGizle(){if(!q('.hata',f))q('#fh-hata-ozet').hidden=true}
f.addEventListener('input',function(e){var k=e.target.closest('.fh-k.hata,.fh-adim.hata');if(k){k.classList.remove('hata');var p=q('.fh-hata',k);if(p)p.remove()}ozetGizle();ciz()});
f.addEventListener('change',function(e){var k=e.target.closest('.hata');if(k){k.classList.remove('hata');var p=q('.fh-hata',k);if(p)p.remove()}ozetGizle();ciz()});
f.addEventListener('click',function(e){var b=e.target.closest('[data-adim]');if(!b)return;var i=b.parentNode.querySelector('input'),v=(parseInt(i.value,10)||0)+parseInt(b.getAttribute('data-adim'),10);i.value=Math.max(0,Math.min(99,v));i.dispatchEvent(new Event('input',{bubbles:true}))});
alan.addEventListener('blur',azUyar);alan.addEventListener('change',azUyar);
var tr=q('#fh-tarih');if(tr){var g=new Date();tr.min=g.getFullYear()+'-'+('0'+(g.getMonth()+1)).slice(-2)+'-'+('0'+g.getDate()).slice(-2)}
q('#fh-gonder').addEventListener('click',function(e){var E=denetle();
  if(E.length){e.preventDefault();e.stopImmediatePropagation();q('#fh-hata-ozet').hidden=false;E[0].scrollIntoView({behavior:'smooth',block:'center'});var i=q('input:not([type=radio]):not([type=checkbox]),textarea',E[0]);if(i)setTimeout(function(){i.focus({preventScroll:true})},350);return}
  this.href='https://wa.me/'+WA+'?text='+encodeURIComponent(mesaj());},true);
ciz();
var oz=q('#fh-ozet'),bar=q('#fh-bar');
if(window.IntersectionObserver)new IntersectionObserver(function(en){bar.classList.toggle('gizli',en[0].isIntersecting)},{threshold:0.15}).observe(oz);
bar.querySelector('a').addEventListener('click',function(e){e.preventDefault();oz.scrollIntoView({behavior:'smooth',block:'start'})});
})();</script>"""
