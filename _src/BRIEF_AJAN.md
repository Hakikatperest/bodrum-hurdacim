# Bodrum Hurdacım — mahalle sayfası veri brief'i (ajanlar için)

Site: https://bodrumhurdacim.com.tr/ (tek sayfa; metni `/root/bodrumhurdaci_repo/index.html` içinde).
Bodrum'un 59 resmi mahallesinin her birine ayrı bir iç sayfa açılacak. Sen sana verilen mahallelerin
**verisini** üretiyorsun; HTML'i ben üretiyorum.

## Resmi 59 mahalle (tr.wikipedia "Bodrum, Muğla" sayfasından)
Akçaalan, Akyarlar, Bahçelievler, Bahçeyaka, Bitez, Cevat Şakir, Cumhuriyet, Çamarası, Çamlık, Çarşı, Çırkan,
Çiftlik, Çömlekçi, Dağbelen, Dereköy, Dirmil, Eskiçeşme, Farilya, Geriş, Gökpınar, Gölbaşı, Gölköy, Göltürkbükü,
Gümbet, Gümüşlük, Gündoğan, Gürece, Güvercinlik, İslamhaneleri, Karabağ, Karaova, Kemer, Kızılağaç, Konacık,
Koyunbaba, Kumbahçe, Kumköy, Küçükbük, Mazıköy, Mumcular, Müskebi, Ortakent Yahşi, Peksimet, Pınarlıbelen,
Sazköy, Tepecik, Tepecik Karaova, Torba, Turgutreis, Türkbükü, Türkkuyusu, Umurca, Yahşi, Yakaköy, Yalı,
Yalıkavak, Yeniköy, Yeniköy Karaova, Yokuşbaşı

Slug kuralı: küçük harf, Türkçe harf → ascii (ç→c ğ→g ı→i ö→o ş→s ü→u), boşluk → "-".
Örn. "Ortakent Yahşi" → `ortakent-yahsi`, "Tepecik Karaova" → `tepecik-karaova`, "Cevat Şakir" → `cevat-sakir`.

## Kesin kurallar
1. **Uydurma bilgi YOK.** Her yerel bilgi (konum, yön, komşuluk, karakter, tarihî/turistik unsur, yol adı) için
   gerçekten açtığın bir kaynağa dayan (WebSearch/WebFetch). Emin olmadığını YAZMA. Mesafeler "yaklaşık" ile.
   Güvenilir kaynak: tr.wikipedia, bodrum.bel.tr, mugla.bel.tr, mugla.gov.tr / bodrum.gov.tr, kulturportali.gov.tr,
   muze.gov.tr, TÜİK, ktb.gov.tr, saygın gazete arşivleri. Forum/emlak ilanı/AI içerik siteleri kaynak DEĞİL.
   Bir mahalle yeni kurulmuşsa (Bahçelievler, Cumhuriyet, Çamarası, Farilya, Gölbaşı, Türkkuyusu gibi — hangisinden
   ayrıldığını bul) bunu doğru anlat. Bir mahalle hakkında az bilgi varsa kısa tut ama doğru tut.
2. **İşletme iddiaları SADECE şunlar** (sitede yazanlar): 20 yılı aşkın tecrübe · kilo fiyatı gelmeden telefonda net
   söylenir, yerinde fiyat kırılmaz · damgalı kantarla gözünüzün önünde tartım, isteyene kantar fişi · para hurda
   araca yüklenmeden ÖNCE elden nakit · nakliye ve söküm (klima, kombi, tesisat, doğrama) ücretsiz · alan süpürülüp
   temiz teslim · kurumsal/toplu işte faturalı işlem, havale/EFT · şantiyeye konteyner, periyodik toplama ·
   ağır parçada vinçli araç · her gün 08:00–20:00 · Bodrum merkez, Konacık, Gümbet çevresi ortalama 30–45 dk,
   uzak mahallelerde aynı gün; yoğun sezonda randevuyla net saat · bakır/alüminyum/kablo'da alt sınır yok,
   demir/karışıkta genelde 100 kg üzeri, az miktarda komşu adreslerle birleştirilir · WhatsApp'tan fotoğraf+konum.
   ⛔ YAZMA: fiyat rakamı, "en ucuz/en iyi/garanti", depo/hurdalık adresi, rakip firma adı, müşteri yorumu/isim,
   lisans numarası, ekip sayısı, "X dakikada" (yukarıdakinden başka) süre.
3. **Ses/üslup** (sitedeki gibi): "biz" dili, sıcak ama ciddi, somut. Kısa net cümleler. Okuyucuya "siz".
   Sitedeki örnek: "Söylediğimiz fiyat, ödediğimiz fiyattır." · "Yerinde fiyat düşürmek, 'bu karışık çıktı' diyerek
   pazarlık açmak bizim çalışma şeklimiz değil." Emoji yok, ünlem az. Klişe ("günümüzde", "hayatımızın vazgeçilmez")
   ve şablon tekrar yok. Her mahallenin metni o mahalleye ÖZGÜ olmalı: mahallenin gerçek karakterinden (marina,
   zeytinlik/mandalina bahçesi, villa/site, köy evi, ova tarımı, otel bandı, sanayi, şantiye, eski Rum/taş evler…)
   o mahallede gerçekten çıkabilecek hurda türlerini türet. Başka mahalle metnine kopyala-değiştir yapma.
   "{Ad} hurdacı" ifadesi metinde doğal olarak 1–2 kez geçsin, doldurma yapma.
4. Türkçe ekleri doğru yaz: Bitez'de / Gümbet'te / Konacık'ta / Mumcular'da / Turgutreis'e / Yalıkavak'tan ...

## Çıktı
Sana verilen dosyaya (ör. `/root/bodrumhurdaci_repo/_src/data/bolge_1.json`) **geçerli JSON listesi** yaz:

```json
[
 {
  "ad": "Bitez",
  "slug": "bitez",
  "ek": {"de": "Bitez'de", "e": "Bitez'e", "den": "Bitez'den", "in": "Bitez'in"},
  "bolge": "Merkez | Batı Yarımada | Kuzey Kıyı | Doğu ve Karaova",
  "konum": "Bodrum merkezin yaklaşık 7 km batısında, Gümbet ile Ortakent arasında kalan koy mahallesi",
  "merkeze_km": 7,
  "lat": 37.03, "lng": 27.38,
  "komsular": ["gumbet", "ortakent-yahsi", "..."],
  "semtler": ["mahalle içindeki/bitişiğindeki bilinen yer adları; kaynaklıysa"],
  "karakter": ["villa", "site", "turizm", "tarim", "sanayi", "marina", "konut", "koy", "orman", "santiye", "ova"],
  "tanitim": ["paragraf 1 (60-110 kelime, olgusal)", "paragraf 2 (60-110 kelime, olgusal)"],
  "hurda": ["paragraf 1 (80-130 kelime, biz dili, bu mahalleye özgü hurda türleri ve çalışma şekli)",
            "paragraf 2 (80-130 kelime, farklı açı: ev/işletme/tarım/şantiye vb.)"],
  "kalemler": ["bu mahallede öne çıkan 5-8 hurda kalemi, kısa"],
  "ulasim": "1 paragraf (40-80 kelime): aracımız hangi gerçek yol/güzergâhtan gelir, ne kadar sürede (yalnız izinli süre ifadeleri), sokak/yol yapısı",
  "ipucu": "bu mahalleye özgü 1-2 cümle pratik tavsiye (ör. sezon dönemi, dar sokak, bahçe girişi)",
  "sss": [{"s": "mahalleye özgü soru?", "c": "cevap (30-70 kelime)"}, {"s": "...?", "c": "..."}],
  "kaynaklar": [{"ad": "kaynak adı", "url": "https://... (gerçekten açtığın)"}]
 }
]
```
`lat/lng` kaynaktan (Wikipedia koordinatı vb.) yaklaşık; bilinmiyorsa null. `komsular` yalnız 59'luk listedeki
slug'lardan, gerçekten bitişik/yakın olanlar (3–6 adet). Bitirince `python3 -c "import json;json.load(open('DOSYA'))"`
ile doğrula. Son mesajında yalnız: kaç kayıt yazdın, emin olamadığın/az bilgi bulduğun mahalleler, listede
şüpheli gördüğün durumlar (ör. mükerrer/eski ad).
