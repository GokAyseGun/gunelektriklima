# -*- coding: utf-8 -*-
"""Fiyat Hesapla sayfası: Yamuk Alan Hesaplama (oda çizim ve alan aracı).

Hazır şekiller (dikdörtgen, L, yamuk, serbest dörtgen) ve serbest çizim (köşe sürükleme, 90° yapışma,
duvar uzunluğu yazma). Birden fazla oda; sonuç window.FHC.aktar(...) ile hesaplayıcıya aktarılır.
Dış kütüphane yok: SVG + Pointer Events.
"""

LAUNCHER = """<button type="button" class="ya-ac" id="ya-ac"><span class="ya-ac-ik" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 18L7 5l13 3-3 12z"/><circle cx="4" cy="18" r="1.4" fill="currentColor"/><circle cx="7" cy="5" r="1.4" fill="currentColor"/><circle cx="20" cy="8" r="1.4" fill="currentColor"/><circle cx="17" cy="20" r="1.4" fill="currentColor"/></svg></span><span class="ya-ac-m"><b>Yamuk Alan Hesaplama</b><small id="ya-ac-alt">Odanız düzgün değil mi? Çizerek hesaplayın.</small></span><svg class="ya-ac-ok" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></button>"""

MODAL = """<div class="ya" id="ya" hidden role="dialog" aria-modal="true" aria-labelledby="ya-bas">
 <div class="ya-kutu">
  <div class="ya-ust"><div><h2 id="ya-bas">Yamuk Alan Hesaplama</h2><p>Her odayı ayrı ekleyin, sonunda toplamı forma aktarın.</p></div><button type="button" class="ya-kapat" id="ya-kapat" aria-label="Kapat">✕</button></div>
  <div class="ya-odalar" id="ya-odalar"></div>
  <div class="ya-govde">
   <div class="ya-oda-ust"><label class="ya-ad"><span>Oda adı</span><input id="ya-ad" list="ya-adlar" autocomplete="off" maxlength="30"></label><button type="button" class="ya-sil" id="ya-sil">Odayı sil</button></div>
   <datalist id="ya-adlar"><option value="Salon"><option value="Yatak Odası"><option value="Çocuk Odası"><option value="Koridor"><option value="Antre"><option value="Mutfak"><option value="Çalışma Odası"><option value="Misafir Odası"></datalist>
   <div class="ya-mod" role="tablist"><button type="button" role="tab" data-mod="hazir">Hazır şekil</button><button type="button" role="tab" data-mod="ciz">Kendin çiz</button></div>
   <div id="ya-hazir">
    <div class="ya-sekiller" id="ya-sekiller"></div>
    <div class="ya-olcu" id="ya-olcu"></div>
   </div>
   <div id="ya-ciz-ar" class="ya-arac" hidden>
    <div class="ya-duvar"><span>Duvar sayısı</span><button type="button" data-duvar="-1" aria-label="Azalt">−</button><b id="ya-duvar-n">4</b><button type="button" data-duvar="1" aria-label="Artır">+</button></div>
    <button type="button" class="ya-tus" id="ya-yap" aria-pressed="true">90° yapışma: Açık</button>
    <button type="button" class="ya-tus" id="ya-geri">Geri al</button>
    <button type="button" class="ya-tus" id="ya-sigdir">Sığdır</button>
   </div>
   <div class="ya-tuval" id="ya-tuval"><svg id="ya-svg" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Oda çizimi"></svg>
    <div class="ya-pop" id="ya-pop" hidden><label>Duvar uzunluğu<span class="ya-pop-g"><input id="ya-pop-u" type="number" inputmode="decimal" step="any" min="0.1"><em>m</em></span></label><button type="button" class="ya-pop-ok" id="ya-pop-ok">Uygula</button><div class="ya-pop-alt"><button type="button" id="ya-pop-bol">Duvarı ikiye böl</button><button type="button" id="ya-pop-sil">Duvarı kaldır</button></div></div>
   </div>
   <p class="ya-ipucu" id="ya-ipucu"></p>
   <div class="ya-hazir-duz" id="ya-duzenle-k"><button type="button" class="ya-tus" id="ya-duzenle">Bu şekli çizimde düzenle</button></div>
   <div class="ya-oda-alt">
    <div><span>Alan</span><b id="ya-o-alan">0</b></div>
    <div><span>Çevre</span><b id="ya-o-cevre">0</b></div>
    <div class="ya-kapi"><span>Kapı</span><span class="ya-kapi-s"><button type="button" data-kapi="-1" aria-label="Azalt">−</button><b id="ya-o-kapi">1</b><button type="button" data-kapi="1" aria-label="Artır">+</button></span></div>
   </div>
  </div>
  <div class="ya-alt"><div class="ya-top"><span id="ya-top-l">Toplam</span><b id="ya-top">0 m²</b></div><button type="button" class="ya-aktar" id="ya-aktar">Forma aktar</button></div>
 </div>
</div>"""

CSS = r"""
.ya-ac{display:flex;align-items:center;gap:12px;width:100%;padding:12px 14px;border:1.5px dashed #E0B97A;border-radius:12px;background:#FFF9F0;color:#0F1E3C;text-align:left;cursor:pointer;font:inherit;-webkit-tap-highlight-color:transparent;transition:border-color .2s,background .2s}
.ya-ac:hover{border-color:#D97706;background:#FFF4E2}
.ya-ac-ik{flex:none;width:40px;height:40px;border-radius:10px;display:grid;place-items:center;background:#D97706;color:#fff}
.ya-ac-ik svg{width:24px;height:24px}
.ya-ac-m{flex:1;min-width:0}
.ya-ac-m b{display:block;font:800 1.08rem/1.15 var(--fd);color:#0F1E3C}
.ya-ac-m small{display:block;margin-top:2px;font-size:.78rem;color:#64748B;line-height:1.4}
.ya-ac.dolu small{color:#15803D;font-weight:600}
.ya-ac-ok{flex:none;width:18px;height:18px;color:#B45309}
.ya{position:fixed;inset:0;z-index:2000;display:flex;align-items:flex-end;justify-content:center;background:rgba(15,30,60,.45);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px)}
@media(min-width:768px){.ya{align-items:center;padding:20px}}
.ya[hidden]{display:none !important}
.ya-kutu{width:100%;max-width:820px;height:100%;max-height:100%;display:flex;flex-direction:column;background:#F8FAFC;overflow:hidden;font-family:'Inter',system-ui,sans-serif;color:#0F1E3C}
@media(min-width:768px){.ya-kutu{height:auto;max-height:94vh;border-radius:20px;box-shadow:0 30px 80px rgba(15,30,60,.35)}}
.ya-ust{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;padding:14px 16px 10px;background:#fff;border-bottom:1px solid #E2E8F0}
.ya-ust h2{margin:0;font:800 1.4rem/1.1 var(--fd);color:#0F1E3C}
.ya-ust p{margin:3px 0 0;font-size:.78rem;color:#64748B}
.ya-kapat{flex:none;width:40px;height:40px;border-radius:10px;border:1px solid #E2E8F0;background:#fff;font-size:1.1rem;cursor:pointer;color:#334155}
.ya-odalar{display:flex;gap:8px;padding:10px 16px;overflow-x:auto;background:#fff;border-bottom:1px solid #E2E8F0;scrollbar-width:none}
.ya-odalar::-webkit-scrollbar{display:none}
.ya-odalar button{flex:none;display:flex;flex-direction:column;align-items:flex-start;gap:2px;min-height:44px;padding:6px 12px;border-radius:10px;border:1.5px solid #CBD5E1;background:#fff;font:600 .82rem 'Inter',system-ui,sans-serif;color:#334155;cursor:pointer;text-align:left}
.ya-odalar button small{font-size:.7rem;font-weight:500;color:#64748B}
.ya-odalar button.on{border-color:#D97706;background:#FFF8EE;color:#0F1E3C;box-shadow:0 0 0 3px rgba(217,119,6,.14)}
.ya-odalar .ya-ekle{justify-content:center;align-items:center;border-style:dashed;color:#B45309;font-weight:700}
.ya-govde{flex:1;overflow-y:auto;padding:12px 16px 14px;display:grid;gap:12px;align-content:start;-webkit-overflow-scrolling:touch}
.ya-oda-ust{display:flex;gap:10px;align-items:flex-end}
.ya-ad{flex:1;display:grid;gap:5px;font-size:.76rem;font-weight:700;color:#334155}
.ya-ad input{height:44px;border:1.5px solid #CBD5E1;border-radius:10px;padding:0 12px;font:600 1rem 'Inter',system-ui,sans-serif;color:#0F1E3C;background:#fff;outline:0}
.ya-ad input:focus{border-color:#D97706;box-shadow:0 0 0 4px rgba(217,119,6,.15)}
.ya-sil{height:44px;padding:0 12px;border-radius:10px;border:1px solid #FECACA;background:#fff;color:#B91C1C;font:600 .8rem 'Inter',system-ui,sans-serif;cursor:pointer}
.ya-mod{display:grid;grid-template-columns:1fr 1fr;gap:4px;padding:4px;border-radius:12px;background:#E2E8F0}
.ya-mod button{min-height:42px;border:0;border-radius:9px;background:transparent;font:700 .9rem 'Inter',system-ui,sans-serif;color:#475569;cursor:pointer}
.ya-mod button.on{background:#fff;color:#0F1E3C;box-shadow:0 2px 6px rgba(15,30,60,.12)}
.ya-sekiller{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.ya-sekiller button{display:grid;justify-items:center;gap:4px;padding:8px 4px;border-radius:12px;border:1.5px solid #CBD5E1;background:#fff;cursor:pointer;font:600 .74rem 'Inter',system-ui,sans-serif;color:#334155}
.ya-sekiller svg{width:44px;height:34px}
.ya-sekiller button.on{border-color:#D97706;background:#FFF8EE;color:#0F1E3C;box-shadow:0 0 0 3px rgba(217,119,6,.14)}
.ya-olcu{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:10px}
.ya-olcu label{display:grid;gap:5px;font-size:.74rem;font-weight:700;color:#334155}
.ya-olcu .ya-g{display:flex;align-items:center;height:46px;border:1.5px solid #CBD5E1;border-radius:10px;background:#fff;overflow:hidden}
.ya-olcu .ya-g:focus-within{border-color:#D97706;box-shadow:0 0 0 4px rgba(217,119,6,.15)}
.ya-olcu input{flex:1;min-width:0;height:100%;border:0;background:transparent;padding:0 10px;font:700 1.02rem 'Inter',system-ui,sans-serif;color:#0F1E3C;outline:0;-moz-appearance:textfield}
.ya-olcu input::-webkit-outer-spin-button,.ya-olcu input::-webkit-inner-spin-button,.ya-pop input::-webkit-outer-spin-button,.ya-pop input::-webkit-inner-spin-button{-webkit-appearance:none;margin:0}
.ya-olcu em{font-style:normal;padding:0 10px 0 2px;color:#64748B;font-weight:700;font-size:.85rem}
.ya-olcu .ya-harf{display:inline-grid;place-items:center;width:18px;height:18px;margin-right:5px;border-radius:5px;background:#0F1E3C;color:#fff;font-size:.66rem;vertical-align:-3px}
.ya-arac{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.ya-duvar{display:flex;align-items:center;gap:2px;height:42px;padding:0 4px 0 12px;border-radius:10px;border:1.5px solid #CBD5E1;background:#fff;font-size:.8rem;font-weight:700;color:#334155}
.ya-duvar span{margin-right:6px}
.ya-duvar button{width:34px;height:34px;border:0;border-radius:8px;background:#F1F5F9;font-size:1.2rem;cursor:pointer;color:#0F1E3C}
.ya-duvar b{min-width:26px;text-align:center;font-size:1rem}
.ya-tus{min-height:42px;padding:0 12px;border-radius:10px;border:1.5px solid #CBD5E1;background:#fff;font:600 .8rem 'Inter',system-ui,sans-serif;color:#334155;cursor:pointer}
.ya-tus[aria-pressed="true"]{border-color:#D97706;background:#FFF8EE;color:#92400E}
.ya-tus:disabled{opacity:.45;cursor:default}
.ya-tuval{position:relative;height:min(52vh,420px);min-height:260px;border-radius:14px;border:1px solid #E2E8F0;background:#fff;overflow:hidden}
.ya-tuval svg{display:block;width:100%;height:100%;touch-action:none;user-select:none;-webkit-user-select:none}
.ya-tuval .ya-k{cursor:grab}
.ya-tuval .ya-k:active{cursor:grabbing}
.ya-tuval .ya-e{cursor:pointer}
.ya-pop{position:absolute;z-index:3;width:220px;padding:12px;border-radius:12px;background:#fff;border:1px solid #E2E8F0;box-shadow:0 14px 34px rgba(15,30,60,.22);display:grid;gap:8px}
.ya-pop label{display:grid;gap:5px;font-size:.74rem;font-weight:700;color:#334155}
.ya-pop-g{display:flex;align-items:center;height:44px;border:1.5px solid #D97706;border-radius:10px;overflow:hidden}
.ya-pop-g input{flex:1;min-width:0;height:100%;border:0;padding:0 10px;font:700 1.05rem 'Inter',system-ui,sans-serif;outline:0;-moz-appearance:textfield}
.ya-pop-g em{font-style:normal;padding:0 10px;color:#64748B;font-weight:700}
.ya-pop-ok{min-height:42px;border:0;border-radius:10px;background:#D97706;color:#fff;font:700 .9rem 'Inter',system-ui,sans-serif;cursor:pointer}
.ya-pop-alt{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.ya-pop-alt button{min-height:38px;border-radius:9px;border:1px solid #E2E8F0;background:#F8FAFC;font:600 .72rem 'Inter',system-ui,sans-serif;color:#334155;cursor:pointer}
.ya-pop-alt button:disabled{opacity:.4}
.ya-ipucu{margin:-4px 0 0;font-size:.76rem;line-height:1.45;color:#64748B}
.ya-ipucu.hata{color:#B91C1C;font-weight:600}
.ya-hazir-duz{display:flex;justify-content:flex-end;margin-top:-4px}
.ya-oda-alt{display:grid;grid-template-columns:1fr 1fr 1.2fr;gap:8px}
.ya-oda-alt>div{padding:8px 10px;border-radius:10px;background:#fff;border:1px solid #E2E8F0;display:grid;gap:2px}
.ya-oda-alt span{font-size:.66rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#94A3B8}
.ya-oda-alt b{font:800 1.15rem/1.1 var(--fd);color:#0F1E3C}
.ya-kapi-s{display:flex !important;align-items:center;gap:4px;letter-spacing:0 !important;text-transform:none !important}
.ya-kapi-s button{width:30px;height:28px;border:0;border-radius:7px;background:#F1F5F9;font-size:1.05rem;cursor:pointer;color:#0F1E3C}
.ya-kapi-s b{min-width:20px;text-align:center}
.ya-alt{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 16px calc(12px + env(safe-area-inset-bottom,0px));background:#fff;border-top:1px solid #E2E8F0}
.ya-top span{display:block;font-size:.68rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#94A3B8}
.ya-top b{font:800 1.6rem/1 var(--fd);color:#0F1E3C}
.ya-aktar{min-height:50px;padding:0 22px;border:0;border-radius:12px;background:linear-gradient(135deg,#D97706,#B45309);color:#fff;font:800 1.05rem/1 var(--fd);letter-spacing:.06em;text-transform:uppercase;cursor:pointer;box-shadow:0 10px 24px rgba(180,83,9,.3)}
.ya-aktar:disabled{opacity:.5;box-shadow:none;cursor:default}
body.ya-acik{overflow:hidden}
.fh-cizimler{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px;margin:12px 0 2px}
.fh-cizimler figure{margin:0;padding:6px;border:1px solid #EADFCB;border-radius:10px;background:#fff;text-align:center}
.fh-cizimler svg{width:100%;height:auto;display:block}
.fh-cizimler figcaption{margin-top:4px;font-size:.7rem;font-weight:600;color:#475569;line-height:1.3}
"""

JS = r"""<script>(function(){
var M=document.getElementById('ya');if(!M)return;
var NS='http://www.w3.org/2000/svg';
function q(s){return M.querySelector(s)}
var NF2=new Intl.NumberFormat('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2}),NF1=new Intl.NumberFormat('tr-TR',{maximumFractionDigits:1});
function m2(x){return NF1.format(Math.round(x*10)/10)+' m²'}
function mt(x){return NF2.format(x)+' m'}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}

var SEKIL={
 dik:{ad:'Dikdörtgen',olc:[['a','En','A',5],['b','Boy','B',4]],
  p:function(o){return [[0,0],[o.a,0],[o.a,o.b],[0,o.b]]},harf:['A','B','',''],
  ozet:function(o){return 'Dikdörtgen '+NF2.format(o.a)+' × '+NF2.format(o.b)+' m'}},
 L:{ad:'L şekli',olc:[['a','Toplam en','A',7],['b','Toplam boy','B',5],['c','Girinti eni','C',3],['d','Girinti boyu','D',2]],
  p:function(o){if(o.c>=o.a||o.d>=o.b)return null;return [[0,0],[o.a-o.c,0],[o.a-o.c,o.d],[o.a,o.d],[o.a,o.b],[0,o.b]]},harf:['','D','C','','A','B'],
  ozet:function(o){return 'L şekli '+NF2.format(o.a)+' × '+NF2.format(o.b)+' m, girinti '+NF2.format(o.c)+' × '+NF2.format(o.d)+' m'}},
 yamuk:{ad:'Yamuk',olc:[['a','Alt kenar','A',6],['c','Üst kenar','C',4],['h','Aradaki mesafe','H',4]],
  p:function(o){var k=(o.a-o.c)/2;return [[k,0],[k+o.c,0],[o.a,o.h],[0,o.h]]},harf:['C','','A',''],
  ozet:function(o){return 'Yamuk alt '+NF2.format(o.a)+', üst '+NF2.format(o.c)+', derinlik '+NF2.format(o.h)+' m'}},
 dortgen:{ad:'Serbest dörtgen',olc:[['ab','AB kenarı','',5],['bc','BC kenarı','',4],['cd','CD kenarı','',5],['da','DA kenarı','',4],['ac','AC köşegeni','',6.4]],
  p:function(o){var L=o.ac;if(!(L>0))return null;
   var bx=(o.ab*o.ab-o.bc*o.bc+L*L)/(2*L),by2=o.ab*o.ab-bx*bx,dx=(o.da*o.da-o.cd*o.cd+L*L)/(2*L),dy2=o.da*o.da-dx*dx;
   if(by2<=0||dy2<=0)return null;return [[0,0],[bx,-Math.sqrt(by2)],[L,0],[dx,Math.sqrt(dy2)]]},harf:['','','',''],kose:['A','B','C','D'],
  ozet:function(o){return 'Dörtgen AB '+NF2.format(o.ab)+', BC '+NF2.format(o.bc)+', CD '+NF2.format(o.cd)+', DA '+NF2.format(o.da)+', AC '+NF2.format(o.ac)+' m'}}
};
var SEKIL_SIRA=['dik','L','yamuk','dortgen'];

function hazirP(n){var m={3:[[0,0],[5,0],[2.5,4]],4:[[0,0],[5,0],[5,4],[0,4]],5:[[0,0],[4,0],[5,1],[5,4],[0,4]],6:[[0,0],[4,0],[4,2],[7,2],[7,5],[0,5]],
 7:[[0,0],[4,0],[4,2],[7,2],[7,5],[1,5],[0,4]],8:[[0,0],[2,0],[2,2],[5,2],[5,0],[7,0],[7,4],[0,4]]};
 if(m[n])return m[n].map(function(x){return x.slice()});
 var r=2.6,p=[];for(var i=0;i<n;i++){var a=-Math.PI/2+i*2*Math.PI/n;p.push([Math.round((r+r*Math.cos(a))*100)/100,Math.round((r+r*Math.sin(a))*100)/100])}return p}

function yeniOda(i){var o={ad:'Oda '+(i+1),mod:'hazir',sekil:'dik',olc:{},p:hazirP(4),kapi:1};
 SEKIL_SIRA.forEach(function(k){SEKIL[k].olc.forEach(function(x){if(o.olc[x[0]]==null)o.olc[x[0]]=x[3]})});return o}
var S={odalar:[],aktif:0,yap:true,geri:[]};

function noktalar(o){if(o.mod==='ciz')return o.p;var sk=SEKIL[o.sekil];var v={};sk.olc.forEach(function(x){v[x[0]]=+o.olc[x[0]]||0});
 for(var k in v)if(!(v[k]>0))return null;return sk.p(v)}
function alanH(p){var s=0;for(var i=0;i<p.length;i++){var a=p[i],b=p[(i+1)%p.length];s+=a[0]*b[1]-b[0]*a[1]}return Math.abs(s)/2}
function cevreH(p){var s=0;for(var i=0;i<p.length;i++){var a=p[i],b=p[(i+1)%p.length];s+=Math.hypot(b[0]-a[0],b[1]-a[1])}return s}
function merkez(p){var A=0,cx=0,cy=0;for(var i=0;i<p.length;i++){var a=p[i],b=p[(i+1)%p.length],f=a[0]*b[1]-b[0]*a[1];A+=f;cx+=(a[0]+b[0])*f;cy+=(a[1]+b[1])*f}
 if(Math.abs(A)<1e-9){var sx=0,sy=0;p.forEach(function(x){sx+=x[0];sy+=x[1]});return [sx/p.length,sy/p.length]}return [cx/(3*A),cy/(3*A)]}
function kesisir(p){var n=p.length;function ccw(a,b,c){return (c[1]-a[1])*(b[0]-a[0])-(b[1]-a[1])*(c[0]-a[0])}
 for(var i=0;i<n;i++)for(var j=i+2;j<n;j++){if(i===0&&j===n-1)continue;var a=p[i],b=p[(i+1)%n],c=p[j],d=p[(j+1)%n];
  var d1=ccw(c,d,a),d2=ccw(c,d,b),d3=ccw(a,b,c),d4=ccw(a,b,d);if(((d1>0&&d2<0)||(d1<0&&d2>0))&&((d3>0&&d4<0)||(d3<0&&d4>0)))return true}return false}
function kutu(p,pad){var x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;p.forEach(function(v){x0=Math.min(x0,v[0]);y0=Math.min(y0,v[1]);x1=Math.max(x1,v[0]);y1=Math.max(y1,v[1])});
 return {x:x0-pad,y:y0-pad,w:x1-x0+2*pad,h:y1-y0+2*pad}}

/* ── çizim ── */
var svg=q('#ya-svg'),VB=null,surukle=null;
function el(t,a,ust){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);if(ust)ust.appendChild(e);return e}
function oda(){return S.odalar[S.aktif]}
function vbAyarla(p){var r=svg.getBoundingClientRect(),W=r.width||600,H=r.height||400,b=kutu(p,1.1),oran=W/H;
 if(b.w/b.h>oran){var nh=b.w/oran;b.y-=(nh-b.h)/2;b.h=nh}else{var nw=b.h*oran;b.x-=(nw-b.w)/2;b.w=nw}VB=b}
function ciz(sigdir){
 var o=oda(),p=noktalar(o),duz=o.mod==='ciz';svg.innerHTML='';
 var ip=q('#ya-ipucu');ip.className='ya-ipucu';
 if(!p){ip.textContent=o.sekil==='dortgen'?'Bu ölçülerle dörtgen kapanmıyor. Köşegeni ya da kenarları kontrol edin.':'Ölçüleri kontrol edin: girinti, toplam ölçüden küçük olmalı.';ip.className='ya-ipucu hata';alanYaz(null);return}
 if(sigdir||!VB||!duz)vbAyarla(p);
 svg.setAttribute('viewBox',[VB.x,VB.y,VB.w,VB.h].join(' '));
 var r=svg.getBoundingClientRect(),k=VB.w/(r.width||600),fs=12.5*k;
 // ızgara
 var g='',x0=Math.floor(VB.x),x1=Math.ceil(VB.x+VB.w),y0=Math.floor(VB.y),y1=Math.ceil(VB.y+VB.h);
 for(var x=x0;x<=x1;x+=.5)g+='M'+x+' '+VB.y+'V'+(VB.y+VB.h);for(var y=y0;y<=y1;y+=.5)g+='M'+VB.x+' '+y+'H'+(VB.x+VB.w);
 el('path',{d:g,stroke:'#EEF2F6','stroke-width':1,'vector-effect':'non-scaling-stroke',fill:'none'},svg);
 g='';for(x=x0;x<=x1;x++)g+='M'+x+' '+VB.y+'V'+(VB.y+VB.h);for(y=y0;y<=y1;y++)g+='M'+VB.x+' '+y+'H'+(VB.x+VB.w);
 el('path',{d:g,stroke:'#E2E8F0','stroke-width':1,'vector-effect':'non-scaling-stroke',fill:'none'},svg);
 var kes=kesisir(p);
 el('polygon',{points:p.map(function(v){return v.join(',')}).join(' '),fill:kes?'rgba(220,38,38,.12)':'rgba(235,203,158,.55)',stroke:kes?'#DC2626':'#8A5A2B','stroke-width':3,'stroke-linejoin':'round','vector-effect':'non-scaling-stroke'},svg);
 // yardımcı çizgiler (yamuk yüksekliği, dörtgen köşegeni)
 if(!duz&&o.sekil==='yamuk'){var kx=p[0][0];el('path',{d:'M'+kx+' 0V'+p[3][1],stroke:'#64748B','stroke-dasharray':'5 4','stroke-width':1.5,'vector-effect':'non-scaling-stroke'},svg);etiket(svg,[kx,p[3][1]/2],'H · '+mt(+o.olc.h),fs,k,null)}
 if(!duz&&o.sekil==='dortgen'){el('path',{d:'M'+p[0].join(' ')+'L'+p[2].join(' '),stroke:'#64748B','stroke-dasharray':'5 4','stroke-width':1.5,'vector-effect':'non-scaling-stroke'},svg);etiket(svg,[(p[0][0]+p[2][0])/2,(p[0][1]+p[2][1])/2],'AC · '+mt(+o.olc.ac),fs,k,null)}
 if(surukle&&surukle.kil)surukle.kil.forEach(function(c){el('path',{d:'M'+c[1].join(' ')+'L'+p[surukle.i].join(' '),stroke:'#D97706','stroke-dasharray':'6 4','stroke-width':1.5,'vector-effect':'non-scaling-stroke'},svg)});
 // kenar etiketleri
 var sk=SEKIL[o.sekil];
 for(var i=0;i<p.length;i++){var a=p[i],b=p[(i+1)%p.length],L=Math.hypot(b[0]-a[0],b[1]-a[1]);
  var h=duz?'':(sk.harf[i]||''),t=(h?h+' · ':'')+mt(L);etiket(svg,[(a[0]+b[0])/2,(a[1]+b[1])/2],t,fs,k,duz?i:null)}
 if(!duz&&sk.kose)p.forEach(function(v,i){var c=merkez(p),dx=v[0]-c[0],dy=v[1]-c[1],d=Math.hypot(dx,dy)||1;
  var t=el('text',{x:v[0]+dx/d*fs*1.4,y:v[1]+dy/d*fs*1.4,'font-size':fs*1.1,'font-weight':800,fill:'#0F1E3C','text-anchor':'middle','dominant-baseline':'central','font-family':'Inter,system-ui,sans-serif'},svg);t.textContent=sk.kose[i]});
 // alan yazısı
 var c=merkez(p),ta=el('text',{x:c[0],y:c[1],'font-size':fs*1.5,'font-weight':800,fill:'#5B3A17','text-anchor':'middle','dominant-baseline':'central','font-family':'Inter,system-ui,sans-serif','paint-order':'stroke',stroke:'rgba(255,255,255,.85)','stroke-width':fs*.35},svg);ta.textContent=m2(alanH(p));
 // köşe tutamaçları
 if(duz)p.forEach(function(v,i){var gk=el('g',{'class':'ya-k','data-i':i},svg);el('circle',{cx:v[0],cy:v[1],r:22*k,fill:'transparent'},gk);
  el('circle',{cx:v[0],cy:v[1],r:(surukle&&surukle.i===i?10:8)*k,fill:'#D97706',stroke:'#fff','stroke-width':3,'vector-effect':'non-scaling-stroke'},gk)});
 ip.textContent=kes?'Duvarlar birbirini kesiyor; köşeleri düzeltin.':duz?'Köşeleri sürükleyin. Kesin ölçü için duvarın üstündeki uzunluğa dokunun.':'Ölçüleri girin; çizim ve alan kendiliğinden güncellenir.';
 if(kes)ip.className='ya-ipucu hata';
 alanYaz(kes?null:p);
}
function etiket(ust,pt,metin,fs,k,i){var gk=el('g',i==null?{}:{'class':'ya-e','data-e':i},ust);
 var w=metin.length*fs*.58+fs*.9,h=fs*1.7;
 el('rect',{x:pt[0]-w/2,y:pt[1]-h/2,width:w,height:h,rx:h/2,fill:i==null?'rgba(255,255,255,.92)':'#0F1E3C',stroke:i==null?'#CBD5E1':'none','stroke-width':1,'vector-effect':'non-scaling-stroke'},gk);
 var t=el('text',{x:pt[0],y:pt[1],'font-size':fs,'font-weight':700,fill:i==null?'#0F1E3C':'#fff','text-anchor':'middle','dominant-baseline':'central','font-family':'Inter,system-ui,sans-serif'},gk);t.textContent=metin}
function alanYaz(p){var o=oda();q('#ya-o-alan').textContent=p?m2(alanH(p)):'—';q('#ya-o-cevre').textContent=p?NF1.format(Math.round(cevreH(p)*10)/10)+' m':'—';q('#ya-o-kapi').textContent=o.kapi;
 odalarCiz();toplamYaz()}

/* ── sürükleme ── */
function svgNokta(e){var pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;return pt.matrixTransform(svg.getScreenCTM().inverse())}
function yapis(i,x,y){x=Math.round(x/.05)*.05;y=Math.round(y/.05)*.05;var kil=[];if(!S.yap)return {x:x,y:y,kil:kil};
 var p=oda().p,n=p.length;[p[(i-1+n)%n],p[(i+1)%n]].forEach(function(N){var dx=x-N[0],dy=y-N[1];if(Math.hypot(dx,dy)<.1)return;
  var a=Math.abs(Math.atan2(dy,dx)*180/Math.PI);if(a<8||a>172){y=N[1];kil.push(['y',N])}else if(Math.abs(a-90)<8){x=N[0];kil.push(['x',N])}});
 return {x:Math.round(x*100)/100,y:Math.round(y*100)/100,kil:kil}}
function geriKaydet(){S.geri.push(JSON.stringify(oda().p));if(S.geri.length>40)S.geri.shift();q('#ya-geri').disabled=false}
svg.addEventListener('pointerdown',function(e){var o=oda();if(o.mod!=='ciz')return;
 var gk=e.target.closest('.ya-k');if(gk){e.preventDefault();popKapat();geriKaydet();surukle={i:+gk.getAttribute('data-i'),kil:[]};svg.setPointerCapture(e.pointerId);ciz();return}
 var ge=e.target.closest('.ya-e');if(ge){e.preventDefault();popAc(+ge.getAttribute('data-e'),e);return}
 popKapat()});
svg.addEventListener('pointermove',function(e){if(!surukle)return;var P=svgNokta(e),s=yapis(surukle.i,P.x,P.y);oda().p[surukle.i]=[s.x,s.y];surukle.kil=s.kil;ciz()});
function birak(){if(!surukle)return;surukle=null;var p=oda().p,b=kutu(p,.4);
 if(b.x<VB.x||b.y<VB.y||b.x+b.w>VB.x+VB.w||b.y+b.h>VB.y+VB.h)ciz(true);else ciz();kaydet()}
svg.addEventListener('pointerup',birak);svg.addEventListener('pointercancel',birak);

/* ── duvar penceresi ── */
var pop=q('#ya-pop'),popI=-1;
function popAc(i,e){popI=i;var p=oda().p,a=p[i],b=p[(i+1)%p.length];q('#ya-pop-u').value=(Math.round(Math.hypot(b[0]-a[0],b[1]-a[1])*100)/100);
 q('#ya-pop-sil').disabled=p.length<=3;pop.hidden=false;var tr=q('#ya-tuval').getBoundingClientRect(),pw=pop.offsetWidth,ph=pop.offsetHeight;
 var x=Math.min(Math.max(8,e.clientX-tr.left-pw/2),tr.width-pw-8),y=e.clientY-tr.top+18;if(y+ph>tr.height-8)y=Math.max(8,e.clientY-tr.top-ph-18);
 pop.style.left=x+'px';pop.style.top=y+'px';setTimeout(function(){q('#ya-pop-u').focus();q('#ya-pop-u').select()},30)}
function popKapat(){pop.hidden=true;popI=-1}
function uzunlukAyarla(i,L){var p=oda().p,n=p.length,a=p[i],b=p[(i+1)%n],dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy);if(d<1e-6||!(L>0))return;
 var ux=dx/d,uy=dy/d,mx=ux*(L-d),my=uy*(L-d),hareket=[],bulundu=false,j=(i+1)%n;
 for(var s=0;s<n-1;s++){hareket.push(j);var nj=(j+1)%n,ex=p[nj][0]-p[j][0],ey=p[nj][1]-p[j][1],el2=Math.hypot(ex,ey);
  if(el2>1e-6&&Math.abs((ex*uy-ey*ux)/el2)<.02){bulundu=true;break}j=nj;if(j===i)break}
 if(!bulundu)hareket=[(i+1)%n];hareket.forEach(function(m){p[m]=[Math.round((p[m][0]+mx)*100)/100,Math.round((p[m][1]+my)*100)/100]})}
q('#ya-pop-ok').addEventListener('click',function(){var L=parseFloat(String(q('#ya-pop-u').value).replace(',','.'));if(popI<0||!(L>0))return;geriKaydet();uzunlukAyarla(popI,L);popKapat();ciz(true);kaydet()});
q('#ya-pop-u').addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();q('#ya-pop-ok').click()}});
q('#ya-pop-bol').addEventListener('click',function(){var p=oda().p,a=p[popI],b=p[(popI+1)%p.length];geriKaydet();
 p.splice(popI+1,0,[Math.round((a[0]+b[0])*50)/100,Math.round((a[1]+b[1])*50)/100]);popKapat();duvarSay();ciz();kaydet()});
q('#ya-pop-sil').addEventListener('click',function(){var p=oda().p;if(p.length<=3)return;geriKaydet();p.splice((popI+1)%p.length,1);popKapat();duvarSay();ciz(true);kaydet()});

/* ── araç çubuğu ── */
function duvarSay(){q('#ya-duvar-n').textContent=oda().p.length}
M.addEventListener('click',function(e){var b=e.target.closest('[data-duvar]');if(b){var o=oda(),n=Math.min(12,Math.max(3,o.p.length+ +b.getAttribute('data-duvar')));
  if(n!==o.p.length){geriKaydet();o.p=hazirP(n);duvarSay();ciz(true);kaydet()}return}
 var kb=e.target.closest('[data-kapi]');if(kb){var od=oda();od.kapi=Math.max(0,Math.min(9,od.kapi+ +kb.getAttribute('data-kapi')));alanYaz(noktalar(od));kaydet();return}
 var md=e.target.closest('[data-mod]');if(md){modSec(md.getAttribute('data-mod'));return}
 var sk=e.target.closest('[data-sekil]');if(sk){oda().sekil=sk.getAttribute('data-sekil');hazirCiz();ciz(true);kaydet();return}
 var ob=e.target.closest('[data-oda]');if(ob){S.aktif=+ob.getAttribute('data-oda');S.geri=[];odaYukle();return}
 if(e.target.closest('#ya-oda-ekle')){S.odalar.push(yeniOda(S.odalar.length));S.aktif=S.odalar.length-1;S.geri=[];odaYukle();kaydet();return}
 if(e.target===M)kapat()});
q('#ya-yap').addEventListener('click',function(){S.yap=!S.yap;this.setAttribute('aria-pressed',S.yap);this.textContent='90° yapışma: '+(S.yap?'Açık':'Kapalı')});
q('#ya-geri').addEventListener('click',function(){var s=S.geri.pop();if(s){oda().p=JSON.parse(s);duvarSay();ciz(true);kaydet()}this.disabled=!S.geri.length});
q('#ya-sigdir').addEventListener('click',function(){ciz(true)});
q('#ya-duzenle').addEventListener('click',function(){var o=oda(),p=noktalar(o);if(!p)return;var b=kutu(p,0);o.p=p.map(function(v){return [Math.round((v[0]-b.x)*100)/100,Math.round((v[1]-b.y)*100)/100]});modSec('ciz')});
q('#ya-ad').addEventListener('input',function(){oda().ad=this.value.trim()||('Oda '+(S.aktif+1));odalarCiz();kaydet()});
q('#ya-sil').addEventListener('click',function(){if(S.odalar.length===1){S.odalar=[yeniOda(0)]}else{if(!confirm('"'+oda().ad+'" silinsin mi?'))return;S.odalar.splice(S.aktif,1)}S.aktif=Math.max(0,S.aktif-1);S.geri=[];odaYukle();kaydet()});

function modSec(m){var o=oda();o.mod=m;M.querySelectorAll('[data-mod]').forEach(function(b){b.classList.toggle('on',b.getAttribute('data-mod')===m);b.setAttribute('aria-selected',b.getAttribute('data-mod')===m)});
 q('#ya-hazir').hidden=m!=='hazir';q('#ya-ciz-ar').hidden=m!=='ciz';q('#ya-duzenle-k').hidden=m!=='hazir';popKapat();duvarSay();q('#ya-geri').disabled=!S.geri.length;ciz(true);kaydet()}
function sekilIkon(k){var p=SEKIL[k].p((function(){var v={};SEKIL[k].olc.forEach(function(x){v[x[0]]=x[3]});return v})()),b=kutu(p,.4);
 return '<svg viewBox="'+[b.x,b.y,b.w,b.h].join(' ')+'" aria-hidden="true"><polygon points="'+p.map(function(v){return v.join(',')}).join(' ')+'" fill="#EBCB9E" stroke="#8A5A2B" stroke-width="'+(b.w/16)+'" stroke-linejoin="round"/></svg>'}
function hazirCiz(){var o=oda(),sk=SEKIL[o.sekil];
 q('#ya-sekiller').innerHTML=SEKIL_SIRA.map(function(k){return '<button type="button" data-sekil="'+k+'" class="'+(k===o.sekil?'on':'')+'">'+sekilIkon(k)+SEKIL[k].ad+'</button>'}).join('');
 q('#ya-olcu').innerHTML=sk.olc.map(function(x){return '<label><span>'+(x[2]?'<i class="ya-harf">'+x[2]+'</i>':'')+x[1]+'</span><span class="ya-g"><input type="number" inputmode="decimal" step="any" min="0" data-olc="'+x[0]+'" value="'+(o.olc[x[0]]!=null?o.olc[x[0]]:x[3])+'"><em>m</em></span></label>'}).join('')}
q('#ya-olcu').addEventListener('input',function(e){var i=e.target.closest('[data-olc]');if(!i)return;oda().olc[i.getAttribute('data-olc')]=parseFloat(String(i.value).replace(',','.'))||0;ciz(true);kaydet()});

function odaBilgi(o){var p=noktalar(o);if(!p||kesisir(p))return null;var a=alanH(p),c=cevreH(p);return {alan:a,cevre:c,sup:Math.max(0,c-o.kapi*.9),p:p}}
function odalarCiz(){var h=S.odalar.map(function(o,i){var b=odaBilgi(o);return '<button type="button" data-oda="'+i+'" class="'+(i===S.aktif?'on':'')+'">'+esc(o.ad)+'<small>'+(b?m2(b.alan):'ölçü eksik')+'</small></button>'}).join('');
 q('#ya-odalar').innerHTML=h+'<button type="button" class="ya-ekle" id="ya-oda-ekle">+ Oda ekle</button>'}
function toplamYaz(){var t=0,n=0,eksik=0;S.odalar.forEach(function(o){var b=odaBilgi(o);if(b){t+=b.alan;n++}else eksik++});
 q('#ya-top').textContent=m2(t);q('#ya-top-l').textContent='Toplam · '+n+' oda';q('#ya-aktar').disabled=!n||!!eksik}
function odaYukle(){var o=oda();q('#ya-ad').value=o.ad;hazirCiz();odalarCiz();modSec(o.mod)}

/* ── dışa aktarma ── */
function svgCikar(o){var b=odaBilgi(o);if(!b)return '';var p=b.p,K=kutu(p,0),s=Math.max(K.w,K.h),pad=s*.16,fs=s/13,x=K.x-pad,y=K.y-pad-fs*1.2,w=K.w+2*pad,h=K.h+2*pad+fs*1.2,c=merkez(p);
 var r='<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+[x,y,w,h].map(function(v){return Math.round(v*100)/100}).join(' ')+'" font-family="Inter,Arial,sans-serif">';
 r+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="#ffffff"/>';
 r+='<polygon points="'+p.map(function(v){return v.join(',')}).join(' ')+'" fill="#EBCB9E" stroke="#8A5A2B" stroke-width="'+(s/70)+'" stroke-linejoin="round"/>';
 for(var i=0;i<p.length;i++){var a=p[i],q2=p[(i+1)%p.length],L=Math.hypot(q2[0]-a[0],q2[1]-a[1]),mx=(a[0]+q2[0])/2,my=(a[1]+q2[1])/2,dx=mx-c[0],dy=my-c[1],d=Math.hypot(dx,dy)||1;
  r+='<text x="'+(mx+dx/d*fs*.9)+'" y="'+(my+dy/d*fs*.9)+'" font-size="'+(fs*.78)+'" font-weight="700" fill="#334155" text-anchor="middle" dominant-baseline="central">'+NF2.format(L)+'</text>'}
 r+='<text x="'+c[0]+'" y="'+c[1]+'" font-size="'+fs+'" font-weight="800" fill="#5B3A17" text-anchor="middle" dominant-baseline="central">'+m2(b.alan)+'</text>';
 r+='<text x="'+(x+pad*.4)+'" y="'+(y+fs*.9)+'" font-size="'+fs+'" font-weight="800" fill="#0F1E3C">'+esc(o.ad)+'</text></svg>';return r}
function ozetMetin(o){var b=odaBilgi(o);if(!b)return '';return o.mod==='hazir'?SEKIL[o.sekil].ozet((function(){var v={};SEKIL[o.sekil].olc.forEach(function(x){v[x[0]]=+o.olc[x[0]]});return v})()):'Çizim, '+o.p.length+' duvar'}

/* ── aç / kapat / aktar ── */
var KEY='gt-fh-ya';
function kaydet(){try{localStorage.setItem(KEY,JSON.stringify({odalar:S.odalar,aktif:S.aktif}))}catch(e){}}
function yukle(){try{var d=JSON.parse(localStorage.getItem(KEY)||'null');if(d&&d.odalar&&d.odalar.length){S.odalar=d.odalar;S.aktif=Math.min(d.aktif||0,d.odalar.length-1)}}catch(e){}
 if(!S.odalar.length)S.odalar=[yeniOda(0)]}
var oncekiOdak=null;
function ac(){yukle();oncekiOdak=document.activeElement;M.hidden=false;document.body.classList.add('ya-acik');VB=null;odaYukle();setTimeout(function(){ciz(true);q('#ya-kapat').focus()},40)}
function kapat(){M.hidden=true;document.body.classList.remove('ya-acik');popKapat();if(oncekiOdak&&oncekiOdak.focus)oncekiOdak.focus()}
q('#ya-kapat').addEventListener('click',kapat);
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!M.hidden){if(!pop.hidden)popKapat();else kapat()}});
window.addEventListener('resize',function(){if(!M.hidden)ciz(true)});
q('#ya-aktar').addEventListener('click',function(){var L=[],ta=0,ts=0,tk=0;
 S.odalar.forEach(function(o){var b=odaBilgi(o);if(!b)return;ta+=b.alan;ts+=b.sup;tk+=o.kapi;
  L.push({ad:o.ad,alan:Math.round(b.alan*100)/100,cevre:Math.round(b.cevre*100)/100,kapi:o.kapi,sekil:o.mod==='hazir'?SEKIL[o.sekil].ad:'Çizim',ozet:ozetMetin(o),svg:svgCikar(o)})});
 if(!L.length)return;
 if(window.FHC)window.FHC.aktar({alan:Math.round(ta*10)/10,oda:L.length,supm:Math.ceil(ts),kapi:tk,odalar:L});
 kapat()});
document.getElementById('ya-ac').addEventListener('click',ac);
})();</script>"""
