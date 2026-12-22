#!/usr/bin/env python3
"""Bodrum Hurdacım — mahalle iç sayfaları üreticisi.

Çalıştır:  python3 _src/build.py      (repo kökünden ya da herhangi bir yerden)
Girdi:     _src/data/bolge_*.json  (59 mahalle)  +  _src/data/kaynaklar.json
Çıktı:     /<slug>-hurdaci/index.html × 59, /bodrum-mahalleleri/, /bodrum-hurda-fiyatlari/,
           /hurda-satmadan-once/, 404.html, sitemap.xml, robots.txt, assets/site.css, assets/site.js
           + index.html'deki <!--MAH:...--> işaretli bloklar (anasayfa yalnız EKLEME alır).
Denetim:   yasak iddia, kırık iç link, eksik alan, tekrar eden title/description → HATA, dosya yazılmaz.
Anasayfanın stilleri/JS'i index.html'den kopyalanır; anasayfa stili değişirse yeniden çalıştır.
"""
import html, json, os, re, sys, glob, hashlib, math, datetime
from w4_imza import imza_ic as _w4_ic, imza_tam as _w4_tam  # Web4Medya imzası tek kaynak

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://bodrumhurdacim.com.tr/"
TEL, TEL_G, WA = "+905301213551", "0530 121 35 51", "905301213551"
MAIL = "info@bodrumhurdacim.com.tr"
BUGUN = "2026-10-18"   # yayın tarihi SABİT (her build'de değişmesin)
SURUM = "2"
BOLGE_SIRA = ["Merkez", "Batı Yarımada", "Kuzey Kıyı", "Doğu ve Karaova"]
YASAK = ["en ucuz", "en iyi", "garanti", "lisanslı", "1 numara", "bir numaralı", "%100", "100%", "tl/kg", " tl ", "₺"]

# Site ikonu: Google WebP/data: ikonu kullanmaz; kare, 48'in katı png/ico (seo-denetim/duzeltme/bodrumhurdacim/ikon.py üretir)
IKON = ('<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
        '<link rel="icon" type="image/png" sizes="48x48" href="/images/favicon-48.png">\n'
        '<link rel="icon" type="image/png" sizes="96x96" href="/images/favicon-96.png">\n'
        '<link rel="icon" type="image/png" sizes="192x192" href="/images/favicon-192.png">\n'
        '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">')
# Yazı tipleri kendi sunucumuzda (assets/fonts); @font-face kuralları _src/fonts.css -> anasayfa <style> başına ve site.css'e girer
FONT_ONYUK = "\n".join(f'<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/{f}.woff2" crossorigin>' for f in
                       ("bebas-neue-400-latin", "bebas-neue-400-latin-ext", "montserrat-var-latin", "montserrat-var-latin-ext"))
FONT_CSS = open(os.path.join(KOK, "_src/fonts.css"), encoding="utf-8").read().strip()

e = html.escape
def ic(yol, onek):  # derinliğe göre göreli iç yol
    return (onek + yol) if yol else (onek or "./")

def tr_lower(s): return s.replace("I", "ı").replace("İ", "i").lower()
def sec(slug, liste, tuz=""):
    """slug'a göre deterministik varyant seçimi (sayfalar arası şablon tekrarını kırar)."""
    h = int(hashlib.md5((slug + tuz).encode()).hexdigest(), 16)
    return liste[h % len(liste)]

# ---------------------------------------------------------------- veri
def yukle():
    M = []
    for f in sorted(glob.glob(os.path.join(KOK, "_src/data/bolge_*.json"))):
        M += json.load(open(f, encoding="utf-8"))
    kp = os.path.join(KOK, "_src/data/kaynaklar.json")
    K = {k["anahtar"]: k for k in json.load(open(kp, encoding="utf-8"))} if os.path.exists(kp) else {}
    return M, K

def denetle(M, K):
    h, slugs = [], [m["slug"] for m in M]
    if len(set(slugs)) != len(slugs): h.append("mükerrer slug")
    for m in M:
        for alan in ["ad", "slug", "ek", "bolge", "konum", "komsular", "tanitim", "hurda", "kalemler", "ulasim", "ipucu", "sss"]:
            if not m.get(alan): h.append(f"{m.get('slug')}: eksik {alan}")
        if m.get("bolge") not in BOLGE_SIRA: h.append(f"{m['slug']}: bolge '{m.get('bolge')}'")
        for k in m.get("komsular", []):
            if k not in slugs: h.append(f"{m['slug']}: komşu yok {k}")
        metin = " ".join([m["konum"], m["ulasim"], m["ipucu"], *m["tanitim"], *m["hurda"],
                          *[q["s"] + " " + q["c"] for q in m["sss"]]])
        for y in YASAK:
            if y in " " + tr_lower(metin) + " ": h.append(f"{m['slug']}: yasak ifade '{y}'")
    return h

# ---------------------------------------------------------------- ortak parçalar
def stil_js_kopyala(s=None):
    if s is None: s = open(os.path.join(KOK, "index.html"), encoding="utf-8").read()
    css = re.search(r"(?s)<style>(.*?)</style>", s).group(1)
    js = [b for b in re.findall(r"(?s)<script>(.*?)</script>", s) if "menuToggle" in b][0]
    os.makedirs(os.path.join(KOK, "assets"), exist_ok=True)
    open(os.path.join(KOK, "assets/site.css"), "w", encoding="utf-8").write(css.strip() + "\n" + EK_CSS)
    open(os.path.join(KOK, "assets/site.js"), "w", encoding="utf-8").write(js.strip() + "\n")

EK_CSS = """
/* ===== İÇ SAYFALAR (_src/build.py) ===== */
.ph{background:linear-gradient(135deg,var(--secondary) 0%,#0f171d 100%);color:#fff;padding:130px 0 70px;position:relative;overflow:hidden}
.ph::after{content:'';position:absolute;right:-120px;top:-120px;width:420px;height:420px;border-radius:50%;background:radial-gradient(circle,rgba(207,92,26,.35),transparent 70%)}
.ph .container{position:relative;z-index:1}
.bc{font-size:.85rem;color:rgba(255,255,255,.7);margin-bottom:18px}
.bc a{color:rgba(255,255,255,.85);text-decoration:underline;text-underline-offset:3px}
.bc span{margin:0 6px;opacity:.6}
.ph-ust{display:inline-flex;gap:8px;align-items:center;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.15);padding:6px 14px;border-radius:var(--radius-full);font-size:.82rem;letter-spacing:1px;text-transform:uppercase;margin-bottom:16px}
.ph h1{font-family:var(--font-heading);font-size:clamp(2.4rem,6vw,4.4rem);letter-spacing:1.5px;line-height:1.05;margin-bottom:18px}
.ph h1 em{font-style:normal;color:var(--primary-light)}
.ph p.lead{max-width:760px;font-size:1.08rem;color:rgba(255,255,255,.85);margin-bottom:26px}
.ph-cta{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:28px}
.ph-rozet{display:flex;flex-wrap:wrap;gap:10px}
.ph-rozet span{background:rgba(255,255,255,.07);border-radius:var(--radius-sm);padding:8px 12px;font-size:.88rem}
.ph-rozet i{color:var(--accent);margin-right:6px}
.ic{padding:70px 0}
.ic:nth-of-type(even){background:var(--gray-100)}
.ic h2{font-family:var(--font-heading);font-size:clamp(2rem,4vw,3rem);letter-spacing:1px;color:var(--secondary);line-height:1.1;margin-bottom:18px}
.ic h3{font-family:var(--font-display);font-size:1.2rem;color:var(--secondary);margin:26px 0 10px}
.ic p{margin-bottom:14px;max-width:860px}
.ic a.ilink{color:var(--primary-dark);text-decoration:underline;text-underline-offset:3px;font-weight:600}
.iki{display:grid;grid-template-columns:1.3fr 1fr;gap:40px;align-items:start}
.iki img{border-radius:var(--radius-md);box-shadow:var(--shadow-md);width:100%}
.kutu{background:#fff;border-radius:var(--radius-md);box-shadow:var(--shadow-sm);padding:24px;border-left:4px solid var(--primary)}
.kutu h3{margin-top:0}
.tel-buyuk{display:inline-flex;align-items:center;gap:12px;font-family:var(--font-heading);font-size:clamp(2rem,5vw,3rem);letter-spacing:2px;color:var(--call);margin:6px 0 12px}
.adimlar{counter-reset:a;list-style:none;display:grid;gap:12px;margin:16px 0}
.adimlar li{counter-increment:a;position:relative;padding:14px 16px 14px 58px;background:#fff;border-radius:var(--radius-md);box-shadow:var(--shadow-sm)}
.adimlar li::before{content:counter(a);position:absolute;left:14px;top:12px;width:32px;height:32px;border-radius:50%;background:var(--primary);color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center}
.kalem{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px;margin:18px 0}
.kalem figure{background:#fff;border-radius:var(--radius-md);overflow:hidden;box-shadow:var(--shadow-sm)}
.kalem img{aspect-ratio:620/350;object-fit:cover;width:100%;height:auto}
.kalem figcaption{padding:10px 12px;font-weight:600;font-size:.92rem}
.liste{list-style:none;display:grid;gap:8px;margin:12px 0 18px}
.liste li{padding-left:28px;position:relative}
.liste li::before{content:'\\f00c';font-family:'Font Awesome 6 Free';font-weight:900;position:absolute;left:0;color:var(--success)}
.tablo-sar{overflow-x:auto;margin:16px 0;-webkit-overflow-scrolling:touch}
.tablo-sar table{border-collapse:collapse;width:100%;min-width:560px;background:#fff;border-radius:var(--radius-md);overflow:hidden;box-shadow:var(--shadow-sm)}
.tablo-sar th,.tablo-sar td{padding:12px 14px;border-bottom:1px solid var(--gray-200);text-align:left;vertical-align:top;font-size:.94rem}
.tablo-sar th{background:var(--secondary);color:#fff;font-weight:600}
.ag{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.ag a{background:#fff;border:1px solid var(--gray-200);border-radius:var(--radius-full);padding:7px 14px;font-size:.9rem;font-weight:600;color:var(--secondary)}
.ag a:hover,.ag a:focus{border-color:var(--primary);color:var(--primary)}
.ag a.yakin{border-color:var(--primary);background:rgba(207,92,26,.07)}
.komsu{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px;margin:16px 0}
.komsu a{display:block;background:#fff;border-radius:var(--radius-md);padding:16px;box-shadow:var(--shadow-sm);border-top:3px solid var(--primary)}
.komsu a strong{display:block;color:var(--secondary);font-size:1.05rem}
.komsu a small{color:var(--gray-600);display:block;line-height:1.5;margin-top:4px}
.not{font-size:.88rem;color:var(--gray-600)}
.kaynak{font-size:.88rem;color:var(--gray-600);margin-top:10px}
.kaynak a{color:var(--gray-700);text-decoration:underline}
.ic .faq-list{max-width:900px}
.ic .faq-item{background:#fff}
.bolge-blok{margin-bottom:34px}
.harita{background:#fff;border-radius:var(--radius-md);box-shadow:var(--shadow-sm);padding:10px;margin:18px 0}
.harita svg{width:100%;height:auto;display:block}
.harita a circle{fill:var(--primary);stroke:#fff;stroke-width:1.5;transition:r .2s}
.harita a:hover circle,.harita a:focus circle{fill:var(--call)}
.harita text{font-size:9px;fill:var(--secondary);font-family:var(--font-body);font-weight:600;pointer-events:none}
.mah-ana{margin-top:28px;padding:24px;background:#fff;border-radius:var(--radius-md);box-shadow:var(--shadow-sm)}
.mah-ana h3{font-family:var(--font-display);font-size:1.15rem;color:var(--secondary);margin-bottom:6px}
.mah-ana .ag a{background:var(--gray-100)}
@media(max-width:900px){.iki{grid-template-columns:1fr}.ph{padding:110px 0 50px}.ic{padding:50px 0}}
"""

def bas(title, desc, kanonik, onek, ldjson, og_img="images/hurda-bakir-alimi.webp"):
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18356824699"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','AW-18356824699');</script>
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<meta name="theme-color" content="#cf5c1a">
<link rel="canonical" href="{kanonik}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{kanonik}">
<meta property="og:site_name" content="Bodrum Hurdacım">
<meta property="og:locale" content="tr_TR">
<meta property="og:image" content="{SITE}{og_img}">
<meta name="twitter:card" content="summary_large_image">
{IKON}
{FONT_ONYUK}
<link rel="preconnect" href="https://cdnjs.cloudflare.com">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<link rel="stylesheet" href="{ic('assets/site.css', onek)}?v={SURUM}">
{ldjson}
</head>
<body>
<header class="header scrolled" id="header">
  <div class="container">
    <nav class="nav">
      <a href="{ic('', onek)}" class="logo" aria-label="Bodrum Hurdacım anasayfa">
        <div class="logo-icon"><i class="fas fa-recycle"></i></div>
        <div class="logo-text"><span class="logo-name">Bodrum Hurdacım</span><span class="logo-tagline">Yerinde Nakit Ödeme</span></div>
      </a>
      <ul class="nav-menu" id="navMenu">
        <li><a href="{ic('', onek)}" class="nav-link">Anasayfa</a></li>
        <li><a href="{ic('#hizmetler', onek)}" class="nav-link">Hizmetler</a></li>
        <li><a href="{ic('bodrum-mahalleleri/', onek)}" class="nav-link">Mahalleler</a></li>
        <li><a href="{ic('bodrum-hurda-fiyatlari/', onek)}" class="nav-link">Hurda Fiyatları</a></li>
        <li><a href="{ic('hurda-satmadan-once/', onek)}" class="nav-link">Bilmeniz Gerekenler</a></li>
        <li><a href="{ic('#iletisim', onek)}" class="nav-link">İletişim</a></li>
        <li><a href="tel:{TEL}" class="nav-link nav-cta is-call"><i class="fas fa-phone-alt"></i><span>Hemen Ara</span></a></li>
      </ul>
      <button class="menu-toggle" id="menuToggle" aria-label="Menüyü Aç/Kapat" aria-expanded="false" aria-controls="navMenu"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>
<main>
"""

def son(onek, M, wa_metin="Merhaba, hurda alımı için bilgi almak istiyorum."):
    one_cikan = ["bitez", "gumbet", "konacik", "yalikavak", "turgutreis", "ortakent-yahsi", "torba", "gumusluk", "mumcular", "golturkbuku"]
    ad = {m["slug"]: m["ad"] for m in M}
    lis = "".join(f'<li><a href="{ic(s + "-hurdaci/", onek)}">{e(ad[s])} Hurdacı</a></li>' for s in one_cikan if s in ad)
    wa = wa_link(wa_metin)
    return f"""</main>
<section class="cta-banner">
  <div class="container">
    <div class="cta-content">
      <h2>Hurdanız <span class="accent">Bugün</span> Paraya Dönsün</h2>
      <p>Bir telefon yeterli: kilo fiyatını söyleyelim, gelip yerinde tartalım, parayı yüklemeden önce elden ödeyelim.</p>
      <div class="cta-actions">
        <a href="tel:{TEL}" class="btn btn-primary is-call" aria-label="Hemen ara: {TEL_G}"><i class="fas fa-phone-alt"></i><span>{TEL_G}</span></a>
        <a href="{wa}" target="_blank" rel="noopener" class="btn btn-whatsapp"><i class="fab fa-whatsapp"></i><span>Fotoğraf Gönder</span></a>
      </div>
    </div>
  </div>
</section>
<footer class="footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col footer-about">
        <div class="footer-logo"><div class="logo-icon"><i class="fas fa-recycle"></i></div>
          <div class="logo-text"><span class="logo-name">Bodrum Hurdacım</span><span class="logo-tagline">Yerinde Nakit Ödeme</span></div></div>
        <p>Bodrum'un tüm mahallelerinde hurda bakır, demir, çelik, alüminyum, kablo, beyaz eşya, klima, motor ve jeneratör alımı. Telefonda net fiyat, damgalı kantarla yerinde tartım, yükleme öncesi nakit ödeme.</p>
        <div class="contact-social">
          <a href="https://wa.me/{WA}" target="_blank" rel="noopener" aria-label="WhatsApp"><i class="fab fa-whatsapp"></i></a>
          <a href="tel:{TEL}" aria-label="Telefon"><i class="fas fa-phone-alt"></i></a>
        </div>
      </div>
      <div class="footer-col">
        <h4>Hızlı Erişim</h4>
        <ul class="footer-links">
          <li><a href="{ic('', onek)}">Anasayfa</a></li>
          <li><a href="{ic('bodrum-mahalleleri/', onek)}">Tüm Mahalleler</a></li>
          <li><a href="{ic('bodrum-hurda-fiyatlari/', onek)}">Bodrum Hurda Fiyatları</a></li>
          <li><a href="{ic('hurda-satmadan-once/', onek)}">Hurda Satmadan Önce</a></li>
          <li><a href="{ic('#hurda-cesitleri', onek)}">Hurda Çeşitleri</a></li>
          <li><a href="{ic('#sss', onek)}">SSS</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h4>Mahalleler</h4>
        <ul class="footer-links">{lis}<li><a href="{ic('bodrum-mahalleleri/', onek)}">Tüm mahalleler →</a></li></ul>
      </div>
      <div class="footer-col">
        <h4>İletişim</h4>
        <div class="footer-contact-item"><i class="fas fa-map-marker-alt"></i><span>Bodrum merkez ve tüm mahalleler<br>Muğla</span></div>
        <div class="footer-contact-item"><i class="fas fa-phone-alt"></i><a href="tel:{TEL}" style="color:rgba(255,255,255,.75)">{TEL_G}</a></div>
        <div class="footer-contact-item"><i class="fas fa-envelope"></i><a href="mailto:{MAIL}" style="color:rgba(255,255,255,.75)">{MAIL}</a></div>
        <div class="footer-contact-item"><i class="fas fa-clock"></i><span>Her gün 08:00 - 20:00</span></div>
      </div>
    </div>
    <div class="footer-bottom">
      <div>© 2026 Bodrum Hurdacım. Tüm hakları saklıdır.</div>
      {_w4_tam('html.w4i-gorunur #onlineToast{opacity:0!important;visibility:hidden!important;pointer-events:none!important}', True)}
    </div>
  </div>
</footer>
<div class="floating-buttons">
  <a href="{wa}" target="_blank" rel="noopener" class="float-btn float-whatsapp" aria-label="WhatsApp"><i class="fab fa-whatsapp"></i><span class="tooltip">WhatsApp ile Yaz</span></a>
  <a href="tel:{TEL}" class="float-btn float-call is-call" aria-label="Telefon"><i class="fas fa-phone-alt"></i><span class="tooltip">Hemen Ara</span></a>
  <button class="float-btn scroll-top" id="scrollTop" aria-label="Yukarı Çık"><i class="fas fa-arrow-up"></i></button>
</div>
<script src="{ic('assets/site.js', onek)}?v={SURUM}" defer></script>
</body>
</html>
"""

def ld(*objs):
    return "\n".join('<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>" for o in objs)

def breadcrumb(*parcalar):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": ad, "item": url} for i, (ad, url) in enumerate(parcalar)]}

def faq_ld(sss):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q["s"], "acceptedAnswer": {"@type": "Answer", "text": q["c"]}} for q in sss]}

def faq_html(sss):
    out = []
    for i, q in enumerate(sss):
        a = " active" if i == 0 else ""
        out.append(f"""<div class="faq-item{a}"><button class="faq-question" aria-expanded="{'true' if i == 0 else 'false'}"><span>{e(q['s'])}</span><span class="icon"><i class="fas fa-plus"></i></span></button>
<div class="faq-answer"><div class="faq-answer-inner">{e(q['c'])}</div></div></div>""")
    return '<div class="faq-list">' + "\n".join(out) + "</div>"

def wa_link(metin):
    import urllib.parse
    return "https://wa.me/" + WA + "?text=" + urllib.parse.quote(metin)

# ---------------------------------------------------------------- görsel eşleme
GORSEL = [  # (anahtar kelimeler, dosya, alt başlık)
    (["bakır", "bakir", "tesisat"], "hurda-bakir-alimi.webp", "Hurda bakır"),
    (["kablo"], "hurda-kablo-alimi.webp", "Hurda kablo"),
    (["alüminyum", "aluminyum", "doğrama", "dograma", "profil", "panjur", "korkuluk"], "hurda-profil-alimi.webp", "Alüminyum ve profil"),
    (["jant"], "hurda-aluminyum-jant-alimi.webp", "Alüminyum jant"),
    (["klima"], "hurda-klima-alimi.webp", "Hurda klima"),
    (["buzdolabı", "beyaz eşya", "çamaşır", "bulaşık", "fırın"], "hurda-beyaz-esya-alimi.webp", "Beyaz eşya"),
    (["su motoru", "pompa", "dalgıç", "sulama"], "hurda-su-motoru-alimi.webp", "Su motoru ve pompa"),
    (["jeneratör", "jenerator", "kompresör"], "hurda-jenarator-alimi.webp", "Jeneratör ve kompresör"),
    (["radyatör", "petek", "kombi", "kalorifer"], "hurda-radyator-alimi.webp", "Radyatör ve petek"),
    (["demir", "inşaat", "sac", "pergola", "iskele", "sera", "traktör", "zirai"], "hurda-demir-alimi.webp", "Hurda demir"),
    (["paslanmaz", "çelik", "celik", "mutfak", "davlumbaz"], "hurda-celik-alimi.webp", "Paslanmaz ve çelik"),
    (["pirinç", "kovan", "musluk", "batarya"], "hurda-kovan-alimi.webp", "Pirinç ve sarı"),
    (["motor", "tekne"], "hurda-buzdolabi-motoru-alimi.webp", "Motor hurdası"),
    (["tabela"], "hurda-aluminyum-tabela-alimi.webp", "Alüminyum tabela"),
    (["tel"], "hurda-tel-alimi.webp", "Hurda tel"),
    (["plastik", "pvc", "bidon"], "hurda-plastik-alimi.webp", "Hurda plastik"),
]
def gorseller(kalemler, slug):
    sec_, gor = [], set()
    for k in kalemler:
        kl = tr_lower(k)
        for anahtar, dosya, alt in GORSEL:
            if dosya not in gor and any(a in kl for a in anahtar):
                sec_.append((dosya, k)); gor.add(dosya); break
    for anahtar, dosya, alt in GORSEL:  # en az 4 görsel
        if len(sec_) >= 4: break
        if dosya not in gor: sec_.append((dosya, alt)); gor.add(dosya)
    return sec_[:6]

# ---------------------------------------------------------------- mahalle sayfası
def mesafe(a, b):
    if None in (a.get("lat"), a.get("lng"), b.get("lat"), b.get("lng")): return 999
    return math.hypot((a["lat"] - b["lat"]) * 111, (a["lng"] - b["lng"]) * 89)

def mahalle_sayfasi(m, M, K):
    onek = "/"
    ad, ek, slug = m["ad"], m["ek"], m["slug"]
    url = f"{SITE}{slug}-hurdaci/"
    harita = {x["slug"]: x for x in M}
    komsu = [harita[k] for k in m["komsular"] if k in harita]
    # komşulara ek olarak koordinata göre en yakın 4 mahalle (ağ sıklığı)
    yakin = [x for x in sorted(M, key=lambda x: mesafe(m, x)) if x["slug"] != slug and x not in komsu][:4]
    ayni_bolge = [x for x in M if x["bolge"] == m["bolge"] and x["slug"] != slug]

    title = f"{ad} Hurdacı - Bodrum Hurdacım | {ad} Hurda Alımı"
    if len(title) > 62: title = f"{ad} Hurdacı - Bodrum Hurdacım"
    # description: düz cümle, <=160 karakter, hedef kelime ("{ad} hurdacı") 2 kez; uzun adlarda kısa kalıba düşer
    desc = next(d for d in (
        f"{ad} hurdacı olarak adresinize geliyoruz; bakır, demir, alüminyum, kablo ve beyaz eşyayı yerinde tartıp nakit ödüyoruz. {ad} hurdacı telefon: {TEL_G}",
        f"{ad} hurdacı olarak adresinize geliyoruz; bakır, demir, kablo ve beyaz eşyayı yerinde tartıp nakit ödüyoruz. {ad} hurdacı telefon: {TEL_G}",
        f"{ad} hurdacı olarak adresinize geliyor, hurdanızı yerinde tartıp nakit ödüyoruz. {ad} hurdacı telefon: {TEL_G}",
    ) if len(d) <= 160)
    wa = wa_link(f"Merhaba, {ek['de']} hurdam var. Fotoğraf ve konum gönderiyorum, fiyat alabilir miyim?")

    # --- genel bloklar: varyantlı
    lead = sec(slug, [
        f"{m['konum']}. {ek['de']} evinizde, bahçenizde, iş yerinizde ya da şantiyenizde duran hurdayı kendi aracımızla gelip alıyoruz. Kilo fiyatını telefonda söylüyor, yerinde damgalı kantarla tartıyor, parayı yüklemeden önce elden ödüyoruz.",
        f"{m['konum']}. Hurdanızı bir yere taşımanıza gerek yok: {ek['e']} biz geliyoruz. Fiyatı gelmeden önce net söylüyor, tartımı gözünüzün önünde yapıyor, ödemeyi hurda araca yüklenmeden önce nakit yapıyoruz.",
        f"{m['konum']}. {ek['de']} hurda bakır, demir, alüminyum, kablo, beyaz eşya ve klima alıyoruz. Söküm ve nakliye bizden; söylediğimiz kilo fiyatı yerinde değişmez, para yüklemeden önce elinize geçer.",
    ], "lead")
    tel_p = sec(slug, [
        f"{ad} hurdacı telefon numaramız <strong>{TEL_G}</strong>. Aynı numara WhatsApp hattımızdır. Aradığınızda hurdanın cinsini (bakır, demir, alüminyum, kablo, beyaz eşya…) ve yaklaşık miktarını söylemeniz yeterli; kilo fiyatını o an net olarak bildiriyoruz.",
        f"{ek['de']} bize ulaşmanın en hızlı yolu <strong>{TEL_G}</strong> numarası. Telefonda size iki şey soruyoruz: hurdanın cinsi ve yaklaşık miktarı. Gerisini biz planlıyoruz; fiyatı söylüyor, geliş saatini veriyoruz.",
        f"Numaramız <strong>{TEL_G}</strong>; hem arama hem WhatsApp için aynı hat. {ek['de']} hurdanız için aradığınızda fiyatı adres tarifinden önce söylüyoruz. Söylediğimiz fiyat, ödediğimiz fiyattır.",
    ], "tel")
    nerede_p = sec(slug, [
        f"Kısa cevap: hurdalığa gitmenize gerek yok. {ek['de']} hurdası olan biri için en pratik yol, hurdayı araca yükleyip bir depo aramak değil; bir telefonla hurdacının adrese gelmesidir. Biz Bodrum'un bütün mahallelerine kendi aracımızla gidiyor, hurdayı bulunduğu yerde tartıyoruz.",
        f"{ek['de']} hurdalık arayan çoğu kişi aslında şunu soruyor: \"Bu hurdayı kime, nasıl veririm?\" Cevabı basit: hurdanızı taşımayın, bizi arayın. Adresinize geliyor, sökülmesi gereken bir şey varsa söküyor, tartıp parasını orada ödüyoruz.",
        f"Hurdayı bir hurdalığa götürmek; araç bulmak, yüklemek, yolda vakit kaybetmek demek. {ek['de']} bunun hiçbirine gerek yok. Biz hurdanın olduğu yere geliyoruz: ev, bahçe, depo, şantiye ya da tekne çekek yeri fark etmez.",
    ], "nerede")
    yakin_p = sec(slug, [
        f"\"{ek['de']} en yakın hurdacı\" diye aradığınızda size en yakın olan, size gelen hurdacıdır. Bizi tavsiye etmemizin sebebi basit: adres sormuyor, adrese gidiyoruz. Haritada kaç kilometre uzakta olduğumuzun bir önemi kalmıyor; hurda sizin kapınızda tartılıyor.",
        f"En yakın hurdacıyı bulmak için harita taramanıza gerek yok. Bizim adresimiz, sizin adresiniz: {ek['e']} geliyor, hurdayı yerinde tartıyor, parayı elden veriyoruz. Bu yüzden {ek['de']} \"en yakın hurdacı\" arayanlara bizi tavsiye ediyoruz.",
        f"Yakınlık, depo uzaklığıyla değil hurdacının size ne kadar sürede geldiğiyle ölçülür. {ek['de']} hurdanız için bizi aradığınızda adresinizi rota planımıza ekliyor, size net bir saat veriyoruz. Yükleme, tartım ve ödeme sizin kapınızda yapılır.",
    ], "yakin")
    fiyat_p = sec(slug, [
        f"Bodrum {ad} hurda fiyatları sabit bir listeye bağlı değildir; günlük değişir. Bakır ve alüminyum fiyatı dünya metal borsasındaki hareketi, demir ve çelik ise çelik fabrikalarının hurda alım fiyatlarını takip eder. Bu yüzden sitemize bir fiyat tablosu koymuyoruz: bugün yazdığımız rakam yarın yanlış olur.",
        f"{ek['de']} hurdanızın kilo fiyatını üç şey belirler: hurdanın cinsi, temizliği ve o günün piyasası. Bakır ve alüminyum dünya borsasıyla, demir ve çelik yurt içi çelik fabrikalarının alım fiyatlarıyla birlikte hareket eder. Sabit fiyat yazan bir liste, iki gün sonra ya sizi ya bizi yanıltır.",
        f"Bodrum {ad} hurda fiyatları her gün yeniden oluşur. Bakırın ve alüminyumun kilo fiyatı uluslararası borsalara, demirin fiyatı çelik fabrikalarının hurda talebine göre değişir. Biz bu yüzden fiyatı yazılı listeyle değil, aradığınız günün piyasasıyla telefonda söylüyoruz.",
    ], "fiyat")

    kal = gorseller(m["kalemler"], slug)
    kal_html = "".join(f'<figure><img src="{ic("images/k/" + d, onek)}" alt="{e(ad)} {e(tr_lower(t))} alımı" width="620" height="350" loading="lazy" decoding="async"><figcaption>{e(t)}</figcaption></figure>' for d, t in kal)
    kalem_li = "".join(f"<li>{e(k)}</li>" for k in m["kalemler"])
    semt = ""
    if m.get("semtler"):
        semt = f"<p>{e(ek['de'])} ve çevresinde hizmet verdiğimiz yerlerden bazıları: <strong>{e(', '.join(m['semtler']))}</strong>.</p>"
    kaynaklar = m.get("kaynaklar") or []
    kaynak_html = ""
    if kaynaklar:
        kaynak_html = '<p class="kaynak">Kaynak: ' + " · ".join(
            f'<a href="{e(k["url"])}" target="_blank" rel="noopener">{e(k["ad"])}</a>' for k in kaynaklar) + "</p>"

    def kart(x):
        return f'<a href="{ic(x["slug"] + "-hurdaci/", onek)}"><strong>{e(x["ad"])} Hurdacı</strong><small>{e(x["konum"])}</small></a>'
    komsu_html = "".join(kart(x) for x in komsu)
    yakin_html = "".join(f'<a class="yakin" href="{ic(x["slug"] + "-hurdaci/", onek)}">{e(x["ad"])}</a>' for x in yakin)
    bolge_html = "".join(f'<a href="{ic(x["slug"] + "-hurdaci/", onek)}">{e(x["ad"])} hurdacı</a>' for x in ayni_bolge)

    lme = K.get("lme_bakir", {}).get("url") or "https://www.lme.com/en/metals/non-ferrous/lme-copper"
    fiyat_tablo = f"""<div class="tablo-sar"><table>
<thead><tr><th>Hurda cinsi</th><th>Fiyatı ne belirler?</th><th>{e(ek['de'])} pratik not</th></tr></thead><tbody>
<tr><td>Bakır (kalın, ince, boru)</td><td>Dünya bakır borsası; lehim, boya, pirinç karışımı</td><td>Tesisat bakırını sökerken rakor ve vanaları ayrı tutarsanız ayrı tartılır.</td></tr>
<tr><td>Kablo</td><td>İçindeki bakır/alüminyum oranı</td><td>Oranı yerinde birlikte belirleriz; kabloyu yakmayın, değeri düşer ve zararlıdır.</td></tr>
<tr><td>Alüminyum (doğrama, jant, profil)</td><td>Dünya alüminyum borsası; boyalı-boyasız, demir parça</td><td>Boyalı ve boyasız alüminyum ayrı fiyatlandırılır.</td></tr>
<tr><td>Demir ve çelik</td><td>Çelik fabrikalarının hurda alım fiyatı; kalınlık, temizlik</td><td>Demirde genelde 100 kg üzeri için geliyoruz; azsa komşu adreslerle birleştiriyoruz.</td></tr>
<tr><td>Beyaz eşya, klima, kombi</td><td>İçindeki metal (bakır boru, motor, sac) miktarı</td><td>Klima ve kombi sökümü ücretsizdir; sökümü ekibimiz yapar.</td></tr>
</tbody></table></div>"""

    genel_sss = [
        {"s": f"{ek['de']} hurdacı adrese geliyor mu?",
         "c": f"Evet. {ek['de']} evinize, bahçenize, iş yerinize ya da şantiyenize kendi aracımızla geliyoruz. Hurdayı yerinde damgalı kantarla tartıyor, yüklemeden önce nakit ödüyoruz. Nakliye için ücret almıyoruz."},
        {"s": f"{ad} hurdacı telefon numarası nedir?",
         "c": f"{TEL_G}. Aynı numaradan WhatsApp ile de yazabilirsiniz. Hurdanın fotoğrafını ve konumunuzu gönderirseniz kilo fiyatını gelmeden önce bildiririz. Her gün 08:00 ile 20:00 arası ulaşabilirsiniz."},
        {"s": f"Bodrum {ad} hurda fiyatları ne kadar?",
         "c": "Fiyat günlük değişir; hurdanın cinsine, temizliğine ve o günün piyasasına göre belirlenir. Bakır ve alüminyum dünya borsasını, demir çelik fabrikalarının alım fiyatını takip eder. Kilo fiyatını telefonda net söylüyoruz ve yerinde düşürmüyoruz."},
    ]
    sss = m["sss"] + genel_sss

    ldj = ld(
        breadcrumb(("Anasayfa", SITE), ("Bodrum Mahalleleri", SITE + "bodrum-mahalleleri/"), (f"{ad} Hurdacı", url)),
        {"@context": "https://schema.org", "@type": "Service", "@id": url + "#hizmet", "name": f"{ad} Hurda Alımı",
         "serviceType": "Hurda alımı", "url": url, "provider": {"@id": SITE + "#business"},
         "areaServed": {"@type": "Place", "name": f"{ad}, Bodrum, Muğla",
                        **({"geo": {"@type": "GeoCoordinates", "latitude": m["lat"], "longitude": m["lng"]}} if m.get("lat") else {})},
         "availableChannel": {"@type": "ServiceChannel", "servicePhone": {"@type": "ContactPoint", "telephone": "+90-530-121-35-51", "contactType": "customer service", "availableLanguage": "tr"}}},
        faq_ld(sss),
    )

    govde = f"""
<section class="ph">
  <div class="container">
    <nav class="bc" aria-label="Sayfa yolu"><a href="{ic('', onek)}">Anasayfa</a><span>›</span><a href="{ic('bodrum-mahalleleri/', onek)}">Bodrum Mahalleleri</a><span>›</span>{e(ad)} Hurdacı</nav>
    <div class="ph-ust"><i class="fas fa-map-marker-alt"></i> Bodrum · {e(m['bolge'])}{' · eski belde adı' if m.get('resmi_mahalle') is False else ''}</div>
    <h1>{e(ek['de'])} <em>Hurdacı</em> mı Arıyorsunuz?</h1>
    <p class="lead">{e(lead)}</p>
    <div class="ph-cta">
      <a href="tel:{TEL}" class="btn btn-primary is-call"><i class="fas fa-phone-alt"></i><span>{TEL_G}</span></a>
      <a href="{e(wa)}" target="_blank" rel="noopener" class="btn btn-whatsapp"><i class="fab fa-whatsapp"></i><span>Fotoğraf + Konum Gönder</span></a>
    </div>
    <div class="ph-rozet"><span><i class="fas fa-hand-holding-usd"></i>Yükleme öncesi nakit</span><span><i class="fas fa-balance-scale"></i>Damgalı kantar</span><span><i class="fas fa-truck"></i>Ücretsiz nakliye</span><span><i class="fas fa-tools"></i>Ücretsiz söküm</span></div>
  </div>
</section>

<section class="ic" id="hurdaci">
  <div class="container iki">
    <div>
      <h2>{e(ad)} Hurdacı - Bodrum Hurdacım</h2>
      {''.join(f'<p>{e(p)}</p>' for p in m['hurda'])}
      <h3>{e(ek['de'])} en çok aldığımız hurdalar</h3>
      <ul class="liste">{kalem_li}</ul>
    </div>
    <div>
      <img src="{ic('images/k/' + sec(slug, ['bodrum-hurdaci.webp', 'bodrum-hurdaci2.webp', 'bodrum-hurda-alim.webp'], 'img'), onek)}" alt="{e(ad)} hurda alımı - Bodrum Hurdacım aracı" width="900" height="600" loading="eager" fetchpriority="high">
      <div class="kutu" style="margin-top:18px"><h3><i class="fas fa-lightbulb" style="color:var(--accent)"></i> {e(ad)} için küçük bir tavsiye</h3><p>{e(m['ipucu'])}</p></div>
    </div>
  </div>
</section>

<section class="ic" id="telefon">
  <div class="container">
    <h2>{e(ad)} Hurdacı Telefon Numarası</h2>
    <p>{tel_p}</p>
    <a class="tel-buyuk is-call" href="tel:{TEL}"><i class="fas fa-phone-alt"></i>{TEL_G}</a>
    <ol class="adimlar">
      <li><strong>Arayın ya da yazın.</strong> Hurdanın cinsini ve yaklaşık miktarını söyleyin.</li>
      <li><strong>Fotoğraf ve konum gönderin.</strong> WhatsApp'tan birkaç fotoğraf yeter; kilo fiyatını gelmeden önce söyleriz.</li>
      <li><strong>Yerinde tartım.</strong> Damgalı kantarla, gözünüzün önünde tartar, hesabı açık gösteririz. İsterseniz kantar fişi veririz.</li>
      <li><strong>Önce para, sonra yükleme.</strong> Ödeme hurda araca yüklenmeden önce elden yapılır, alan süpürülüp teslim edilir.</li>
    </ol>
  </div>
</section>

<section class="ic" id="iletisim-{slug}">
  <div class="container iki">
    <div>
      <h2>Bodrum {e(ad)} Hurdacı İletişim</h2>
      <p>{e(m['ulasim'])}</p>
      <p>Toplu işlerde (otel, site, şantiye, işletme) faturalı çalışıyor, ödemeyi isterseniz havale/EFT ile yapıyoruz. Tonajlı işlerde sahaya konteyner bırakıp dolduğunda alıyoruz; ağır parçalar için vinçli araç getiriyoruz.</p>
      {semt}
    </div>
    <div class="kutu">
      <h3>İletişim bilgileri</h3>
      <ul class="liste">
        <li>Telefon: <a class="ilink is-call" href="tel:{TEL}">{TEL_G}</a></li>
        <li>WhatsApp: <a class="ilink" href="{e(wa)}" target="_blank" rel="noopener">{TEL_G}</a></li>
        <li>E-posta: <a class="ilink" href="mailto:{MAIL}">{MAIL}</a></li>
        <li>Çalışma saatleri: her gün 08:00 - 20:00</li>
        <li>Hizmet bölgesi: {e(ad)} ve Bodrum'un tüm mahalleleri</li>
      </ul>
    </div>
  </div>
</section>

<section class="ic" id="hurdalik-nerede">
  <div class="container">
    <h2>{e(ek['de'])} Hurdalık Nerede?</h2>
    <p>{e(nerede_p)}</p>
    <p>Hurdayı kendiniz bir yere teslim etmek isterseniz: Bodrum Belediyesi'nin {kaynak_a(K, 'bodrum_atik_getirme_merkezi', 'Atık Getirme Merkezi')} Konacık'ta, Mareşal Fevzi Çakmak Caddesi'ndedir; metal, iri hacimli ve elektronik atıkları kabul eder. Oraya götürdüğünüz atık için para almazsınız. Biz ise hurdanızı adresinizden alıyor, tartıp bedelini nakit ödüyoruz. Beyaz eşya, klima ve akü gibi atıkların kurallarını <a class="ilink" href="{ic('hurda-satmadan-once/', onek)}">hurda satmadan önce bilmeniz gerekenler</a> sayfamızda resmi kaynaklarıyla özetledik.</p>
    <h3>{e(ad)} hakkında kısa bilgi</h3>
    {''.join(f'<p>{e(p)}</p>' for p in m['tanitim'])}
    {kaynak_html}
  </div>
</section>

<section class="ic" id="en-yakin">
  <div class="container">
    <h2>{e(ek['de'])} En Yakın Hurdacı Adresleri</h2>
    <p>{e(yakin_p)}</p>
    <h3>{e(ad)} çevresindeki mahallelerde de buradayız</h3>
    <div class="komsu">{komsu_html}</div>
    <p class="not">Yakındaki diğer mahalleler:</p>
    <div class="ag">{yakin_html}</div>
  </div>
</section>

<section class="ic" id="alim-yeri">
  <div class="container">
    <h2>{e(ad)} Hurda Alım Yeri</h2>
    <p>{e(ad)} hurda alım yeri, hurdanın bulunduğu yerdir. Kapı önü, bahçe, çatı, bodrum katı, depo ya da şantiye; aracımızın yanaşabildiği her noktada tartım yapıyoruz. Aracın giremediği dar sokak ve bahçe içlerinde malzemeyi ekibimiz elle taşıyor. Kattan indirme de bizden.</p>
    <div class="kalem">{kal_html}</div>
    <p>Listede görmediğiniz bir malzeme mi var? Pirinç, kurşun, çinko, akü, paslanmaz ve karışık metal hurdası da alıyoruz. Tüm çeşitleri <a class="ilink" href="{ic('#hurda-cesitleri', onek)}">anasayfadaki hurda çeşitleri</a> bölümünde görebilirsiniz.</p>
  </div>
</section>

<section class="ic" id="fiyatlar">
  <div class="container">
    <h2>Bodrum {e(ad)} Hurda Fiyatları</h2>
    <p>{e(fiyat_p)}</p>
    {fiyat_tablo}
    <p>Fiyatın nasıl oluştuğunu, borsanın hurdaya nasıl yansıdığını ve fiyatınızı yükseltmek için neler yapabileceğinizi <a class="ilink" href="{ic('bodrum-hurda-fiyatlari/', onek)}">Bodrum hurda fiyatları</a> sayfamızda ayrıntılı anlattık. Dünya bakır fiyatını merak ederseniz <a class="ilink" href="{e(lme)}" target="_blank" rel="noopener">Londra Metal Borsası (LME)</a> sayfasından takip edebilirsiniz.</p>
  </div>
</section>

<section class="ic" id="sss">
  <div class="container">
    <h2>{e(ad)} Hurdacı Hakkında Sorular</h2>
    {faq_html(sss)}
  </div>
</section>

<section class="ic" id="bolge">
  <div class="container">
    <h2>{e(m['bolge'])} Bölgesinde Hurda Alımı</h2>
    <p>{e(ad)}, Bodrum'un {e(m['bolge'].lower() if m['bolge'] != 'Merkez' else 'merkez')} bölgesindeki mahallelerden biri. Aynı bölgedeki diğer mahallelere de aynı gün içinde geliyoruz.</p>
    <div class="ag">{bolge_html}</div>
    <p><a class="ilink" href="{ic('bodrum-mahalleleri/', onek)}">Bodrum'un tüm mahallelerini harita üzerinde görün →</a></p>
  </div>
</section>
"""
    return bas(title, desc, url, onek, ldj) + govde + son(onek, M, f"Merhaba, {ek['de']} hurdam var.")

# ---------------------------------------------------------------- hub: mahalleler
def harita_svg(M, onek):
    pts = [m for m in M if m.get("lat") and m.get("lng")]
    if not pts: return ""
    la = [m["lat"] for m in pts]; lo = [m["lng"] for m in pts]
    a0, a1, o0, o1 = min(la), max(la), min(lo), max(lo)
    W, H, P = 900, int(900 * ((a1 - a0) * 111) / max((o1 - o0) * 89, 0.01)) + 80, 40
    def xy(m): return (P + (m["lng"] - o0) / (o1 - o0 or 1) * (W - 2 * P), P + (a1 - m["lat"]) / (a1 - a0 or 1) * (H - 2 * P))
    g = []
    for m in pts:
        x, y = xy(m)
        g.append(f'<a href="{ic(m["slug"] + "-hurdaci/", onek)}" aria-label="{e(m["ad"])} hurdacı"><circle cx="{x:.0f}" cy="{y:.0f}" r="6"/><text x="{x + 8:.0f}" y="{y + 3:.0f}">{e(m["ad"])}</text></a>')
    return f'<div class="harita"><svg viewBox="0 0 {W} {H}" role="img" aria-label="Bodrum mahalleleri haritası">{"".join(g)}</svg></div><p class="not">Noktalar mahalle merkezlerinin yaklaşık konumudur; tıklayarak mahalle sayfasına gidebilirsiniz.</p>'

def hub(M):
    onek, url = "/", SITE + "bodrum-mahalleleri/"
    blok = []
    for b in BOLGE_SIRA:
        xs = sorted([m for m in M if m["bolge"] == b], key=lambda m: tr_lower(m["ad"]).translate(str.maketrans("çğıöşü", "cgiosu")))
        if not xs: continue
        kartlar = "".join(f'<a href="{ic(m["slug"] + "-hurdaci/", onek)}"><strong>{e(m["ad"])} Hurdacı</strong><small>{e(m["konum"])}</small></a>' for m in xs)
        blok.append(f'<div class="bolge-blok"><h2>{e(b)} ({len(xs)} mahalle)</h2><div class="komsu">{kartlar}</div></div>')
    liste = {"@context": "https://schema.org", "@type": "ItemList", "name": "Bodrum mahallelerinde hurda alımı",
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"{m['ad']} Hurdacı", "url": f"{SITE}{m['slug']}-hurdaci/"} for i, m in enumerate(M)]}
    title = "Bodrum Mahalleleri Hurdacı | 56 Mahallede Hurda Alımı"
    desc = f"Bodrum mahalleleri hurdacı sayfaları: 56 mahallede yerinde tartım, yükleme öncesi nakit. Bodrum mahalleleri listesinden mahallenizi seçin. {TEL_G}"
    govde = f"""
<section class="ph"><div class="container">
  <nav class="bc" aria-label="Sayfa yolu"><a href="{ic('', onek)}">Anasayfa</a><span>›</span>Bodrum Mahalleleri</nav>
  <div class="ph-ust"><i class="fas fa-map"></i> 56 mahalle · tek numara</div>
  <h1>Bodrum'un <em>56 Mahallesinde</em> Hurda Alımı</h1>
  <p class="lead">Bodrum ilçesinde bugün 56 resmi mahalle var ve hepsine geliyoruz. 2015'te bölünen eski belde adları (Ortakent Yahşi, Yalı, Göltürkbükü) hâlâ yaygın kullanıldığı için onlara da birer bölge sayfası hazırladık. Aşağıda mahallenizi bulun; her sayfada o mahalleye özgü bilgiyi, oradan en çok aldığımız hurdaları ve size nasıl ulaştığımızı anlattık.</p>
  <div class="ph-cta"><a href="tel:{TEL}" class="btn btn-primary is-call"><i class="fas fa-phone-alt"></i><span>{TEL_G}</span></a></div>
</div></section>
<section class="ic"><div class="container">
  <h2>Mahallenizi Haritada Bulun</h2>
  {harita_svg(M, onek)}
</div></section>
<section class="ic"><div class="container">
  {''.join(blok)}
  <p class="kaynak">Mahalle listesi: <a href="https://tr.wikipedia.org/wiki/Bodrum,_Mu%C4%9Fla" target="_blank" rel="noopener">Vikipedi - Bodrum, Muğla</a>. Halk arasında kullanılan semt adları (Gümbet, Bağla, Karaincir, Kadıkalesi, Aspat…) ilgili mahalle sayfalarında geçer.</p>
</div></section>
"""
    ldj = ld(breadcrumb(("Anasayfa", SITE), ("Bodrum Mahalleleri", url)), liste)
    return bas(title, desc, url, onek, ldj) + govde + son(onek, M)

# ---------------------------------------------------------------- bilgi sayfaları
def kaynak_a(K, anahtar, metin=None):
    k = K.get(anahtar)
    if not k: return e(metin or "")
    return f'<a class="ilink" href="{e(k["url"])}" target="_blank" rel="noopener">{e(metin or k["ad"])}</a>'

def fiyat_sayfasi(M, K):
    onek, url = "/", SITE + "bodrum-hurda-fiyatlari/"
    title = "Bodrum Hurda Fiyatları - Kilo Fiyatı Nasıl Belirlenir?"
    desc = f"Bodrum hurda fiyatları bakır, alüminyum, demir, kablo ve beyaz eşyada neye göre değişir, anlattık. Güncel Bodrum hurda fiyatları için arayın: {TEL_G}"
    sss = [
        {"s": "Bodrum'da hurda bakırın kilosu ne kadar?", "c": "Bakırın kilo fiyatı her gün değişir; dünya bakır borsasını takip eder. Kalın, temiz bakır ince ve lehimli bakırdan daha değerlidir. Güncel fiyatı öğrenmek için bizi arayın ya da fotoğraf gönderin, o günün fiyatını net söyleyelim."},
        {"s": "Telefonda söylenen fiyat yerinde değişir mi?", "c": "Bizde değişmez. Hurdanın cinsini ve durumunu doğru tarif ettiyseniz söylediğimiz kilo fiyatı yerinde aynen uygulanır. \"Bu karışık çıktı\" deyip pazarlık açmak bizim çalışma şeklimiz değil."},
        {"s": "Hurda fiyatı neden her gün değişiyor?", "c": "Metal hurdası bir ham maddedir. Bakır ve alüminyum uluslararası borsalarda, demir ise çelik fabrikalarının hurda talebine göre fiyatlanır. Döviz kuru da fiyatı etkiler; bu yüzden sabit fiyat listesi kısa sürede geçerliliğini yitirir."},
        {"s": "Kabloyu soyarak mı satmalıyım?", "c": "Gerekmez. Kabloyu iç bakır oranına göre fiyatlandırıyoruz; oranı yerinde birlikte belirliyoruz. Kabloyu kesinlikle yakmayın: hem zehirli duman çıkar hem de bakırın değeri düşer."},
    ]
    govde = f"""
<section class="ph"><div class="container">
  <nav class="bc" aria-label="Sayfa yolu"><a href="{ic('', onek)}">Anasayfa</a><span>›</span>Bodrum Hurda Fiyatları</nav>
  <div class="ph-ust"><i class="fas fa-chart-line"></i> Fiyat rehberi</div>
  <h1>Bodrum <em>Hurda Fiyatları</em> Nasıl Belirlenir?</h1>
  <p class="lead">Sitemizde bir fiyat tablosu yok ve bu bilinçli bir tercih. Hurda fiyatı her gün değişiyor; bugün yazdığımız rakam yarın ya sizi ya bizi yanıltır. Bunun yerine fiyatın nasıl oluştuğunu anlatıyor, güncel fiyatı telefonda net söylüyoruz.</p>
  <div class="ph-cta"><a href="tel:{TEL}" class="btn btn-primary is-call"><i class="fas fa-phone-alt"></i><span>Bugünün fiyatı: {TEL_G}</span></a></div>
</div></section>
<section class="ic"><div class="container">
  <h2>Fiyatı Belirleyen 3 Şey</h2>
  <h3>1. Hurdanın cinsi</h3>
  <p>En değerli hurda bakırdır; ardından pirinç (sarı), alüminyum, paslanmaz, demir ve çelik gelir. Aynı yükün içinde birden fazla cins varsa her cinsi ayrı tartıp ayrı fiyatlandırıyoruz. Hepsini "karışık" sayıp tek ve düşük fiyattan almak bizim yöntemimiz değil.</p>
  <h3>2. Temizlik ve ayrıştırma</h3>
  <p>Üzerinde lehim, boya, plastik, demir vida ya da pirinç rakor olan bakır, temiz bakırdan daha düşük fiyat alır. Boyalı alüminyum boyasız alüminyumdan ucuzdur. Kablo, içindeki metal oranına göre fiyatlanır. Malzemeyi cinslerine göre ayırırsanız kazancınız artar; ayıramıyorsanız da sorun yok, ayırmayı yerinde biz yapıyoruz.</p>
  <h3>3. O günün piyasası</h3>
  <p>Bakır ve alüminyumun fiyatı uluslararası metal borsasındaki hareketle birlikte değişir. Dünya fiyatını {kaynak_a(K, 'lme_bakir', 'LME bakır')} ve {kaynak_a(K, 'lme_aluminyum', 'LME alüminyum')} sayfalarından izleyebilirsiniz. Demir ve çelik hurdasında ise belirleyici olan, yurt içindeki çelik fabrikalarının hurda talebidir. {e(K.get('bir_hurda_ithalat', {}).get('ozet', ''))} {kaynak_a(K, 'bir_hurda_ithalat', 'Kaynak: BIR')}</p>
</div></section>
<section class="ic"><div class="container">
  <h2>Hurda Cinslerine Göre Fiyat Notları</h2>
  <div class="tablo-sar"><table>
  <thead><tr><th>Cins</th><th>Değerini artıran</th><th>Değerini düşüren</th></tr></thead><tbody>
  <tr><td>Kalın bakır</td><td>Temiz, parlak, soyulmuş</td><td>Lehim, boya, yanık, karışık pirinç</td></tr>
  <tr><td>Bakır boru / tesisat</td><td>Rakor ve vanaların ayrılması</td><td>İçinde su, izolasyon köpüğü</td></tr>
  <tr><td>Kablo</td><td>Kalın kesit, yüksek bakır oranı</td><td>İnce data kablosu, yakılmış kablo</td></tr>
  <tr><td>Alüminyum doğrama</td><td>Camı, lastiği, demir aksamı sökülmüş</td><td>Cam ve fitil üzerinde</td></tr>
  <tr><td>Alüminyum jant</td><td>Lastiksiz, ağırlıksız</td><td>Lastikli, demir ağırlıklı</td></tr>
  <tr><td>Demir / çelik</td><td>Kalın, toplu, tonajlı</td><td>İnce sac, beton/toprak karışık</td></tr>
  <tr><td>Klima, beyaz eşya</td><td>Bütün halde (bakır boru, motor içinde)</td><td>Bakırı ve motoru önceden sökülmüş</td></tr>
  </tbody></table></div>
  <p class="not">Bu tablo genel bir yol göstericidir; kesin fiyatı malzemeyi gördükten (ya da fotoğrafını aldıktan) sonra söylüyoruz.</p>
</div></section>
<section class="ic"><div class="container">
  <h2>Mahallenize Göre Hurda Fiyatı Değişir mi?</h2>
  <p>Kilo fiyatı mahalleye göre değişmez; Bitez'de de Mumcular'da da aynı gün aynı cins hurdaya aynı fiyatı veririz. Değişen tek şey, uzak ve küçük miktarlı alımlarda geliş planıdır: az miktarda demir için komşu adresleri birleştirip rota oluşturuyoruz. Mahallenizin sayfasında o bölgeye özgü notları bulabilirsiniz.</p>
  <div class="ag">{''.join(f'<a href="{ic(m["slug"] + "-hurdaci/", onek)}">{e(m["ad"])} hurda fiyatları</a>' for m in M)}</div>
</div></section>
<section class="ic"><div class="container">
  <h2>Hurda Fiyatları Hakkında Sorular</h2>
  {faq_html(sss)}
</div></section>
"""
    ldj = ld(breadcrumb(("Anasayfa", SITE), ("Bodrum Hurda Fiyatları", url)), faq_ld(sss))
    return bas(title, desc, url, onek, ldj) + govde + son(onek, M)

def mevzuat_sayfasi(M, K):
    onek, url = "/", SITE + "hurda-satmadan-once/"
    title = "Hurda Satmadan Önce Bilmeniz Gerekenler | Bodrum Hurdacım"
    desc = "Hurda satmadan önce bilmeniz gerekenleri beyaz eşya, klima, akü ve kablo için resmi kaynaklarla özetledik. Hurda satmadan önce okunacak 5 pratik not da burada."
    bolumler = [
        ("atik_yonetimi", "Metal hurdası ve atık toplama", "Metal hurdası, mevzuatta geri kazanılabilir atık olarak geçer. Bu atıkları toplayan ve ayıran tesislerin çevre mevzuatına uygun çalışması gerekir."),
        ("aeee", "Beyaz eşya ve elektronik (AEEE)", "Çalışmayan buzdolabı, çamaşır makinesi, klima ve benzeri cihazlar 'atık elektrikli ve elektronik eşya' sayılır ve ayrı bir yönetmelikle düzenlenir."),
        ("florlu_sera_gazlari", "Klima sökümü ve soğutucu gaz", "Klimanın içindeki soğutucu gazın havaya salınmaması gerekir. Bu yüzden klima sökümünü işini bilen bir ekibe yaptırmak önemlidir."),
        ("atik_aku", "Atık akü ve piller", "Atık akü içindeki kurşun ve asit nedeniyle çöpe atılmamalıdır; atık akü ve piller için ayrı toplama sistemi vardır."),
        ("omrunu_tamamlamis_arac", "Hurda araçlar", "Ömrünü tamamlamış araçların kayıttan düşülmesi ve sökümü kendi yönetmeliğine tabidir; araç hurdası için ayrı bir süreç işler."),
        ("sifir_atik_metal", "Sıfır Atık ve geri kazanım", "Metal atıkların ayrı toplanması, Sıfır Atık yaklaşımının temel parçalarından biridir. Metal sonsuz kez geri dönüştürülebilen malzemelerdendir."),
        ("bodrum_atik_getirme_merkezi", "Bodrum Belediyesi Atık Getirme Merkezi", "Belediyenin iri hacimli atık ve atık toplama hizmetleri hakkında güncel bilgiyi resmi sitesinden alabilirsiniz."),
        ("mugla_bb_cevre", "Muğla Büyükşehir Belediyesi", "Muğla genelindeki atık yönetimi çalışmaları büyükşehir belediyesinin sorumluluğundadır."),
    ]
    parca = []
    for anahtar, bas_, yedek in bolumler:
        k = K.get(anahtar)
        if not k: continue
        alinti = f'<blockquote style="border-left:3px solid var(--accent);padding:6px 14px;margin:10px 0;color:var(--gray-700)">"{e(k["alinti"])}"</blockquote>' if k.get("alinti") else ""
        parca.append(f'<h3>{e(bas_)}</h3><p>{e(k.get("ozet") or yedek)}</p>{alinti}<p class="kaynak">Kaynak: <a href="{e(k["url"])}" target="_blank" rel="noopener">{e(k["ad"])}</a> ({e(k.get("kurum", ""))})</p>')
    sss = [
        {"s": "Çalışmayan buzdolabımı hurdacıya verebilir miyim?", "c": "Evet. Çalışmayan buzdolabı, çamaşır makinesi, fırın ve klimaları alıyoruz. Cihazları kattan indirme ve taşıma bizden; tartıp nakit ödüyoruz."},
        {"s": "Klimayı kendim söksem olur mu?", "c": "Tavsiye etmeyiz. İç ve dış ünite arasındaki boruda soğutucu gaz bulunur; yanlış sökümde gaz havaya karışır, bakır borular da zarar görür. Florlu Sera Gazlarına İlişkin Yönetmelik, gazın atmosfere salınmasını yasaklar. Klimanızı sökmeden önce bizi arayın, sökümü birlikte planlayalım."},
        {"s": "Kabloyu yakıp bakırını çıkarmak doğru mu?", "c": "Hayır. Kablo yakmak zehirli duman çıkarır, çevreye ve sağlığa zararlıdır; bakırın değeri de düşer. Kabloyu olduğu gibi verin, iç bakır oranına göre fiyatlandırıyoruz."},
    ]
    govde = f"""
<section class="ph"><div class="container">
  <nav class="bc" aria-label="Sayfa yolu"><a href="{ic('', onek)}">Anasayfa</a><span>›</span>Hurda Satmadan Önce</nav>
  <div class="ph-ust"><i class="fas fa-book"></i> Resmi kaynaklarla rehber</div>
  <h1>Hurda Satmadan Önce <em>Bilmeniz Gerekenler</em></h1>
  <p class="lead">Hurda satmak basit görünür: ara, tart, öde. Ama beyaz eşya, klima, akü ya da kablo söz konusu olduğunda bilmeniz gereken birkaç kural var. Bunları resmi kaynaklarıyla birlikte sade bir dille özetledik.</p>
</div></section>
<section class="ic"><div class="container">
  <h2>Mevzuat Ne Diyor?</h2>
  {''.join(parca)}
  <p class="not">Bu sayfa bilgilendirme amaçlıdır ve hukuki görüş değildir. Güncel ve bağlayıcı metin için bağlantı verilen resmi kaynakları esas alın.</p>
</div></section>
<section class="ic"><div class="container">
  <h2>Hurdanızın Değerini Korumak İçin 5 Pratik Not</h2>
  <ul class="liste">
    <li>Kabloyu yakmayın; olduğu gibi verin.</li>
    <li>Bakırı, pirinci ve alüminyumu mümkünse ayrı torbalara koyun; her cins ayrı fiyatlandırılır.</li>
    <li>Klima, kombi ve tesisat sökümünü bize bırakın; ücretsiz ve doğru sökülür.</li>
    <li>Fiyatı telefonda alın; yerinde fiyat değiştiren hurdacıya dikkat edin.</li>
    <li>Tartımı kendi gözünüzle görün; isterseniz kantar fişi isteyin.</li>
  </ul>
</div></section>
<section class="ic"><div class="container">
  <h2>Sık Sorulanlar</h2>
  {faq_html(sss)}
  <p style="margin-top:20px">Mahallenizde hurda alımı için: <a class="ilink" href="{ic('bodrum-mahalleleri/', onek)}">Bodrum'un tüm mahalleleri</a></p>
</div></section>
"""
    ldj = ld(breadcrumb(("Anasayfa", SITE), ("Hurda Satmadan Önce", url)), faq_ld(sss))
    return bas(title, desc, url, onek, ldj) + govde + son(onek, M)

def sayfa_404(M):
    onek = "/"
    govde = f"""<section class="ph"><div class="container"><h1>Sayfa <em>bulunamadı</em></h1>
<p class="lead">Aradığınız sayfa taşınmış ya da hiç olmamış olabilir. Hurdanız içinse doğru yerdesiniz: {TEL_G}</p>
<div class="ph-cta"><a href="/" class="btn btn-primary">Anasayfa</a><a href="/bodrum-mahalleleri/" class="btn btn-whatsapp">Mahalleler</a></div></div></section>"""
    h = bas("Sayfa bulunamadı | Bodrum Hurdacım", "Sayfa bulunamadı.", SITE, onek, "")
    h = h.replace('<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">', '<meta name="robots" content="noindex">')
    return h + govde + son(onek, M)

# ---------------------------------------------------------------- anasayfa ekleme
def anasayfa_ekle(M):
    yol = os.path.join(KOK, "index.html")
    s = open(yol, encoding="utf-8").read()
    gruplar = []
    for b in BOLGE_SIRA:
        xs = [m for m in M if m["bolge"] == b]
        if xs:
            gruplar.append(f'<h3>{e(b)}</h3><div class="ag">' + "".join(
                f'<a href="{m["slug"]}-hurdaci/">{e(m["ad"])} hurdacı</a>' for m in xs) + "</div>")
    blok = ('<!--MAH:BAS--><div class="mah-ana reveal"><h3>Bodrum\'un her mahallesi için ayrı sayfalarımız</h3>'
            '<p>Mahallenize özel bilgi, oradan en çok aldığımız hurdalar ve size nasıl ulaştığımız: '
            '<a href="bodrum-mahalleleri/" style="color:var(--primary-dark);font-weight:700;text-decoration:underline">tüm mahalleler ve harita</a>.</p>'
            + "".join(gruplar) + "</div><!--MAH:SON-->")
    if "<!--MAH:BAS-->" in s:
        s = re.sub(r"(?s)<!--MAH:BAS-->.*?<!--MAH:SON-->", lambda _: blok, s)
    else:
        # coverage bölümünün container'ı kapanmadan önce ekle
        i = s.find('<section class="section coverage"'); j = s.find("</section>", i)
        k = s.rfind("</div>", i, j)
        s = s[:k] + blok + "\n  " + s[k:]
    # her bölge sekmesinin kartına kendi sayfasının butonu
    s = re.sub(r"(?s)<!--MAH:T-->.*?<!--MAH:TSON-->", "", s)
    ad = {m["slug"]: m["ad"] for m in M}
    sekme = {"merkez": ("bodrum-mahalleleri/", "Bodrum merkez mahalleleri"), "ortakent": ("ortakent-yahsi-hurdaci/", "Ortakent Hurdacı sayfası")}
    for tab in re.findall(r'id="tab-([a-z]+)"', s):
        hedef, yazi = sekme.get(tab, (f"{tab}-hurdaci/", f"{ad.get(tab, tab)} Hurdacı sayfası"))
        if tab not in sekme and tab not in ad: continue
        i = s.find(f'id="tab-{tab}"'); j = s.find('<div class="district-keywords">', i); k = s.find("</div>", j) + 6
        btn = (f'<!--MAH:T--><a href="{hedef}" class="btn btn-primary" style="margin-top:18px">'
               f'<i class="fas fa-map-marker-alt"></i><span>{e(yazi)} →</span></a><!--MAH:TSON-->')
        s = s[:k] + btn + s[k:]
    # ek stil (anasayfa inline CSS'inde .ag/.mah-ana yok)
    st = "<!--MAH:CSS--><style>.mah-ana{margin-top:28px;padding:24px;background:#fff;border-radius:12px;box-shadow:0 2px 8px rgba(0,0,0,.08)}.mah-ana h3{font-family:'Poppins',sans-serif;font-size:1.1rem;color:#1e2a33;margin:14px 0 6px}.mah-ana .ag{display:flex;flex-wrap:wrap;gap:8px}.mah-ana .ag a{background:#f5f4f2;border:1px solid #e5e5e5;border-radius:9999px;padding:6px 13px;font-size:.88rem;font-weight:600;color:#1e2a33}.mah-ana .ag a:hover{border-color:#cf5c1a;color:#cf5c1a}</style><!--MAH:CSSSON-->"
    if "<!--MAH:CSS-->" in s: s = re.sub(r"(?s)<!--MAH:CSS-->.*?<!--MAH:CSSSON-->", lambda _: st, s)
    else: s = s.replace("</head>", st + "\n</head>", 1)
    # yazı tipi kuralları: ilk <style> bloğunun başında, işaretli (site.css'e de buradan kopyalanır)
    fc = "/*FONT:BAS*/" + FONT_CSS + "/*FONT:SON*/"
    if "/*FONT:BAS*/" in s: s = re.sub(r"(?s)/\*FONT:BAS\*/.*?/\*FONT:SON\*/", lambda _: fc, s)
    else: s = s.replace("<style>", "<style>\n" + fc, 1)
    # footer'a mahalleler + rehber linkleri (Hızlı Erişim listesinin sonuna)
    fl = ('<!--MAH:FT--><li><a href="bodrum-mahalleleri/">Tüm Mahalleler</a></li>'
          '<li><a href="bodrum-hurda-fiyatlari/">Bodrum Hurda Fiyatları</a></li>'
          '<li><a href="hurda-satmadan-once/">Hurda Satmadan Önce</a></li><!--MAH:FTSON-->')
    if "<!--MAH:FT-->" in s: s = re.sub(r"(?s)<!--MAH:FT-->.*?<!--MAH:FTSON-->", lambda _: fl, s)
    else: s = s.replace('<li><a href="#iletisim">İletişim</a></li>\n        </ul>', '<li><a href="#iletisim">İletişim</a></li>\n          ' + fl + '\n        </ul>', 1)
    return s

# ---------------------------------------------------------------- ana
def link_denetle(dosyalar):
    h = []
    for yol, icerik in dosyalar.items():
        taban = os.path.dirname(yol)
        for href in re.findall(r'(?:href|src)="([^"#?]+)', icerik):
            if href.startswith(("http", "tel:", "mailto:", "data:", "/")) or "wa.me" in href: continue
            hedef = os.path.normpath(os.path.join(KOK, taban, href))
            if href.endswith("/"): hedef = os.path.join(hedef, "index.html")
            if not (os.path.exists(hedef) or os.path.relpath(hedef, KOK) in dosyalar): h.append(f"{yol}: kırık {href}")
    return h

def main():
    M, K = yukle()
    h = denetle(M, K)
    if len(M) != 59: h.append(f"mahalle sayısı {len(M)} (59 olmalı)")
    if h: print("\n".join(h)); sys.exit(1)
    for m in M:
        if m["slug"] in ("yali", "ortakent-yahsi", "golturkbuku"): m["resmi_mahalle"] = False
    M.sort(key=lambda m: (BOLGE_SIRA.index(m["bolge"]), tr_lower(m["ad"])))
    dosyalar = {}
    for m in M: dosyalar[f"{m['slug']}-hurdaci/index.html"] = mahalle_sayfasi(m, M, K)
    dosyalar["bodrum-mahalleleri/index.html"] = hub(M)
    dosyalar["bodrum-hurda-fiyatlari/index.html"] = fiyat_sayfasi(M, K)
    dosyalar["hurda-satmadan-once/index.html"] = mevzuat_sayfasi(M, K)
    dosyalar["404.html"] = sayfa_404(M)
    dosyalar["index.html"] = anasayfa_ekle(M)
    # tekrar eden title/desc
    t = [re.search(r"<title>(.*?)</title>", v).group(1) for k, v in dosyalar.items()]
    if len(set(t)) != len(t): h.append("tekrar eden title")
    for k, v in dosyalar.items():
        d = html.unescape(re.search(r'<meta name="description" content="(.*?)">', v).group(1))
        if len(d) > 160 or "?" in d: h.append(f"{k}: description {len(d)} karakter / soru işareti")
    stil_js_kopyala(dosyalar["index.html"])
    h += link_denetle(dosyalar)
    if h: print("\n".join(h[:40])); sys.exit(1)
    for yol, icerik in dosyalar.items():
        tam = os.path.join(KOK, yol); os.makedirs(os.path.dirname(tam), exist_ok=True)
        open(tam, "w", encoding="utf-8").write(icerik)
    urls = [SITE] + [SITE + "bodrum-mahalleleri/", SITE + "bodrum-hurda-fiyatlari/", SITE + "hurda-satmadan-once/"] + [f"{SITE}{m['slug']}-hurdaci/" for m in M]
    open(os.path.join(KOK, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc><lastmod>{BUGUN}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    open(os.path.join(KOK, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
    print(f"tamam: {len(M)} mahalle + hub + 2 rehber + 404, sitemap {len(urls)} URL")

if __name__ == "__main__":
    main()
