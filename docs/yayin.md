# Gözcü: küçük İHA'lar için kamerayla algıla-ve-kaçın (yayın metni)

> **Durum: ana metin, 26 Aralık 2026'da güncellendi.** 13 bölümlük plan, yarışma kılavuzunun önerdiği sıraya göre
> (problem → çözüm → çalışma prensibi → yapım aşamaları → bağlantılar → yazılım mantığı → testler →
> sonuç). Yazılan bölümler `[YAZILDI]`; diğerlerinin altında içerik notları ve açık sorular var.
> Yayından önce bu dosyada ne `İçerik notları` ne de `Yayından önce` / `doğrulanmalı` kalmalı.

## Bu dosya nasıl kullanılır

- **Tek kaynak burası.** Arduino Project Hub'a İngilizce (zorunlu; ayrı dosya `docs/yayin_en.md`),
  maker.robotistan.com'a Türkçe (`docs/yayin_tr.md`; Word/PDF olarak `edeler_blog`) buradan kısaltılır.
- **Her sayının kaynağı yazılır.** Kaynak bir dosya, bir betiğin çıktısı ya da ölçüm günü kodudur
  (`[A1]` … `[B4]`, bkz. `docs/olcum_gunu.md`). Kaynağı olmayan sayı metne girmez.
- **Durum etiketleri:** `[KARTSIZ]` şimdi yazılabilir · `[ÖLÇÜM]` ölçüm gününü (17–18 Ara) bekler ·
  `[KISMEN]` metni şimdi, sayıları/görselleri sonra · `[YAZILDI]` metin taslağı hazır; içinde kalan
  `Yayından önce` notları kapanınca yayına girer.
- **Dürüstlük kuralı:** tutmayan hedef (ör. ≥ 8 Hz) gizlenmez; ölçülen değer, nedeni ve ne
  yapılabileceği yazılır.

| # | Bölüm | Durum | Beklenen girdi |
|---|---|---|---|
| 1 | Özet ve demo videosu | `[YAZILDI]` | — (video hazır) |
| 2 | Problem | `[YAZILDI]` | — |
| 3 | Çözüm ve mimari: "Yapay zekâ önerir, mikrodenetleyici karar verir" | `[YAZILDI]` | diyagramın görsel hali (Hub) |
| 4 | Yapım aşamaları | `[YAZILDI]` | — |
| 5 | Donanım, malzeme listesi ve devre şeması | `[KISMEN]` | — (26 Aralık videosunda doğrulandı) |
| 6 | Algı hattı | `[YAZILDI]` | — |
| 7 | Model ve performans | `[YAZILDI]` | — |
| 8 | MCU karar mantığı | `[YAZILDI]` | — (26 Aralık'ta dört yön kartta görüldü) |
| 9 | Test yöntemi | `[YAZILDI]` | — |
| 10 | Sonuçlar ve taahhüt edilen hedefler | `[KISMEN]` | E1 kaydı ve YKİ oturum kayıtları, Dell değerlendirmesi |
| 11 | Sınırlamalar | `[YAZILDI]` | — |
| 12 | Kendin kur | `[KISMEN]` | HITL'in tam router yapılandırması |
| 13 | Lisans ve atıflar | `[YAZILDI]` | — |

## Teslim kuralları (yarışma kılavuzu)

**Takvim.** Geliştirme 30 Aralık 2026'da biter; yayın ve değerlendirme 30 Aralık 2026 – 31 Ocak 2027;
sonuçlar 1–8 Şubat 2027. Respect ve görüntülenme puanı yarışma sonundaki **sıraya** göre verildiği
için Hub'a 30 Aralık'ta, ilk gün yayınlamak avantaj.

**Puanlama (100).** Her kriterin bu yazıda nerede karşılandığı:

| Kriter | Puan | Nerede |
|---|---|---|
| Proje anlatımı ve dokümantasyon | 15 | Bütün yazı; her aşamada fotoğraf, şema ya da video |
| Özgünlük ve yaratıcılık | 15 | Bölüm 2, 3: "YZ önerir, MCU karar verir"; tek kamerayla τ |
| Teknik uygulanabilirlik ve çalışan prototip | 20 | Bölüm 1 (video), 9, 10 (HITL ölçümleri) |
| Arduino UNO Q kullanımı | 10 | Bölüm 3 ("UNO Q neden şart?" kutusu) |
| Kod ve devre şeması | 15 | Bölüm 5 (şema), *Code* (iki repo + App Lab ZIP'i) |
| Malzeme listesi (BOM) | 5 | Bölüm 5 (tablo), `edeler_bom.xlsx` |
| Project Hub: Respect / görüntülenme / yorum | 10 / 7 / 3 | Diğer projelere göre sıra; takım üyelerinin yorumları sayılmaz |

**Project Hub (İngilizce).** Alanlar ve buradan neyin gideceği:

- *Title* ve tek cümlelik tanıtım; *Tags*; kapak görseli (`edeler_kapak.jpg`).
- *Team members*; *Work attribution*: dış kaynaktan alınan tasarım, kod, içerik ya da destek (ör.
  Halmstad veri seti, bölüm 13).
- *Devices & Components*: bölüm 5'teki malzeme listesi, kesin model adlarıyla. UNO Q mutlaka listede;
  ürün Robotistan kataloğundaysa bağlantı Robotistan ürün sayfasına; kullanılmayan parça yok.
- *Hardware & Tools*: fiziksel araçlar (havya, multimetre...) ya da "No tools used in this project".
- *Software & Tools*: bölüm 12'deki liste; kütüphane sürümleri açıklamada.
- *Project Description*: bu yazının İngilizcesi, blog yazısı gibi.
- *Code*: iki repo bağlantısı; **App Lab app'inin ZIP'i** (*ADD ARDUINO APP*, adında proje adı ve
  sürüm). Gizli anahtar, parola yok.
- *Downloadable files*: devre şeması, BOM, kampanya sonuçları, ayar dosyaları.
- *Documentation*: demo videosu ve kalıcı, herkese açık bağlantılar.

**maker.robotistan.com (Türkçe, tek e-posta).**

- Konu: `Arduino UNO Q Yarışması – Edeler Takımı – Gözcü Projesi`.
- Sırasıyla: proje adı, takım adı, takım üyeleri, kısa tanıtım, kategori (Yapay Zekâ), cihaz ve
  bileşenler, donanım/araçlar, yazılım ve platformlar (Hub'dakilerle aynı), Hub bağlantısı en sonda.
- Ayrıntılı metin e-postada ya da Word/PDF olarak (bu dosyadan).
- Bütün dosyalar `edeler_` ile başlar; küçük harf, Türkçe karakter ve boşluk yok (ör.
  `edeler_kapak.jpg`, `edeler_devre_semasi.pdf`, `edeler_bom.xlsx`, `edeler_video.mp4`,
  `edeler_app_lab.zip`). Hepsi tek ZIP'te: `edeler_proje_dosyalari.zip`.

---

## 1. Özet ve demo videosu `[YAZILDI]`

**Amaç:** Okuyucu 30 saniyede ne yapıldığını, neden önemli olduğunu ve neyin ölçüldüğünü görsün.

**İçerik notları**
- Tek paragraf özet: UNO Q'nun Linux tarafı (QRB2210) kameradan hava trafiğini bulur, izler ve
  çarpışmaya kalan süreyi (τ) kestirir; mikrodenetleyici (STM32U585) her öneriyi uçuş zarfına göre
  denetler ve otopilota tek komutu o verir. Test: masada kart, SITL'de uçan uçak (HITL).
- Üç-dört öne çıkan sonuç, bölüm 10'daki tablodan (ölçüm gününden sonra seçilecek). Aday:
  kafa kafaya hafif uçakta NMAC 6/6 → 0/6 (SITL kampanyası, bkz. bölüm 10).
- Hız iki koşuluyla söylenir: HITL düzeninde kart 9,2 kare/s işliyor (≥ 8 Hz tuttu, kaynak 10 fps ile
  sınırlı); kart 720p H.264'ü kendisi çözerken 6,3 kare/s'ye düşüyor (bölüm 7, 10, 11).
- Kartta ölçülemeyenler de bir cümleyle söylenir: kameradan karara gecikme ve güvenli moda geçiş
  süreleri (bölüm 10).
- **Demo videosu (86 s, 26 Aralık):** `edeler_video.mp4` (Türkçe) ve `edeler_video_en.mp4` (İngilizce).
  Sahneler: başlık; mimari; test düzeneği (kamera ekrana bakıyor, algı kartta); algının drona
  kilitlenmesi (`V_DRONE_001`); tam zincir (aynı klipteki dron görülünce uçak sağa dönüyor,
  bilgisayarda); kartta dört yön; güvenli mod; ölçümler ve açık kalanlar; repo adresleri. Her sahnenin
  altında neyin kartta, neyin bilgisayarda çalıştığı yazar.
- Üçüncü taraf videonun göründüğü yer bulanık; dizüstünün marka işaretleri kapatıldı (Hub üçüncü taraf
  logosu istemiyor).

**Barındırma:** YouTube, **herkese açık** (kılavuz harici bağlantıların herkese açık ve kalıcı olmasını
istiyor). Bağlantı Hub metnine gömülür ve *Documentation*'a eklenir.

---

## 2. Problem `[YAZILDI]`

İnsanlı bir uçakta çarpışmanın son savunma hattı pilotun gözüdür: "gör ve sakın". Pilotsuz bir
uçakta bu gözü bir sistemin taşıması gerekir. Buna *algıla ve kaçın* (detect and avoid, DAA)
deniyor. Görüş hattı ötesine uçan her İHA'nın sorusu aynı: yakınımdaki trafiği nasıl bilirim?

### Elektronik olarak görünmeyen trafik

İlk akla gelen çözüm, hava araçlarının konumlarını yayımladığı kooperatif sistemler: transponder ve
ADS-B. Bunlar yalnız **taşıyanı** gösterir, ve herkes taşımıyor:

- **ABD:** ADS-B Out yalnız belirli hava sahalarında zorunlu: A, B ve C sınıfı sahalar, 48 eyalette
  10.000 ft MSL'nin üstü ve büyük havalimanlarının çevresi (14 CFR 91.225). Elektrik sistemi olmadan
  sertifikalanmış hava araçları, örneğin planörler ve balonlar, bu sahaların bir kısmında ADS-B'siz
  uçabiliyor.
- **Avrupa Birliği:** transponder, yetkili makamın *transponder zorunlu bölge* (TMZ) ilan ettiği
  sahalarda zorunlu (SERA.6005(b)). Planör ve balonlar için de transponder yalnız TMZ'de isteniyor
  (SAO.IDE.135, BOP.BAS.360).
- **Küçük İHA'ların kendisi:** ABD'de Part 107 kapsamındaki küçük İHA'ların ADS-B Out yayını yapması
  yasak (14 CFR 107.53). Gerekçe, çok sayıda İHA'nın ADS-B frekanslarını doyurup insanlı havacılığın
  bu sistemini kör etmesi. Türkiye'de 2016 tarihli SHT-İHA talimatı (2020 değişikliğiyle) Mode-S
  transponder ve "TCAS veya ADS-B benzeri algıla ve sakın sistemini" yalnız 150 kg ve üzeri İHA3
  sınıfı için zorunlu tutuyordu. SHGM talimatı 30 Temmuz 2026'da baştan yeniledi; yeni
  metnin bu konudaki hükmünü bulamadık, bu yüzden burada 2020 metnini aktarıyoruz.
- **Kuşlar** hiçbir şey yayımlamıyor.

Yani küçük bir İHA'nın karşılaşabileceği trafiğin önemli bir kısmı (başka küçük İHA'lar, alçakta
uçan hafif hava araçlarının bir kısmı, kuşlar) elektronik olarak görünmez. Onu görmek için hedefin
kendisini algılayan, kooperatif olmayan bir sensör gerekiyor.

### Neden kamera

Radar ve lidar da bu iş için kullanılıyor; ancak bizim değerlendirmemizce küçük bir İHA'nın taşıma ve
güç bütçesine sığmaları zor. Kamera hafif, ucuz ve zaten birçok İHA'da var. Zorluğu başka yerde:

- **Hedef küçük:** çarpışma için zaman varken hedef uzaktadır, yani görüntüde birkaç piksel.
- **Zaman az:** karşı karşıya yaklaşan iki hava aracında karar için yalnız birkaç saniye var
  (bölüm 10'daki kampanyada öneri çarpışmadan ~9 s önce geliyor).
- **Mesafe bilinmiyor:** tek kamera uzaklığı ölçmez; çarpışmaya kalan süre (τ), hedefin görüntüde
  ne hızla büyüdüğünden kestirilmek zorunda.
- **Hesap gömülü:** bütün bunlar uçağın üstünde, küçük bir kartta, gerçek zamanlı çalışmalı.

### Başarı ölçütü

Gözcü'nün sonuçlarını havacılıkta yerleşik bir ölçütle değerlendiriyoruz: **yakın havada çarpışma**
(near mid-air collision, NMAC): iki hava aracı arasındaki mesafenin aynı anda yatayda 500 ft'in
(152,4 m) ve dikeyde 100 ft'in (30,5 m) altına inmesi. Bu eşikler 1969'da FAA'nın NMAC çalışma grubundan geliyor ve
güvenlik modellemesinde hâlâ kullanılıyor. Bölüm 10'daki karşılaşma kampanyası her karşılaşmayı bu
tanımla sayıyor.

### Gözcü'nün yaklaşımı

Gözcü, bu problemi Arduino UNO Q'nun tek kartındaki iki işlemciye bölüyor: Linux tarafı kameradan
hedefleri bulup τ'yu kestiriyor, gerçek zamanlı mikrodenetleyici ise önerilen her manevrayı uçuş
zarfına göre denetleyip otopilota tek komutu o veriyor (bölüm 3). Amaç bir sertifikalı DAA sistemi
değil; küçük bir İHA için bu fikrin bir yarışma kartında, ölçülebilir hedeflerle nasıl
kurulabileceğini göstermek.

**Kaynaklar**

- FAA, *ADS-B Frequently Asked Questions*: <https://www.faa.gov/air_traffic/technology/equipadsb/resources/faq>
- FAA, *Do I Need to Equip?*: <https://www.faa.gov/air_traffic/technology/equipadsb/research/do_i_need_to_equip>
- 14 CFR 91.225: <https://www.law.cornell.edu/cfr/text/14/91.225>
- 14 CFR 107.53: <https://www.law.cornell.edu/cfr/text/14/107.53>; gerekçe, FAA'nın Remote ID
  kuralının önsözü, bölüm XVII: <https://govinfo.gov/link/fr/86/4505>
- Regulation (EU) No 923/2012 (SERA), SERA.6005(b):
  <https://regulatorylibrary.caa.co.uk/923-2012/Content/Regs/01580_SERA6005_Requirements_for_communications_and_SSR_transponder.htm>
- Planör ve balonlar için TMZ (SAO.IDE.135, BOP.BAS.360), EASA Community: <https://www.easa.europa.eu/community/post/67>
- SHGM, SHT-İHA (yayım 22/02/2016, değişiklik 04, 12/07/2020), madde 7(4):
  <https://web.shgm.gov.tr/documents/sivilhavacilik/files/mevzuat/SHT-IHA_Rev-05.pdf>
- NMAC tanımı ve 1969 kökeni: Remote ID for separation provision and multi-agent navigation,
  <https://arxiv.org/pdf/2309.00843>

---

## 3. Çözüm ve mimari: "Yapay zekâ önerir, mikrodenetleyici karar verir" `[YAZILDI]`

Gözcü'nün güvenlik fikri tek cümleye sığıyor: gökyüzündeki nesneyi bulan yapay zekâ yanılabilir,
bu yüzden uçağa komut veren parça o değildir. Arduino UNO Q'nun iki "beyni" bu ayrımı donanımın
kendisinde kurmayı mümkün kılıyor.

- **MPU (Qualcomm QRB2210, Debian Linux, Python): algı.** Kameradan gelen her karede gökyüzünü
  ayırır, küçük adayları bulur, bir sinir ağıyla sınıflandırır, onları izler ve her iz için
  çarpışmaya kalan süreyi (τ) kestirir. Sonucu yalnızca **raporlar**; uçağa hiçbir şey söylemez.
- **MCU (STM32U585, Zephyr üzerinde Arduino sketch'i): karar.** Raporu okur. Yaklaşan bir tehdit
  varsa manevra önerir, öneriyi uçuş zarfına ve fiziksel ARM/INHIBIT anahtarına göre denetler,
  uygunsa otopilota tek bir komut gönderir. Gözcü'de otopilotla konuşan tek parça budur.

Bu, havacılıkta *run-time assurance* ya da *Simplex mimarisi* diye bilinen yaklaşımın küçük bir
örneği: davranışı tam doğrulanamayan karmaşık bileşen (öğrenen algı), basit ve denetlenebilir bir
çekirdeğin (MCU'daki birkaç kural) arkasında durur. Algı ne kadar yanılırsa yanılsın uçağı uçuş
zarfının dışına, asgari irtifanın altına ya da anahtar INHIBIT'teyken bir manevraya sokamaz.

> **UNO Q neden şart?** Gözcü'nün iki yarısı iki farklı türde bilgisayar istiyor. Algı, Linux
> üzerinde Python, OpenCV ve bir sinir ağı çalıştırabilecek bir işlemci istiyor. Güvenlik kararı ise
> Linux donsa bile çalışmaya devam eden, zamanlaması belirli bir mikrodenetleyici istiyor. UNO Q ikisini
> aynı kartta, arada hazır bir bağlantıyla (Bridge) veriyor. MCU, MPU'yu iki watchdog'la sürekli
> denetliyor ve otopilota giden tek yolu elinde tutuyor (aşağıda). Aynı yapı başka bir donanımla
> ancak iki ayrı kart ve aralarında kendi yazacağımız bir bağlantıyla kurulabilirdi.

```mermaid
flowchart LR
    CAM["Kamera<br/>(testte laptop kamerası,<br/>Wi-Fi üzerinden MJPEG, 10 fps)"] --> MPU
    subgraph UNOQ["Arduino UNO Q"]
        MPU["MPU · QRB2210 · Linux<br/>gökyüzü maskesi → adaylar →<br/>YOLO11n-cls → takip → τ"]
        MCU["MCU · STM32U585<br/>öneri kuralı · uçuş zarfı ·<br/>iki watchdog · kaçınma"]
        MPU -->|"Bridge<br/>gozcu_trk: her karede<br/>gozcu_hb: 20 Hz"| MCU
    end
    SW["ARM/INHIBIT<br/>anahtarı (D3)"] --> MCU
    MCU --> LED["LED'ler<br/>D5–D10"]
    MCU <-->|"MAVLink<br/>Serial1"| FC["Otopilot<br/>ArduPilot<br/>(testte SITL)"]
    FC <-->|"telemetri"| GCS["Yer kontrol<br/>istasyonu"]
```

### MPU'dan MCU'ya: Bridge

UNO Q'da iki işlemci, kartın kendi `arduino-router` servisi üzerinden MessagePack-RPC ile
konuşur. Gözcü bunun yalnız tek yönlü **bildirimlerini** kullanır: bildirim cevap beklemez, böylece
yavaş ya da hiç cevap vermeyen bir MCU algıyı asla bekletmez. MPU tarafında App Lab'in Python
ortamı da gerekmez; `board/bridge_out.py` router'ın soketine doğrudan yazar.

| Bildirim | Ne zaman | İçerik (hepsi `int32`) | MCU'da ne demek |
|---|---|---|---|
| `gozcu_hb` | 20 Hz, ayrı bir iş parçacığından | sayaç | "MPU yaşıyor" |
| `gozcu_trk` | işlenen her karede | kare no, iz sayısı, en tehlikeli izin kimliği, sınıfı, AZ×100, EL×100, piksel boyu×10, τ×100 | "algı taze" ve tehdidin kendisi |

Neden yalnız tam sayı: MessagePack'teki bir ondalıklı sayının MCU tarafında `float`'a nasıl
düştüğüne bağımlı kalmamak için. Açılar yüzde bir dereceye, τ yüzde bir saniyeye yuvarlanıyor; bu
çözünürlük kararlar için fazlasıyla yeterli. Mesajlar küçük: en uzun `gozcu_trk` 39 bayt, kalp
atışı 17 bayt.

MCU'da `mcu/gozcu_link.h` iki adı `Bridge.provide_safe()` ile kaydeder; işleyiciler `loop()`'un iki
geçişi arasında çalışır, yani `loop()` okurken veri değişmez. Tek bir UNO Q tuzağı:
`Bridge.begin()` her çağrıldığında mutex'lerini yeniden kurar. Bu yüzden yalnız bir kez ve
`Monitor.begin()`'den önce çağrılmalı; `gozcu_link::begin()` bunu kendisi gözetiyor.

### İki watchdog ve güvenli mod

MCU, MPU'ya iki ayrı açıdan güvenmeyi bırakabilir:

1. **MPU sustu:** 150 ms boyunca kalp atışı gelmezse (Linux dondu, süreç çöktü).
2. **Algı bayat:** 350 ms boyunca iz raporu gelmezse (kamera dondu, yayın koptu; MPU yaşıyor ama
   görmüyor).

Hangisi olursa olsun MCU güvenli moda geçer: D5 LED'i yanar, yeni öneri yapılmaz. Taahhüt edilen
hedefler 200 ms ve 500 ms; eşikler bilerek bunların altında seçildi ki MCU'nun fark etme süresi de
hedefin içinde kalsın. Kalp atışı 50 ms'de bir geliyor, iz raporu kartta ~110 ms'de bir (9,2 kare/s,
bölüm 7); yani eşikler 3 kayıp kalp atışına ve ~3 kayıp kareye karşılık geliyor. İki ayrı watchdog olmasının
nedeni, ikinci durumun birincisinden ayırt edilememesi: kamera donduğunda MPU hâlâ kalp atışı
gönderir.

Güvenli moda kaçınmanın ortasında geçilirse uçak hemen geri çevrilmez: kaçınma, MCU'nun aldığı son
τ dolana kadar sürer (bölüm 8). Algıyı kaybetmek, uçağı yeniden hedefin yoluna sokmamalı.

### MCU'dan yere: standart MAVLink

MCU, otopilotun bir seri portuna (Serial1, D0/D1, 115200 baud) bağlı bir MAVLink bileşeni olarak
görünür (bileşen 191). Durumunu, önerilerini ve izleri yalnız standart mesajlarla bildirir
(`NAMED_VALUE_INT/FLOAT`, `STATUSTEXT`, `HEARTBEAT`, `COMMAND_ACK`); özel bir MAVLink lehçesi
derlemek gerekmez, MAVProxy ve QGroundControl da bunları olduğu gibi gösterir. Otopilot bu mesajları
telemetri hattından yer istasyonuna iletir. Yer istasyonu **yalnızca raporlar ve sorar**: mod seçer,
bekleyen bir öneriyi onaylar ya da reddeder, ama kaçınma manevrasını hiçbir zaman kendisi göndermez.
İki taraf yazılı bir sözleşmeye göre geliştirildi:
[docs/message_contract.md](message_contract.md).

**Kod:** `mcu/gozcu_link.h`, `docs/message_contract.md` (gozcu-gcs); `board/bridge_out.py` (gozcu-model).

Diyagramın resim hali (Hub ve PDF için): `docs/diyagram/edeler_mimari.png`, İngilizcesi
`edeler_architecture.png`; kaynakları aynı klasörde `.mmd`.

---

## 4. Yapım aşamaları `[KISMEN]`

Gözcü tek seferde kurulmadı. Her adım bir öncekinin bıraktığı soruyu cevapladı ve her adımın
sonunda bir şey ölçüldü; bir sonraki adımın kararı o ölçümden çıktı. Adımlar iki reponun commit
geçmişinde de bu sırayla duruyor.

### 1. Önce sözleşme ve yer istasyonu (Ekim)

Kartla çalışmaya başlamadan önce, MCU ile yer istasyonunun ne konuşacağı yazılı bir mesaj
sözleşmesine bağlandı (`docs/message_contract.md`). Yer istasyonu buna göre yazıldı ve sözleşmeyi
taklit eden sahte bir Gözcü ile SITL'e karşı denendi. Böylece kart devreye girdiğinde yalnız bir
tarafın gerçek olması gerekiyordu.

### 2. Veri ve model (Kasım)

Halmstad etiketlerini MATLAB gerektirmeden okuyan bir okuyucu, kartla aynı kırpma fonksiyonunu
kullanan bir kırpıntı üreticisi, ilk eğitim ve Gözcü'ye özel bir değerlendirme betiği yazıldı. İlk
modelin hatalarının bir kısmı aslında etiket hatasıydı: arka plan sınıfına etiketsiz kuşlar ve
dronlar karışmıştı. Out-of-fold puanlamayla 430 kırpıntı bulunup çıkarıldı (bölüm 7). Aynı dönemde
modeli kartta ölçecek bir kit ve LiteRT dışa aktarımı hazırlandı.

### 3. Algı hattı ve gerçek görüntü (Aralık başı)

Telefonla çekilen gökyüzü videoları ilk büyük dersi verdi: en kontrastlı adaylar binalardan ve
ağaçlardan geliyor, gerçek bir martıyı listenin dışına itiyordu. Gökyüzü maskesi buradan doğdu.
Ardından takip ve τ, en son da karttaki algı uygulaması (`perception.py`) yazıldı (bölüm 6).

### 4. Kartta hız (12 Aralık)

İlk kart ölçümünde bir karenin işlenmesi 1088 ms (p95) sürüyordu. Aday sayısı 8'e indirildi, adaylar
yarım çözünürlükte aranmaya başlandı, iş parçacığı sayısı 3'e ayarlandı: ~168 ms. Laptop kamerasını
karta 10 fps'de yayınlamanın kopya kare üretmeyen yolu da bu adımda bulundu (bölüm 6, 7).

### 5. Karar tarafı: Python'dan MCU'ya (Aralık)

Kaçınma önce Python'da yazılıp SITL'de uçuruldu, sonra MCU için C++'a çevrildi; iki sürümün her
durumda aynı kararı verdiği testlerle sabitlendi. Ardından MPU'yu MCU'ya bağlayan Bridge bağlantısı
ve kartta gecikmeyle güvenli modu ölçecek ayrı bir sketch yazıldı (bölüm 3, 8).

### 6. Karşılaşma kampanyası (Aralık)

54 sanal karşılaşma iki önemli düzeltme getirdi (bölüm 9, 10):

- **Kaçınma ne zaman biter?** İlk sürüm, iz kameradan çıkınca kaçınmayı bitiriyordu. Dönüş hedefi
  çok erken görüş dışına çıkarıyordu ve uçak, en yakın geçişten ~7 s önce görevine geri verilip
  hedefe doğru dönüyordu. Artık son τ dolana kadar bekleniyor.
- **τ ne zaman gelir?** Kampanyanın ilk τ modeli gerçek algıdan iyimserdi. Algının kendi kuralı
  konunca öneri çarpışmadan yalnız ~5 s önce gelmeye başladı. Büyüme şartı %20'den %10'a indirildi;
  kafa kafaya hafif uçakta öneri ~9 s'ye çıktı, yakın geçiş 6/6'dan 0/6'ya indi.

### 7. Masada HITL ve ölçüm günü (13–18 Aralık)

Kart, Bridge ve MCU kodu, SITL'deki uçakla aynı masada birleştirildi (bölüm 9, 10). 13 Aralık'ta
kamerasız kaçınma ve iki ret kartta onaylandı, 60 s'lik canlı ölçümde algı 9,2 kare/s'ye çıktı.
17 Aralık'ta zincir ilk kez uçtan uca çalıştı: telefonda oynayan videodan gelen iki öneri SITL'deki
uçağı döndürdü (önerileri hangi nesnenin açtığı kaydedilmedi, bölüm 10). Fotoğraflar ve kablolama notları bir hatayı da gösterdi: iki LED'in kabloları, kodun
beklediğinin ayna görüntüsü olacak şekilde takılmıştı; bu yüzden kart hangi yöne konursa konsun iki
manevra yanlış kenarda görünüyordu. Düzeltme, iki kablonun yerini değiştirmekti (ölçüm günü E0).

### 8. Dört yön ve gerçek dron (26 Aralık)

Kablolar düzeltildikten sonra kartta dört yön sırayla denendi; LED'ler ve uçağın hareketi hepsinde
karara uydu (bölüm 10). Aynı gün zincir gerçek bir dronla da kapandı: `V_DRONE_001` klibi ağ yayını
olarak algıya verildi, algının Bridge mesajları bilgisayara derlenen aynı sketch'e, onun komutları
SITL'e gitti. Uçak, dron görüldüğü için döndü.

**Görseller:** aşama 1 `screenshots/interface.jpg`; aşama 2 `model/edeler_v1_confusion_test.png`; aşama 3
`gorsel/edeler_kilitlenme.jpg`; aşama 4 `gorsel/edeler_kart_yakin.jpg`, `edeler_usb_ttl.jpg`,
`edeler_anahtar.jpg`; aşama 5–7 `gorsel/edeler_kamera_duzeni.jpg`, `diyagram/edeler_hitl.png`; aşama 8
`gorsel/edeler_dort_yon.jpg`, `edeler_tam_zincir.jpg`. Kapak `gorsel/edeler_kapak.jpg`, tamamlanmış
proje `gorsel/edeler_proje.jpg`.

---

## 5. Donanım, malzeme listesi ve devre şeması `[KISMEN]`

**Amaç:** Okuyucu düzeneği kurabilsin; Hub'ın *Devices & Components* listesi buradan çıkar.

**İçerik notları**
- **Parça listesi:** Arduino UNO Q 4 GB; USB-C hub (UGREEN Revodok 105); 6 LED (5'i manevra ve ret, 1'i güvenli mod) + dirençler;
  ARM/INHIBIT anahtarı; USB-TTL dönüştürücü (MCU Serial1 ↔ laptop'taki mavlink-router); breadboard.
- **Kamera dürüstçe:** Testlerde görüntü, laptop kamerasının Wi-Fi üzerinden 10 fps MJPEG yayınıdır
  (gozcu-model `board/README.md`); demo hedefi telefonda oynatılan videodur. Bu, uçuşa hazır bir
  kamera düzeni değil; bölüm 11'de da yazılır.
- **Pinler:**

  | Pin | Görev |
  |---|---|
  | D6 / D7 | sol üst / sağ üst LED |
  | D8 | orta LED: ret (ölçüm sketch'inde gecikme LED'i) |
  | D9 / D10 | sol alt / sağ alt LED |
  | D3 | ARM anahtarı, `INPUT_PULLUP`, LOW = ARM |
  | D5 | watchdog LED'i, güvenli modda HIGH |
  | D0 / D1 (Serial1) | MAVLink, USB-TTL üzerinden mavlink-router'a, 115200 baud |

  Manevra → LED: tırman D6+D7, alçal D9+D10, sol D6+D9, sağ D7+D10.
- Devre şeması: aşağıda.
- Fotoğraflar: `gorsel/edeler_proje.jpg`, `edeler_usb_ttl.jpg`, `edeler_anahtar.jpg`.

**Kaynaklar:** devir notundaki pin eşlemesi; `mcu/latency_test/latency_test.ino` (D8, D5);
`docs/message_contract.md` (115200 baud gerekçesi).

**Not:** Pin eşlemesi 12 Aralık'ta kesinleşti, LED'ler devrede bu pinlerde; ana sketch
(`mcu/sketch/sketch.ino`) ve `mcu/example.ino` aynı eşlemeyi kullanıyor.

**Kamera:** testlerde laptop kamerası kullanıldı; ayrı bir kamera modülü alınmadı ve listede yok.


### Malzeme listesi (BOM)

Prototipte gerçekten kullanılan parçalar; yedek alınanlar ve kullanılmayanlar (QRE1113GR ve TCRT5000
sensörleri) listede yok. UNO Q dışındaki parçalar yarışmanın Robotistan malzeme desteğiyle alındı; UNO Q
yarışmanın gönderdiği kart. Aynı liste `docs/bom/edeler_bom.csv`'de; `edeler_bom.xlsx` olarak
*Downloadable files*'a ve Robotistan e-postasının ZIP'ine girer.

| Parça | Adet | Görevi | Bağlantı |
|---|---|---|---|
| Arduino® UNO™ Q - 4 GB | 1 | MPU'da algı, MCU'da karar | [Robotistan](https://www.robotistan.com/arduino-uno-q-4gb-en) |
| Aluminyum Soğutucu Seti (Heat Sink) | 1 set | UNO Q'nun soğutması | [Robotistan](https://www.robotistan.com/aluminum-heat-sink-kit) |
| Raspberry Pi 45W USB-C White Power Adapter | 1 | Kartın beslemesi (USB-C) | [Robotistan](https://www.robotistan.com/raspberry-pi-45w-usb-c-white-power-adapter-en) |
| UGREEN Revodok 105 5'i 1 arada USB-C hub (4K HDMI, SKU 15495) | 1 | Bilgisayara ek USB-A girişleri: CP2102 ve lojik analizör | (Robotistan'da değil; takımın kendi hub'ı) |
| 5 mm Kırmızı Led Paketi (10'lu) | 1 paket (6 LED) | Manevra ve ret (D6–D10), güvenli mod (D5) | [Robotistan](https://www.robotistan.com/5mm-red-led-package-10) |
| 1/4 W 330 R Direnç Paketi (10'lu) | 1 paket (6 direnç) | LED akım sınırlama | [Robotistan](https://www.robotistan.com/14w-330r-resistor-package-10) |
| IC150 4 Feet Medium Toggle Switch | 1 | ARM/INHIBIT (D3) | [Robotistan](https://www.robotistan.com/ic150-4-feet-medium-toggle-switch) |
| Uçak Tipi Toggle Anahtar Emniyet Kapağı (Siyah) | 1 | ARM anahtarının kapağı | [Robotistan](https://www.robotistan.com/ucak-tipi-toggle-anahtar-emniyet-kapagi-siyah) |
| USB 2.0 to TTL UART Module 6 Pin Converter - CP2102 | 1 | MCU Serial1 ↔ bilgisayar (mavlink-router) | [Robotistan](https://www.robotistan.com/usb-ttl-converter) |
| Büyük Boy Breadboard - 830 Pin | 2 | Devre: biri anahtar, USB-TTL ve analizör; diğeri LED'ler | [Robotistan](https://www.robotistan.com/breadboard-2) |
| Jumper Kablo E-E (M-M) 65'li Karışık Paket | 1 paket | Breadboard bağlantıları (iki jumper paketi karışık kullanıldı) | [Robotistan](https://www.robotistan.com/jumper-kablo-e-e-m-m-65li-karisik-paket) |
| 40 Pin Ayrılabilen Dişi-Erkek F-M Jumper Kablo | 1 paket | Kart pinleri ↔ breadboard | [Robotistan](https://www.robotistan.com/40-pin-ayrilabilen-disi-erkek-f-m-jumper-kablo-100mm) |

**Hub'daki *Hardware & Tools*** (fiziksel araçlar): USB Lojik Analizör - 24 MHz 8 Kanal
([Robotistan](https://www.robotistan.com/usb-lojik-analizor-24-mhz-8-kanal)), bilgisayara Mini USB Güç Aktarım Kablo - 50 cm
([Robotistan](https://www.robotistan.com/mini-usb-cable-50cm)) ile bağlı; UART (D0/D1, CH1–CH2) ve gecikme/güvenli mod
pinlerini (CH3–CH4) doğrulamak için.

Ürün adları sipariş ekranındaki gibi; Hub'da Robotistan'ın İngilizce adları kullanılır.

### Devre şeması

![Gözcü devre şeması](devre/edeler_devre_semasi.png)

Şema bölüm başındaki pin tablosundan çizildi; kaynağı `docs/devre/devre_semasi.py` (Python,
`schemdraw`), çıktıları aynı klasörde SVG, PNG ve PDF. PDF, *Downloadable files*'a ve Robotistan
ZIP'ine `edeler_devre_semasi.pdf` olarak girer. Her LED 330 Ω dirençle sürülür; 3,3 V lojikte LED
başına akım yaklaşık 4 mA. ARM anahtarı D3 ile GND arasında, pull-up MCU'nun içinde
(`INPUT_PULLUP`). CP2102'nin besleme pini bağlanmaz; yalnız RX, TX ve GND.

Şema kartta denendi: 26 Aralık'ta dört yönde ve güvenli modda D5, D6, D7, D9 ve D10 tablodaki gibi
yandı; ret LED'i (D8) ve anahtar (D3) 13 Aralık'taki iki rette, D0/D1 her koşuda çalıştı.

---

## 6. Algı hattı `[YAZILDI]`

Zorluk şu: çarpışma için zaman varken hedef uzaktadır, yani görüntüde birkaç piksel. 1280×720'lik
bir kareyi tam kare çalışan bir dedektöre vermek için küçültmek gerekir; 640 piksele küçültmek 4
piksellik bir hedefi 2 piksele indirir. Gözcü bu yüzden işi ikiye bölüyor: ucuz klasik görüntü
işleme tam çözünürlükte **nerede bakılacağını** buluyor, sinir ağı yalnız o küçük parçalara
**ne olduğunu** soruyor. Her karede sırayla:

| # | Aşama | Kod | Ne yapar |
|---|---|---|---|
| 1 | Gökyüzü maskesi | `gozcu/sky.py` | Adayları ufkun üstüyle sınırlar |
| 2 | Adaylar | `gozcu/candidates.py`, `gozcu/pipeline.py` | Gökte küçük, kontrastlı lekeleri bulur; en çok 8 |
| 3 | Kırpıntı | `gozcu/crop.py` | Her adayın çevresini tam çözünürlükten keser |
| 4 | Sınıflandırıcı | `gozcu/classify.py` | dron / kuş / hava aracı / arka plan |
| 5 | Takip ve τ | `gozcu/track.py` | Kareler arasında kimlik, açı, çarpışmaya kalan süre |

Bütün hat renk değil gri ton kullanıyor: kapalı havada gök mavi değil gri, renk güvenilir bir
ipucu değil. Aynı kod hem laptopta (eğitim ve değerlendirme) hem kartta çalışıyor; değişen yalnız
sınıflandırıcının çalıştırıcısı. Eğitimdeki ve karttaki girdi böylece birebir aynı kalıyor.

### 1. Gökyüzü maskesi

İlk telefon çekimlerinde (İstanbul, 11 Aralık) en kontrastlı noktaların çoğu binalardan, ağaçlardan
ve ufuk çizgisinden geliyordu. Bunlar hem yanlış alarm üretiyor hem de aday listesini doldurup
gökteki gerçek bir martının sınıflandırıcıya hiç ulaşmamasına yol açıyordu. Maske bunu ucuza çözüyor:

1. Kare ~160 piksel genişliğe küçültülür; bu ölçekte nokta hedefler kaybolur, maskeyi bozamaz.
2. "Yer", Otsu eşiğinin altında kalan **ve** dokulu bölgeler ile çok dokulu bölgelerdir (5×5'lik
   yerel standart sapmayla). İkinci koşul parlak bina cephelerini yakalar.
3. "Gökyüzü", yer olmayan ve görüntünün **üst kenarına bağlı** bölgedir. Yerdeki parlak bir duvar
   üst kenara bağlanamadığı için gökyüzü sayılmaz.
4. Gökyüzünün içinde kalan delikler (bulut kenarları) gökyüzüne katılır; maske, ufkun hemen
   üstündeki bir hedef kesilmesin diye biraz genişletilir.

1280×720'lik karede bilgisayarda ~1–1,6 ms sürüyor; kartta ayrıca ölçülmedi, kartta ölçülen kare
başı toplam sürenin (p95 105 ms, bölüm 7) içinde. Bedeli de var: ufkun altında, yer zemininde uçan
hedefler aranmıyor; maske düz uçuşu ve ileri bakan kamerayı varsayıyor (bölüm 11).

### 2. Adaylar

Morfolojik *top-hat* gökten açık, *black-hat* gökten koyu küçük lekeleri öne çıkarıyor (açık renkli
bir dron, koyu bir kuş). Eşik sabit değil: yanıt haritasının yalnız gökyüzü piksellerinden
hesaplanan medyanı + 6 × (ölçeklenmiş) mutlak sapma, en az 12. Yerdeki dokunun yüksek yanıtı eşiği
yukarı itip gökteki küçük hedefleri bastırmasın diye. Kalan bağlı bileşenler yanıt gücüne göre
sıralanıyor; büyük olanlar (ufuk çizgisi, ağaç sırası, direk) nokta hedef olmadığı için atılıyor.

Kartta iki hız ayarı yapıldı (12 Aralık ölçümü, bölüm 7):

- **Yarım çözünürlük:** adaylar yarım boyutlu karede, yarıya inmiş çekirdeklerle aranıyor. Aynı
  piksel boyundaki hedefler yakalanıyor, aday üretimi ~3 kat hızlanıyor. Kırpıntılar yine tam
  kareden alındığı için sınıflandırıcının gördüğü değişmiyor.
- **En çok 8 aday:** sınıflandırıcı 8'lik sabit bir batch'le çalışıyor; 8 aday karede tam bir
  çağrı demek.

İkisinin birlikte bedeli: eski ayara (64 aday, tam çözünürlük) göre 2–4 piksellik kuşlar
kaybolabiliyor ve martı izleri parçalanabiliyor; kaybolan izlerin çoğu ise bulut ve çatı kaynaklı
yanlış alarm (bölüm 7, 11).

### 3. Kırpıntı

Her adayın çevresinden kare bir pencere kesiliyor: kenarı nesnenin 4 katı, ama en az 32 en çok 256
piksel. Böylece 5 piksellik bir kuşun da çevresinden bağlam kalıyor, yakındaki bir helikopter
gereksiz büyümüyor. Pencere karenin dışına taşarsa dolgu yapılmıyor, pencere içeri kaydırılıyor:
kenar piksellerini çoğaltmak yalnız kenardaki adaylarda görülen yapay bir desen üretirdi, model bunu
sınıf ipucu sanabilirdi. Sonuç 128×128 gri bir kırpıntı. Eğitim veri seti de **aynı fonksiyonla**
üretildi.

### 4. Sınıflandırıcı

YOLO11n-cls, 96×96 girişle, 4 sınıf: dron, kuş, hava aracı (uçak ve helikopter) ve arka plan (aday
üreticinin yanlış alarmları). Kartta LiteRT ile FP32 çalışıyor; INT8 dron recall'unu düşürdüğü için
elendi (bölüm 7). Küçük ama önemli bir ayrıntı: 128'den 96'ya küçültme eğitimdeki dönüşümle piksel
piksel aynı olsun diye Pillow'un bilinear yöntemiyle yapılıyor. OpenCV ile küçültmek küçük farklar
doğuruyor ve test kırpıntılarında tahminlerin %1,4'ünü değiştiriyordu.

### 5. Takip ve τ

Tek karelik işaretlerin çoğu bulut boşluğu ya da silüet; gerçek hedef ardışık karelerde görünür.
Takipçi, tespitleri kimlikli izlere çeviriyor:

- **Açı uzayında Kalman:** her tespit pikselden kamera açılarına (AZ, EL) çevriliyor; durum açı ve
  açısal hız. Eşleştirme Mahalanobis uzaklığıyla, %99'luk kapıyla; boyutu iki kattan fazla değişen
  bir tespit aynı ize bağlanmıyor.
- **Doğum ve onay:** yeni iz yalnız sınıflandırıcının "hedef" olasılığı ≥ 0,9 olan bir tespitten
  doğuyor, var olan iz ≥ 0,5 ile sürüyor. Son 3 karenin 2'sinde görülen iz onaylanıyor, arka arkaya
  3 karede görülmeyen siliniyor. Yeni izin kapısı bilerek dar: çarpışma rotasındaki bir hedefin
  görüntüdeki açısal hızı ~0'dır, görüntüde hızla kayan bir hedef tehdit değildir.
- **Sınıf:** iz boyunca sınıf olasılıklarının ortalaması.

**τ, çarpışmaya kalan süre**, hedefin görüntüde ne hızla büyüdüğünden geliyor. Sabit hızla yaklaşan
bir nesnenin görünür boyu s ise τ = 1 / (d ln s / dt). Formül basit, gürültüsü değil: telefon
kliplerindeki ilk sürüm, yaklaşan hiçbir şey yokken karelerin %25–84'ünde τ < 15 s üretiyordu;
7 ile 8 piksel arasındaki tek bir piksellik oynama %14 "büyüme" demekti. Bu yüzden:

- Boy, lekenin alanının karekökü (tam sayı genişlikten daha pürüzsüz).
- Eğim son 1,5 saniyedeki tüm nokta çiftlerinin eğimlerinin medyanı (*Theil-Sen*): lekelerin
  birleşip ayrılmasından doğan sıçramalara dayanıklı.
- τ ancak pencerenin son üçte birindeki boy, ilk üçte birdekinin en az %10 fazlasıysa raporlanıyor.
- İz 1,2 saniyeden kısa, 6'dan az ölçüm içeriyor ya da hedef 10 pikselden küçükse τ "bilinmiyor"
  (−2); büyümüyorsa "yaklaşmıyor" (−1). MCU yalnız pozitif τ'ya bakıyor.

%10'luk eşik bir deneyimin sonucu. Başta %20'ydi; sabit hızla yaklaşan bir hedefte τ ancak gerçek
τ ~5 s'ye inince görünüyordu, MCU'nun "τ ≤ 10 s'de öner" kuralı fiilen 5 saniyeye düşüyordu.
Karşılaşma kampanyasında bu, kafa kafaya gelen hafif uçakta 6 karşılaşmanın 6'sında yakın geçiş
(NMAC) demekti. %10'la τ, gerçek τ ≈ 10,7 s iken görünmeye başlıyor; aynı karşılaşmalarda NMAC 0/6
(bölüm 10). Bilinen kusuru: eğim pencerenin ortalaması olduğu için τ ~0,7 s yüksek çıkıyor.

İzler tehlikeye göre sıralanıyor: önce yaklaşanlar (τ küçükten büyüğe), sonra açısal hızı küçük
olanlar (kerterizi sabit), sonra büyükler. Bridge MCU'ya yalnız en tehlikeli izi taşıyor; algının
kendi JSON çıktısında (kayıt ve hata ayıklama için) en tehlikeli 3 iz var.

### Canlı görüntü

Kartın kamera girişi bu sürümde laptop kamerasının Wi-Fi üzerinden yayınıdır (10 fps MJPEG,
`board/README.md`). Laptop kamerası 720p'yi yalnız 30 fps veriyor, kart ise saniyede ~10 kare
çözebiliyor; kareler bu yüzden laptopta seçiliyor. Bunun bir tuzağı var: ffmpeg'in `-r 10`
seçeneği, istemci bağlanana kadar biriken zaman boşluğunu kopya karelerle dolduruyordu (30 s
beklemede ~300 kopya). Bunun yerine kareler en az 0,099 s arayla `select` filtresiyle seçiliyor ve
`-fps_mode vfr` ile boşluk doldurulmuyor.

Kartta algı yalnız **en yeni** kareyi işliyor; yetişemediği kareleri atıyor, gecikme kuyrukta
birikmiyor. Yayın koparsa program kapanmıyor: 0,5 s arayla yeniden bağlanıyor, eski izleri siliyor.
Bu sürede rapor çıkmadığı için MCU tasarım gereği güvenli moda geçiyor.

`Tk_RATE` (görüntüdeki açısal hız) yer istasyonuna raporlanıyor ama v1'de uçağın kendi dönüşü
ondan çıkarılmıyor; Bridge onu MCU'ya taşımıyor, karar τ'ya dayanıyor. Bu, otopilotun yönelim
verisiyle v2'ye bırakıldı.

**Kod:** gozcu-model `gozcu/`, `board/perception.py`, `board/README.md`.

---

## 7. Model ve performans `[YAZILDI]`

### Veri ve etiketler

Sınıflandırıcı, Halmstad drone-detection-dataset'in görünür bant videolarından (640×512) kesilen
kırpıntılarla eğitildi (bölüm 13). 285 videonun 235'i kullanıldı: 114 dron, 51 kuş, 47 uçak, 23
helikopter. Çıkarılanlar: üçüncü taraf içeriği olan 49 YouTube klibi ve kare sayısı etiket sayısını
tutmayan 1 video (`data/manifests/halmstad_v.csv`).

Kırpıntılar karttaki hattın aynısıyla üretildi; yani model, kartta göreceği türden girdiyle eğitildi:

- **Hedef kırpıntıları:** etiket kutusuna düşen en güçlü aday, karttaki aday üreticinin o hedefi
  nasıl konumlayacaksa öyle kesildi (aday yoksa kutunun içindeki leke ölçülerek).
- **Arka plan kırpıntıları:** kutulardan uzak adaylar, yani aday üreticinin **gerçekten üreteceği**
  yanlış alarmlar. Bunların belli bir oranı bilerek düz gökyüzünden seçildi. Hedeflerin çoğu düz
  gökte, adayların çoğu ise ağaç ve bina dokusunda çıkıyordu; denge kurulmasa model "doku varsa arka
  plan" diye bir kısayol öğrenirdi.

Veri **oturum bazında** bölündü (~%70 eğitim, %15 doğrulama, %15 test). Aynı uçuştan kesilmiş ardışık
klipler neredeyse aynı görüntüleri içeriyor; video bazında bölmek, modelin test sahnesini eğitimde
görmesi demek olurdu.

**Etiket temizliği.** Arka plan sınıfına karışmış etiketsiz kuşları ve dronları bulmak için eğitim
verisi iki parçaya bölündü. Her parça, onu hiç görmemiş bir modelle puanlandı (*out-of-fold*).
Şüpheliler gözle incelendi ve 430 kırpıntı çıkarıldı: 130'u görsel olarak açıkça bir nesne, 164'ü
komşu karelerde yer değiştirdiği için nesne, 136'sı hedef pencerede ama merkezde değil
(`data/manifests/exclude_v1.csv`).

### Eğitim

| Ayar | Değer | Neden |
|---|---|---|
| Model | YOLO11n-cls, ImageNet ön eğitimli | En küçük Ultralytics sınıflandırıcısı; kartta batch 8 |
| Giriş | 96×96, gri (3 kanala kopyalanır) | Hız ile küçük hedefin ayrıntısı arasında orta değer |
| Süre | 60 epoch, kosinüs öğrenme hızı, erken durdurma kapalı | Doğrulama doğruluğu komşu epoch'larda 0,29'a kadar oynuyordu; erken durdurma bu gürültüye kanıp çok erken duruyordu |
| Rastgele silme, RandAugment | kapalı | 5 piksellik bir kuşu tamamen silebilir ya da bozabilir |
| Dikey ayna | kapalı | Gökyüzünde ışık yukarıdan gelir |
| Yatay ayna | açık | Gökte sağ ve sol simetrik |
| Parlaklık değişimi | `hsv_v 0.4` | Farklı güneş ve bulut koşulları |
| Sınıf ağırlığı | `cls_pw 0.5` | Az olan kuş sınıfı daha ağır, çok olan arka plan daha hafif |

Tarif: gozcu-model `configs/e4_full.yaml`. Ultralytics 8.4.220.

### Kartta hız (12–17 Aralık)

UNO Q 4 GB'ta, iki kaynakla. 12 Aralık: 720p 30 fps bir telefon klibi (141109), kartın kendisi
çözüyor. 13 ve 17 Aralık: HITL düzeni, laptop kamerasının Wi-Fi üzerinden 10 fps MJPEG yayını.

| Ayar ve kaynak | Kare/s | Toplam p95 | Yakalama → çıkış p95 |
|---|---|---|---|
| 64 aday, tam çözünürlük; 720p H.264 klip (ilk ayar) | ~1 | 1088 ms | — |
| 8 aday, yarım çözünürlük, 3 iş parçacığı; 720p H.264 klip | ~6,3 | ~168 ms | — |
| aynı ayar; klip dosyadan, oynatma hızı beklenmeden | ~10 | 103 ms | — |
| **aynı ayar; laptop kamerası, 10 fps MJPEG, 60 s (13 Aralık)** | **9,21** | **105 ms** | **118 ms** |
| aynı ayar; gerçek zincir, dron videosu, 45 s (17 Aralık) | 9,13 | 112 ms | 141 ms |

720p H.264'ü kartta çözmek işlemciyi algıyla paylaşıyor; 6,3 ile 10 arasındaki farkın nedeni bu.
MJPEG yayınında çözme ucuz ve algı kaynağa yetişiyor: 13 Aralık'ta kaynağın verdiği 567 karenin
553'ü işlendi. Bu ölçümde telefonda boş bir gökyüzü videosu vardı ve her karede 8 adayın 8'i de
sınıflandırıldı, yani sınıflandırıcı tam yükteydi; 60 s'de hiç iz açılmadı. İşlemci sıcaklığı 41–51 °C
(13 Aralık), 50–59 °C (12 Aralık). HITL düzeninde ≥ 8 Hz hedefi tuttu; tavanı kaynağın 10 fps'i
belirliyor (bölüm 10, 11). 17 Aralık satırı çekim sırasındaki ekrandan okundu; kayıt dosyası gelince
doğrulanacak.

### Hız ve doğruluk kararları

- **FP32, INT8 değil.** v1'in INT8'e çevrilmiş hali, her sınıftan 128 olmak üzere 512 örnek
  kırpıntıda karşılaştırıldı: hedef recall'u 0,961'den 0,859'a, 4 sınıf doğruluğu 0,771'den 0,621'e
  düştü. Asıl kayıp dron sınıfında: FP32'nin dron dediği 87/128 dron, INT8'de 9/128'e indi (39'u arka
  plan, 60'ı hava aracı sanıldı). Uçuş güvenliğinde en pahalı hata kaçırılan bir dron olduğu için
  FP32'de kalındı; hız başka yerden kazanıldı (gozcu-model `exports/v1/int8_vs_fp32.txt`).
- **8 aday, yarım çözünürlük.** Aynı telefon kliplerinde eski ayarın (64 aday, tam çözünürlük)
  gördüğü 189 izin 153'ü yeni ayarda kayboluyor. Bunların çoğu bulut ve çatı kaynaklı yanlış alarm,
  yani kaybolması iyi. Ama 2–4 piksellik kuşlar da kayboluyor ve martı izleri parçalanıyor
  (`tools/compare_cands.py`). Hızdaki ~6 katlık kazanç için bu bedel kabul edildi.
- **Eğitim ve kart aynı ön işlemle.** Kırpıntının 128'den 96'ya küçültülmesi Pillow ile yapılıyor,
  çünkü OpenCV'nin küçültmesi test kırpıntılarında tahminlerin %1,4'ünü değiştiriyordu (bölüm 6).

### Piksel boyutuna göre başarı ve kuş ↔ dron karışması

`tools/eval_cls.py` modeli test bölmesinde şu ölçülerle değerlendiriyor: hedef boyu dilimlerine
göre recall (< 8, 8–16, 16–32, 32–64, > 64 piksel), arka planın gökyüzü ve doku zemininde ayrı yanlış
alarm oranı, 4×4 karışıklık matrisi ve kuş → dron, dron → kuş oranları. Yalnız toplam doğruluğa
bakmak yanıltıcı olurdu: arka plan çoğunlukta olduğu için her şeye "arka plan" diyen bir model bile
yüksek doğruluk alırdı.

### v1 test sonuçları

Test bölmesi 4454 kırpıntı; bu oturumlar eğitimde de doğrulamada da görülmedi. Karar argmax ile;
kartta çalışan model (`gozcu_v1_cls96_fp32_b8.tflite`) bu eğitimin (`e4_v1_full`, 60. epoch)
export'u: 512 örnek kırpıntıda çıkışları laptoptaki export'la birebir aynı. Eğitimde yalnız Halmstad
verisi kullanıldı (`data/crops/halmstad_v1`).

**Hedef recall** (dron, kuş ya da hava aracına "arka plan değil" demek) **0,957**; arka planda yanlış
alarm **0,012** (gökte 0,008, dokuda 0,017). Boyuta göre hedef recall (parantezde örnek sayısı):

| Hedef boyu (px) | < 8 | 8–16 | 16–32 | 32–64 | > 64 |
|---|---|---|---|---|---|
| Dron | 0,87 (273) | 0,98 (321) | 1,00 (458) | 1,00 (87) | 1,00 (7) |
| Kuş | 1,00 (229) | 1,00 (229) | 0,97 (80) | 0,92 (12) | – |
| Hava aracı | 0,98 (154) | 0,99 (147) | 0,88 (43) | 0,86 (349) | 1,00 (54) |
| **Hepsi** | **0,94 (656)** | **0,99 (697)** | **0,98 (581)** | **0,89 (448)** | **1,00 (61)** |

![v1 karışıklık matrisi, test](model/edeler_v1_confusion_test.png)

| Sınıf | Precision | Recall | n |
|---|---|---|---|
| Dron | 0,833 | 0,786 | 1146 |
| Kuş | 0,691 | 0,915 | 550 |
| Hava aracı | 0,646 | 0,477 | 747 |
| Arka plan | 0,949 | 0,988 | 2011 |

Kuş → dron 0,069, dron → kuş 0,013, dron → hava aracı 0,161.

**Nasıl okunmalı.** Gözcü'de iz, sınıftan bağımsız olarak `1 − p(arka_plan)` ile açılır; sınıf yalnız
YKİ'deki etikette kullanılır, kaçınma kararına girmez. Bu yüzden güvenlik açısından önemli sayı,
hedefin arka plan sanılma oranı: dronların %3,9'u, kuşların %0,5'i, hava araçlarının %7,8'i. Hava aracı
sınıfının düşük recall'u (0,477) ve dronların %16'sının hava aracı sanılması etiketi yanlış yapar ama
kaçınmayı engellemez. En zayıf yer 8 pikselden küçük dronlar (0,87).

Kaynak: gozcu-model `tools/eval_cls.py` çıktısı (`runs/classify/e4_v1_full/eval_test.txt`; `runs/`
boyutu yüzünden repoda değil).

**Kod:** gozcu-model `tools/build_crops_halmstad.py`, `tools/make_folds.py`, `tools/apply_exclude.py`,
`configs/e4_full.yaml`, `tools/eval_cls.py`, `tools/compare_cands.py`, `tools/export_board.py`.

---

## 8. MCU karar mantığı `[YAZILDI]`

MCU'nun işi algının raporunu güvenli bir eyleme çevirmek, ya da çevirmemek. Kurallar bilerek az ve
basit: her biri bir cümleyle söylenebiliyor ve bilgisayarda test edilebiliyor.

### Ne zaman öneri

Bir öneri için üçü birden gerekiyor:

1. MPU yaşıyor ve algı taze (iki watchdog da sessiz, bölüm 3),
2. en tehlikeli iz **yaklaşıyor** (τ > 0; "bilinmiyor" ve "yaklaşmıyor" asla öneri doğurmaz),
3. **τ ≤ 10 s**.

Aynı tehdit için iki kez öneri yapılmıyor: karara bağlanmış bir iz kimliği bir daha öneri almıyor.
Kaçınma sürerken ya da güvenli moddayken de yeni öneri yok.

τ'nun bu sınırda hazır olmasının neden önemli olduğu karşılaşma kampanyasında görüldü: kafa kafaya
gelen hafif uçakta öneri çarpışmadan 5 s önce geldiğinde 6 karşılaşmanın 6'sı yakın geçiş (NMAC)
oldu, 9 s önce geldiğinde hiçbiri (bölüm 6, 10).

### Hangi manevra

Manevra en tehlikeli izin kameradaki açısından seçiliyor:

- Hedef **belirgin biçimde yukarıda ya da aşağıdaysa** (|EL|, |AZ|'den en az 3° büyük ve 5°'den
  fazla): yukarıdakinden **alçal**, aşağıdakinden **tırman**.
- **Neredeyse tam karşıdaysa** (|AZ| ≤ 5°): **sağa dön**, karşılaşan uçakların kuralı gibi.
- Değilse **hedeften uzağa dön**: soldakinden sağa, sağdakinden sola.

### Uçuş zarfı: öneri hangi durumda reddedilir

Her öneri, uçulmadan önce sırayla bu denetimlerden geçiyor. İlk takılan neden yer istasyonuna
`G_WHY` olarak bildiriliyor ve ortadaki LED (D8) yanıyor:

| Sıra | Koşul | Neden (`G_WHY`) |
|---|---|---|
| 1 | ARM/INHIBIT anahtarı INHIBIT'te | anahtar (4) |
| 2 | Yatış > 45° ya da yunuslama > 25° | uçuş zarfı dışı (1) |
| 3 | Alçalma, uçağı eve göre 30 m'nin altına indirecek | asgari irtifa (2) |
| 4 | Tırmanış, hava hızı 12 m/s'nin altındayken | hız sınırı, tutunma kaybı riski (3) |

Bu kurallar SITL'de gerçek otopilotla da görüldü (12 Aralık). Uçak 60 m'deyken yukarıdan gelen
tehdit için alçalma asgari irtifa nedeniyle reddedildi (60 − 40 = 20 m). Kare görevin köşesinde,
uçak 45°'den fazla yatmışken gelen bir öneri de zarf dışı diye reddedildi. Bu ikincisi
planlanmamıştı ama tam olarak olması gereken buydu.

### Kaçınma nasıl uçuluyor

MCU otopilota tek bir komut gönderiyor: `MAV_CMD_DO_REPOSITION`. Komut, uçağı GUIDED moda geçirip
bir noktaya yöneltiyor. Nokta uçaktan 400 m ileride: dönüşte rotanın 60° sağında ya da solunda,
dikey manevrada tam önde 40 m yukarıda ya da aşağıda. Uçak noktaya varırsa 80 m yarıçapla bekliyor.
Komut bir kez gidiyor ve yalnız otopilot 1 s içinde cevap vermezse tekrarlanıyor (toplam 3 deneme).
Her tekrar ArduPlane'in yolunu baştan çizdiği için gereksiz tekrar istenmiyor.

Bu sırada LED'ler manevranın yöneldiği kenarı gösteriyor: tırmanışta üst iki köşe (D6+D7),
alçalışta alt iki köşe (D9+D10), sola dönüşte sol iki köşe (D6+D9), sağa dönüşte sağ iki köşe
(D7+D10).

### Ne zaman bitiyor

Kaçınmanın tek bir çıkışı var:

- **Tehdit geçtikten 1 s sonra** uçak önceki moduna (görevdeyse AUTO'ya) geri veriliyor. "Tehdit
  geçti" demek, yaklaşan iz kalmadı **ve** son görülen τ doldu demek: son görülme anı + son τ.
- **En geç 20 s sonra**, ne olursa olsun.
- **Pilot devralırsa** (mod GUIDED'dan başka bir moda geçerse) MCU hiçbir şey göndermiyor; uçak
  pilotta.

"Tehdit geçti"nin neden iz kaybolunca değil τ dolunca dendiği kampanyada ortaya çıktı. Dönüş, hedefi
kısa sürede kameranın görüş alanından çıkarıyor. İz kaybolunca bırakmak, uçağı en yakın geçişten
~7 s önce geri veriyordu ve AUTO onu yeniden hedefe doğru çeviriyordu. τ'yu beklemek uçağı en yakın
geçişten 1–2 s sonra geri veriyor; bedeli, rotadan biraz daha fazla sapmak. Aynı kural algı kaybında
da işe yarıyor: kaçınma ortasında MPU susarsa kaçınma son τ dolana kadar sürüyor.

### Modlar

Sözleşme üç mod tanımlıyor; kartta çalışan ana sketch (v1) yalnız AUTO'yu uyguluyor:

| Mod | Ne olur | v1 |
|---|---|---|
| WARN | Yalnız uyarır ve kaydeder; öneri yok | tasarlandı |
| CONFIRM | Öneri yapar, operatör yer istasyonundan süre dolmadan onaylarsa uçar | tasarlandı |
| AUTO | Öneriyi hemen kendisi karara bağlar; zarf uygunsa uçar | **uygulandı** |

WARN ve CONFIRM'ün yer istasyonu tarafı hazır (mod ve onay komutları, onay süresinin gösterimi; `tools/fake_gozcu.py` ile
denendi); kartın MCU'su bugün yer istasyonunun mod ve onay komutlarına "desteklenmiyor"
(`MAV_RESULT_UNSUPPORTED`) diye cevap veriyor. Tasarımda operatörün kararı öneri kimliğini taşıyor
(`G_PROP`), bu yüzden geç gelen bir tıklama başka bir öneriyi onaylayamaz; zarf denetimi ve fiziksel
anahtar operatörün de önünde kalıyor.

**Öneri kuralı (ana sketch):** τ ≤ 10 s'ye inen yaklaşan bir ize bir kez öneri yapılıyor; uçulan bir
izin kimliği (son 8 kimlik) bir daha öneri almıyor. MCU'nun reddettiği bir öneri (zarf, anahtar)
2 s sonra yeniden deneniyor, çünkü anahtar ARM'a alınabilir ya da uçak zarfa dönebilir; aynı nedenle
tekrarlanan ret yer istasyonuna bir kez bildiriliyor. MPU yeniden başlarsa iz kimlikleri 1'den
başladığı için karara bağlanmış kimlikler unutuluyor.

### Gömülü uygunluk ve testler

- `mcu/avoid.cpp` Cortex-M33 için `-Os` ile 844 bayt kod. Yığın (heap) kullanmıyor, double
  kullanmıyor (STM32U585'te tek duyarlıklı FPU var); konumlar GPS'in verdiği gibi derece × 10⁷ tam
  sayıda kalıyor, yalnız kaçınma noktasının uzaklığı float'la hesaplanıyor.
- Aynı mantığın Python ikizi (`tools/avoid.py`) SITL'de uçuruldu; `tests/test_avoid_cpp.py` C++'ı
  onunla karşılaştırıyor: manevra seçimi bir açı ızgarasında, ret nedenleri ve kaçınma noktası
  3000'er rastgele durumda (nokta ~2 cm içinde), akış (bitiş, τ bekleme, 20 s, pilotun devralması,
  cevapsız komut) 300 rastgele koşuda aynı adımda bitiyor.
- `tests/test_gozcu_link.py` iki watchdog'u sınırlarında deniyor (149/150 ms, 349/350 ms), `millis()`
  sayacı taşarken de.
- `mcu/host/`, C++ kodunu olduğu gibi bilgisayarda derleyip SITL'deki otopilotu MCU'nun portundan
  uçuruyor; yukarıdaki SITL gözlemleri bununla yapıldı.

- `mcu/sketch/sketch.ino` (kartta çalışan ana sketch) bilgisayarda aynı kodla derlenip SITL'e karşı
  uçuruldu; arada mavlink-router'ın yerine geçen bir araç, yer istasyonunun Gözcü modülünü besledi
  (`tools/sketch_listen.py`): öneri, kaçınma, INHIBIT reddi, güvenli mod ve "desteklenmiyor" cevabı
  yer istasyonunda beklendiği gibi göründü (13 Aralık).

**Kod:** gozcu-gcs `mcu/sketch/sketch.ino`, `mcu/avoid.h`, `mcu/avoid.cpp`, `mcu/gozcu_link.h`,
`mcu/example.ino`, `tools/avoid.py`, `docs/message_contract.md`.

Ana sketch kartta da çalıştı (13 ve 17 Aralık): kamerasız kaçınma, iki ret ve gerçek zincir (bölüm 9, 10).

---

## 9. Test yöntemi `[KISMEN]`

Bir İHA güvenlik sistemini doğrudan uçuşta denemek hem riskli hem de bu yarışmanın süresinde mümkün
değil. Gözcü bu yüzden üç katmanda sınandı. Her katmanın neyi ölçtüğünü ve **neyi ölçmediğini**
ayrı yazıyoruz; bölüm 10'daki her sonuç bu katmanlardan birine dayanıyor.

```mermaid
flowchart TB
    A["1 · Bilgisayarda<br/>birim ve uçtan uca testler<br/>mantık doğru mu?"] --> B
    B["2 · SITL karşılaşma kampanyası<br/>gerçek otopilot, sanal hedef<br/>karar ve kaçınma işe yarıyor mu?"] --> C
    C["3 · Masada HITL<br/>gerçek kart, simüle uçak<br/>kartta zamanlamalar tutuyor mu?"]
```

### 1. Bilgisayarda

- **Testler:** gozcu-gcs'te 334 test (yer istasyonu, MCU'nun C++ kodu ve Python ikizi, Bridge
  bağlantısı, gecikme ölçerin aritmetiği; tarayıcı kodunun 50 testi dahil).
- **Uçtan uca gecikme, kartsız:** gerçek `perception.py`, LED'i yanıp sönen bir 10 fps MJPEG yayını
  ve router'ın yerine geçen bir program. 51 LED değişiminde p50 71 ms, p95 117 ms, kayıp yok. Bu
  yalnız ölçüm zincirinin mantığını doğruluyor; laptopta bir kare ~13 ms işleniyor, kartta ~170 ms.
- **MCU kodu SITL'e karşı:** `mcu/host/`, MCU'nun C++ kodunu olduğu gibi bilgisayarda derleyip
  gerçek ArduPlane SITL'i MCU'nun portundan uçuruyor.

**Ölçmediği:** kartın gerçek hızı ve gerçek zamanlamaları.

### 2. SITL karşılaşma kampanyası

`tools/encounters.py`, MCU'nun karar ve kaçınma mantığını gerçek bir otopilota karşı 54 kez uçuruyor
(ArduPlane 4.7.3 SITL). Uçak 100 m'de, 8 km'lik düz kenarlı bir pist görevinde. Düz bir kenarda
sanal bir hedef başlatılıyor:

| | |
|---|---|
| Karşılaşma türleri | kafa kafaya, yandan kesen, arkadan yetişen |
| Hedefler | hafif uçak (10 m, 25–40 m/s), büyük dron (3 m, 15–25 m/s), küçük dron (0,5 m, 8–15 m/s) |
| Tekrar | her tür × hedef için 6, toplam 54 |
| Kaçınma olmasa | hedef 0–20 m'den geçecek şekilde kuruluyor |

Hedefin izleri geometriden geliyor, ama algı hattının sınırları bilerek içine konuyor. Böylece sonuç
gerçek sistem için bir şey ifade ediyor:

- Hedef yalnız kameranın görüş alanında ve gökyüzüne karşı görülüyor (gökyüzü maskesi ufkun altını
  atıyor), en az 4 piksel olduğunda. 4 pikselden küçükler yarım çözünürlükte kayboluyordu
  (telefon kliplerinde ölçüldü).
- İz 0,35 s görüldükten sonra raporlanıyor (~6 Hz'de 3 karenin 2'si).
- τ, Tracker'ın kuralının aynısıyla hesaplanıyor: 1,5 s'lik pencere, Theil-Sen eğimi, %10 büyüme
  şartı, 10 pikselden küçükte "bilinmiyor".
- Her şey 0,25 s gecikmeyle ve açılarda küçük bir gürültüyle raporlanıyor.

**Ölçtüğü:** karar ve kaçınma zincirinin, gerçek bir otopilotun gerçek uçuş dinamiğiyle ne kadar
mesafe kazandırdığı. **Ölçmediği:** algının kendisi. Kampanyadaki kamera ideal: yanlış alarm yok, sınıf
hatası yok ve görüş açısı varsayılan 70°.

### 3. Masada HITL (hardware in the loop)

```mermaid
flowchart LR
    SITL["ArduPlane SITL<br/>(bilgisayar)"] <--> MR["mavlink-router<br/>(bilgisayar)"]
    MR <--> GCS["Yer istasyonu"]
    MR <-->|"USB-TTL<br/>Serial1"| MCU["UNO Q · MCU"]
    PHONE["Telefonda<br/>yaklaşan hedef videosu"] -.-> CAM["Laptop kamerası"]
    CAM -->|"Wi-Fi, MJPEG 10 fps"| MPU["UNO Q · MPU<br/>perception.py"]
    MPU -->|Bridge| MCU
```

Kart masada duruyor ama simüle uçağı gerçekten uçuruyor. Uçak SITL'de, mavlink-router onu yer
istasyonuna ve bir USB-TTL dönüştürücü üzerinden MCU'nun Serial1'ine bağlıyor. MCU, bir uçakta
otopilotla nasıl konuşacaksa öyle konuşuyor. MPU'da gerçek algı çalışıyor; laptop kamerası, telefonda ya da
tablette oynatılan yaklaşan hedef videosunu çekip karta yayınlıyor.

Kartta bu düzenle denenenler (13–26 Aralık): kamerasız kaçınma (dört yönün dördü), iki ret (anahtar INHIBIT; 60 m'de alçalma, asgari irtifa), 60 s'lik canlı
hız ölçümü ve gerçek zincir. Bridge'de her denemede gönderilen 362 mesajın hiçbiri hata vermedi.

İki zamanlama için kartta ölçüm yöntemi hazırlandı ama bu sürümde uygulanamadı (bölüm 10, 11):

- **Kameradan karara gecikme:** ayrı bir ölçüm sketch'i, D8'deki LED'i 0,8–1,5 s arası rastgele
  aralıklarla yakıp söndürüyor. Kamera LED'i görüyor, algı her karede LED bölgesinin parlaklığını
  Bridge'den gönderiyor, MCU da "LED değişti → MPU gördü" süresini **kendi saatiyle** ölçüyor.
  Ölçülen zincir: kamera, Wi-Fi yayını, çözme, algının tamamı ve Bridge. Rastgele aralık, LED'in
  karelerle aynı ritme girmesini önlüyor. 100 değişimden p50, p95 ve en kötü değer çıkıyor.
- **Güvenli moda geçiş:** algı süreci `kill -STOP` ile dondurulduğunda MPU susuyor, laptoptaki yayın
  `pkill -STOP` ile dondurulduğunda algı bayatlıyor. MCU her seferinde son mesajdan ne kadar sonra
  fark ettiğini yazıyor ve D5'i yakıyor. Bu bir üst sınır: MCU, MPU'nun ne zaman donduğunu değil, onu
  en son ne zaman duyduğunu biliyor.

Bu iki süre yer istasyonundan ölçülemezdi, çünkü telemetri hattı kendi gecikmesini ekler. Bu yüzden
ölçümü MCU'nun kendisi yapıyor.

**Ölçmediği:** gerçek uçuş (titreşim, gerçek pozlama, uçağın dönüşü) ve kartın kendi kamerası.

İki diyagramın resim hali: `docs/diyagram/edeler_test_katmanlari.png`, `edeler_hitl.png` (İngilizceleri
`edeler_test_layers.png`, `edeler_hitl_en.png`).

![Kamera tablete bakıyor, algı ve karar kartta](gorsel/edeler_kamera_duzeni.jpg)

*Tabletteki üçüncü taraf video bulanıklaştırıldı.*

**Tam zincir, bilgisayarda (26 Aralık):** kart yerine aynı sketch bilgisayara derlenir ve Bridge
soketini kendisi dinler (`/tmp/gozcu_sketch bridge`); gerisi aynıdır: video akışı → `perception.py` →
`gozcu_hb`/`gozcu_trk` → sketch → mavlink-router → SITL. Komutlar `mcu/README.md`'de. *Göstermediği:*
kartın hızı ve gerçek kamera.

**Kod:** gozcu-gcs `tools/encounters.py`, `tools/encounter_geom.py`, `mcu/host/`,
`mcu/latency_test/`, `docs/olcum_gunu.md`.

---

## 10. Sonuçlar ve taahhüt edilen hedefler `[ÖLÇÜM]`

**Amaç:** Hedef ↔ ölçüm ↔ sonuç tek tabloda; tutmayanlar da.

**Hedef tablosu**

| Hedef | Nasıl ölçüldü | Sonuç | Kaynak |
|---|---|---|---|
| Algı ≥ 8 Hz | kart, HITL düzeni (laptop kamerası, 10 fps MJPEG), 60 s | ✓ 9,21 kare/s; kart 720p H.264'ü kendisi çözerken 6,3 (bölüm 7, 11) | 13 Ara `[A1]` (`canli_60s.jsonl`), 12 Ara |
| Kameradan karara gecikme p95 < 250 ms | LED testi, 100 değişim | **ölçülmedi.** Algının kendi içinde yakalamadan çıkışa p95 118 ms (gerçek zincirde 141 ms); kamera aktarımı ve Bridge bu sayıda yok | 13 Ara `[A1]`, 17 Ara ekran |
| Güvenli mod: MPU sustu < 200 ms | `kill -STOP`, 10 tekrar | **süre ölçülmedi.** Eşik 150 ms, sınırı bilgisayarda test edildi (149/150 ms); kartta algı durunca YKİ'de `Safe mode: MPU silent` görüldü | `test_gozcu_link.py`, 17 Ara video |
| Güvenli mod: kamera dondu < 500 ms | `pkill -STOP ffmpeg`, 10 tekrar | **süre ölçülmedi.** Eşik 350 ms, sınırı bilgisayarda test edildi (349/350 ms); kartta algı açılırken `Safe mode: perception stale` görüldü | `test_gozcu_link.py`, 17 Ara video |
| Zarf dışı önerilerin tamamı reddedilir | bilgisayarda 3000 rastgele durum; kartta INHIBIT ve asgari irtifa | ✓ testlerde; ✓ kartta ikisi de reddedildi | `test_avoid_cpp.py`, 13 Ara `[B3]`, `[B3b]` |
| ≥ 50 karşılaşma | SITL kampanyası | ✓ 54 | `docs/kampanya/kampanya_g110.txt` |
| Gözcü açık/kapalı en yakın geçiş | SITL kampanyası | aşağıdaki tablo | `docs/kampanya/kampanya_g110.txt` |
| Piksel boyutuna göre başarı | `eval_cls.py`, test bölmesi (4454) | hedef recall < 8 px 0,94, 8–16 px 0,99; < 8 px dron 0,87 (bölüm 7) | `e4_v1_full/eval_test.txt` |
| Kuş ↔ dron karışması | `eval_cls.py`, test bölmesi | kuş → dron 0,069, dron → kuş 0,013 (bölüm 7) | `e4_v1_full/eval_test.txt` |

**Kampanya özeti** (SITL ArduPlane V4.7.3, 54 karşılaşma, 60° dönüş, +1 s; τ modeli Tracker kuralıyla aynı)

| | min_growth 1,20 | **min_growth 1,10** |
|---|---|---|
| Hafif uçak, kafa kafaya: öneri, çarpışmadan kaç s önce | 5 s | 9 s |
| Hafif uçak, kafa kafaya: en yakın geçiş | 89 m | **202 m** |
| Hafif uçak, kafa kafaya: NMAC | 6/6 | **0/6** |
| Kaçınma yapılan karşılaşmalarda NMAC | 30/30 | 21/27 |
| AUTO'ya dönüş | 54/54 | 54/54 (CPA'dan ~2 s sonra) |
| Kaçınmada rotadan sapma (medyan) | 181 m | 251 m |

- Bütün karşılaşmalarda (öneri olsun olmasın) NMAC 1,10'da 48/54; tablo satırı "21/27" yalnız
  öneri yapılan karşılaşmaları sayıyor. Metinde ikisi de anlamıyla yazılacak (bölüm 11).
- Zayıf hücreler açıkça yazılır: yandan kesen hafif uçak 6'nın 5'inde görüş alanına girmiyor;
  kafa kafaya küçük dron 6'nın 4'ünde τ yok, 2'sinde görülmedi (son ana kadar < 10 px); kafa kafaya
  büyük dron öneri 5 s önce, en yakın geçiş 6 → 90 m ama yine NMAC.
- **Kartta dört yön (26 Aralık, sentetik tehdit):** soldan → sağa dönüş, D7+D10, yön 8° → 79°;
  sağdan → sola dönüş, D6+D9, 338° → 272°; yukarıdan → alçalma, D9+D10, 100 → 85 m; aşağıdan →
  tırmanma, D6+D7, 100 → 134 m. Tehdit programı bitince kalp atışı kesildi, D5 yandı.
- **Gerçek dronla tam zincir (26 Aralık, bilgisayarda):** `V_DRONE_001` 9 kare/s ağ yayını olarak
  verildi. 5 koşunun 5'inde ilk öneri dronun kendisinden geldi (iz 1, dron, τ 7,8 s), karar sağa
  dönüş oldu, uçak 91°'den 161°'ye döndü. Dron ağaç hattının altına indikten sonra ufuktaki bir bina
  ve ağaçlar dron sanıldı; birinin τ'su yarım saniye 11 s'nin altında kaldı ve kaçınmayı 13 s'ye uzattı.
- **Kartta canlı kamerayla (17 ve 26 Aralık):** ekranda oynayan videodan gelen öneriler SITL'deki uçağı
  döndürdü (17 Aralık'ta #13 ve #14, ikisi de sağa; #13 20 s sınırıyla bitti). Bu, zincirin kartta
  çalıştığını gösterir, tespitin doğruluğunu değil: önerileri hangi nesnenin açtığı kaydedilmedi;
  26 Aralık kaydındaki tetikleyici büyük olasılıkla dron değil, yerdeki bir nesneydi (yanlış alarm).
- **Canlı yanlış alarm:** 60 s'lik boş gökyüzü videosunda (13 Aralık) hiç iz açılmadı.
- Yanlış öneri: `tools/find_demo_clips.py` taraması (291 video; öneri üreten klip 1,20'de 123,
  1,10'da 148); telefon kliplerinde çatı/bina kaynaklı yanlış öneriler (141551, 141604).

**Kaynaklar:** devir notu §4, `docs/olcum_gunu.md`, `docs/kampanya/kampanya_g110.txt`,
`docs/kampanya/kampanya_g120.txt`.

**Doğrulanmalı:** "Gözcü kapalı" satırı için ayrı koşu yok; taban çizgisi kurulum gereği planlanan
0–20 m geçiştir. Bu ifade kampanya tablosuyla karşılaştırılıp öyle yazılacak.

---

## 11. Sınırlamalar `[YAZILDI]`

Neyin kanıtlanmadığını okuyucu bizden duysun diye bu bölüm var. Sıralama, sonucu en çok etkileyenden
başlıyor.

### Kampanyada çoğu karşılaşma hâlâ yakın geçiş

Karşılaşma kampanyasında (bölüm 9, 10) Gözcü kaçınırken bile 54 karşılaşmanın 48'i NMAC sayıldı. NMAC'i
tamamen önleyen tek durum kafa kafaya gelen hafif uçak (6'da 0); orada öneri çarpışmadan ~9 s önce
geliyor ve en yakın geçişin medyanı 202 m. Diğer durumlarda Gözcü mesafeyi açıyor ama 152 m'ye
yetmiyor. Örneğin kafa kafaya büyük dronda planlanan 6 m'den medyan 90 m'ye, arkadan yetişen büyük
dronda 11 m'den 94 m'ye çıkıyor. Nedenleri tek tek:

- **Görüş alanı:** tek, ileri bakan bir kamera var (varsayılan 70° yatay görüş). Yandan kesen hafif
  uçak 6 karşılaşmanın 5'inde, yandan kesen büyük dron 3'ünde görüş alanına hiç girmedi.
- **Küçük hedef:** küçük dron (0,5 m) son ana kadar 10 pikselin altında kalıyor, τ "bilinmiyor"
  kalıyor. Kafa kafaya küçük dronda 6 karşılaşmanın 4'ünde τ hiç çıkmadı, 2'sinde hedef hiç görülmedi.
- **Geç τ:** τ ancak gerçek τ ~10,7 s'ye inince görünüyor ve ~0,7 s yüksek; üstelik hedefin önce 10
  piksele ulaşması gerekiyor. 3 m'lik büyük dron bu boya 10 m'lik hafif uçaktan çok daha geç ulaşıyor,
  kafa kafaya gelişte öneri yalnız ~5 s önce geliyor.
- **Manevra:** 60° dönüş ve ±40 m, hızlı yaklaşan bir hedeften 152 m açmaya her zaman yetmiyor.

Kampanyadaki kamera ayrıca ideal: yanlış alarm, sınıf hatası ve kaçırılan kare yok. Gerçek algıyla
sonuçlar daha kötü olabilir.

### Hız kaynağa bağlı

HITL düzeninde kart 9,2 kare/s işliyor ve ≥ 8 Hz hedefi tutuyor, ama pay az: tavan kaynağın 10 fps'i
ve algı kare başına ~105 ms'ye (p95) kadar çıkıyor. Kart 720p H.264'ü kendisi çözmek zorunda kalınca
çözme aynı dört çekirdeği algıyla paylaşıyor ve hız 6,3 kare/s'ye düşüyor. Kartın kendi kamerasıyla hız
ölçülmedi. Yapılabilecekler: donanımsal video çözme, kameradan daha düşük çözünürlükte okuma, INT8'in
dron recall'unu düşürmeyen bir nicemleme (bölüm 7).

### Kartta ölçülemeyenler

Kameradan karara gecikme (LED yöntemi) ve güvenli moda geçiş süreleri için yöntem ve ölçüm sketch'i
hazır (`mcu/latency_test/`, bölüm 9) ama kartla çalışılabilen sürede uygulanamadı. Bunların yerine:
algının kendi içindeki gecikme (p95 118 ms) kartta ölçüldü; watchdog eşikleri bilgisayarda sınırlarında
test edildi ve iki güvenli mod da kartta görüldü. Uçtan uca gecikme ve fark etme süreleri sayı olarak
iddia edilmiyor.

### Test düzeni uçuş değil

- **Gerçek uçuş yok.** Doğrulama SITL ve masada HITL'den ibaret; titreşim, gerçek pozlama, güneşe
  bakış ve uçağın kendi dönüşü denenmedi.
- **Kamera kartın değil.** Görüntü laptop kamerasından Wi-Fi ile geliyor, hedef telefonda oynatılan
  bir video. Ekran ve kamera τ'yu değiştirmiyor (τ büyüme oranından geliyor), ama hedefin piksel boyunu
  ve kontrastını değiştiriyor.
- **Görüş açısı varsayım.** Hem algı hem kampanya 70° yatay görüş açısıyla hesaplıyor; laptop
  kamerasınınki ölçülmedi.

### Algı

- **Gökyüzü maskesi** düz uçuşu ve ileri bakan kamerayı varsayıyor. Büyük yatışta ufuk döner, maske
  döndürülmüyor. Ufkun altında, yer zemininde uçan hedefler hiç aranmıyor. Telefon kliplerinde çatı ve
  bina kaynaklı yanlış öneriler hâlâ var (141551, 141604).
- **8 aday ve yarım çözünürlük** 2–4 piksellik kuşları kaçırabiliyor, martı izlerini parçalayabiliyor
  (bölüm 7).
- **`Tk_RATE`** v1'de uçağın kendi dönüşü çıkarılmadan hesaplanıyor. MCU'ya gitmiyor ve hiçbir karar
  ona dayanmıyor; ama takipçi, yaklaşmayan izleri sıralarken ona bakıyor (bölüm 6) ve uçak dönerken bu
  sıralama yanılabilir.
- **Veri** ağırlıkla tek bir veri setinden (Halmstad: İsveç, gündüz, en fazla 200 m'deki dronlar).
  Başka kamera, ışık ve iklimde doğruluk ölçülmedi.

### Sistem

- **Mesaj sözleşmesi** v1 bir taslak.
- **Yer istasyonunda operatör kilidi yok.** Varsayılan olarak yalnız kendi bilgisayarından erişilebilir,
  ama sayfasını açabilen herkes komut gönderebilir.
- **Tek kamera, tek hedef.** MCU yalnız en tehlikeli izi alıyor; aynı anda iki tehdit için bir
  koordinasyon yok.

**Kaynaklar:** gozcu-gcs `docs/kampanya/kampanya_g110.txt`; gozcu-model `gozcu/sky.py`; bölüm 6, 7, 9.

---

## 12. Kendin kur `[KISMEN]`

Bu bölüm, Gözcü'yü masada, simüle bir uçakla kurup bölüm 10'daki ölçümleri yeniden almak için gereken
adımları sırayla veriyor. Her adımın sonunda neyin görülmesi gerektiği yazıyor; bir adım tutmuyorsa
sonrakine geçmeyin.

### Gerekenler

**Donanım:** Arduino UNO Q 4 GB, USB-C hub, 6 LED ve dirençleri, bir anahtar (ARM/INHIBIT), 3,3 V lojik
bir USB-TTL dönüştürücü (MCU pinleri 3,3 V), breadboard ve kablolar, 720p MJPEG verebilen bir kamera
(testlerde laptop kamerası). Bağlantılar bölüm 5'teki pin tablosunda.

**Bilgisayar:** Ubuntu 24.04 (Python 3.12), `ffmpeg`, Arduino App Lab, ArduPilot SITL (ArduPlane
4.7.3 ile denendi), mavlink-router. Kart ve bilgisayar aynı Wi-Fi ağında olmalı.

### 1. Kartta algı

Kartın Linux tarafında, bir terminalde:

```bash
git clone https://github.com/EmirAkay-007/gozcu-model.git && cd gozcu-model
bash board/setup.sh                                 # .venv-board: NumPy, OpenCV, LiteRT, msgpack, Pillow
source .venv-board/bin/activate
gh release download v1-model -D models/v1           # model kodla gelmez, Release'te durur
```

Beklenen: `models/v1/` içinde `gozcu_v1_cls96_fp32_b8.tflite`.

### 2. Kamera yayını

Bilgisayarda, ayrı bir terminalde açık kalacak bir döngü. Kamerayı 10 fps MJPEG olarak yayınlar;
neden böyle olduğu bölüm 6'da:

```bash
v4l2-ctl -d /dev/video0 -c exposure_dynamic_framerate=0 -c power_line_frequency=1
while true; do
  ffmpeg -hide_banner -loglevel warning -f v4l2 -input_format mjpeg -video_size 1280x720 -framerate 30 -i /dev/video0 \
         -vf "select='isnan(prev_selected_t)+gte(t-prev_selected_t\,0.099)'" -fps_mode vfr \
         -c:v mjpeg -q:v 3 -f mpjpeg -listen 1 http://0.0.0.0:8090/cam.mjpg
  sleep 0.5
done
```

Kartta, bilgisayarın IP adresiyle algıyı dene:

```bash
python board/perception.py --source http://<BILGISAYAR-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --duration 30 --out -
```

Beklenen: her kare için bir JSON satırı; 30 s sonra kare hızı ve gecikmenin özeti.

### 3. MCU

Arduino App Lab'de yeni bir app açın. Sketch klasörüne gozcu-gcs'ten `mcu/sketch/sketch.ino`'yu ve
yanına `mcu/gozcu_link.h`, `mcu/avoid.h`, `mcu/avoid.cpp`'yi koyun (tek kaynak `mcu/`'da; sketch
klasöründekiler kopya). App Lab'in kütüphane yöneticisinden iki kütüphane ekleyin: **MAVLink**
(Oleg Kalachev; MAVLink 2'nin C kütüphanesi) ve **Arduino_RouterBridge**. Ayrıntılar
`mcu/README.md`'de. Sketch çalışırken kartta Bridge'i deneyin:

```bash
python board/bridge_out.py --check
```

Beklenen: `gozcu_trk: the sketch answered` ve `heartbeats: ~60 sent, 0 failed`.

### 4. Yer istasyonu ve simülasyon

```bash
git clone https://github.com/EmirAkay-007/gozcu-gcs.git && cd gozcu-gcs
./start.sh                                          # ilk çalıştırma kurar; sonra http://127.0.0.1:8000
```

SITL kurulumu `sim/README.md`'de. HITL'de mavlink-router; SITL'i, yer istasyonunu ve MCU'nun bağlı
olduğu USB-TTL'i birbirine bağlıyor. MCU'nun uç noktasında yalnız MCU'nun ihtiyaç duyduğu mesajlar
geçiyor (`docs/message_contract.md`):

```ini
[TcpEndpoint sitl]
Address = 127.0.0.1
Port = 5762

[UdpEndpoint gcs]
Mode = Normal
Address = 127.0.0.1
Port = 14551

[UartEndpoint mcu]
Device = /dev/ttyUSB0
Baud = 115200
AllowMsgIdOut = 0,30,33,74,76,77
```

Yer istasyonu buna `./start.sh --conn udpin:127.0.0.1:14551` ile bağlanır.

MCU resetlendiğinde Zephyr'in açılış mesajı Serial1'den de çıkıyor; mavlink-router bu baytları atlayıp
bir sonraki MAVLink çerçevesinde yeniden senkron oluyor (masada görüldü), bir şey yapmak gerekmiyor.

Uçağı havalandırıp AUTO'da uçurmak için: `.venv/bin/python -E tools/sitl_auto.py` (SITL'e hangi
adresten bağlanacağı `--conn` ile verilir).

### 5. Kamerasız kaçınma

Algıyı devreye sokmadan önce kaçınmanın kendisini deneyin:

```bash
python board/bridge_out.py --fake-threat 12
```

Beklenen: τ 10 s'ye inince yön LED'leri yanar, SITL'de uçak döner, sanal hedef "geçince" önceki
moduna döner. `--from above` ile hedef yukarıdan gelir; uçak eve göre 70 m'nin altındaysa MCU alçalmayı
reddeder ve ortadaki LED yanar.

### 6. Ölçümler

Bölüm 10'daki ölçümlerin hepsi, komutları ve beklenen çıktılarıyla `docs/olcum_gunu.md`'de: önce ayrı
bir ölçüm sketch'iyle gecikme ve güvenli mod (A1–A4), sonra ana sketch'le demo çekimleri (B1–B4).

### Project Hub için *Software & Tools*

Arduino App Lab, Python, LiteRT, OpenCV, Ultralytics (eğitim), ArduPilot SITL, mavlink-router, FastAPI.



---

## 13. Lisans ve atıflar `[YAZILDI]`

### Bu proje

| Depo | İçerik | Lisans |
|---|---|---|
| [gozcu-model](https://github.com/EmirAkay-007/gozcu-model) | Algı hattı, eğitim ve değerlendirme araçları, kart uygulaması | AGPL-3.0 |
| [gozcu-gcs](https://github.com/EmirAkay-007/gozcu-gcs) | Yer istasyonu, MCU kütüphanesi (`mcu/`), SITL araçları, bu yazı | MIT |

gozcu-model AGPL-3.0, çünkü eğitimde kullanılan Ultralytics da AGPL-3.0. Kartta çalışan model,
Ultralytics'in ön eğitimli YOLO11n-cls ağırlıklarından eğitilip LiteRT'ye çevrildi.

### Veri

**Halmstad drone-detection-dataset**: F. Svanström, F. Alonso-Fernandez ve C. Englund. İsveç'teki
üç havalimanında kaydedilmiş görünür bant, kızılötesi ve ses verisi; video etiketleri uçak, kuş, dron
ve helikopter. Gözcü'nün sınıflandırıcısı bu verinin görünür bant videolarından kesilen kırpıntılarla
eğitildi; demo klibi `V_DRONE_001` de bu veri setinden.

- F. Svanström, F. Alonso-Fernandez, C. Englund, "A dataset for multi-sensor drone detection",
  *Data in Brief* 39 (2021) 107521, doi:10.1016/j.dib.2021.107521.
- F. Svanström, C. Englund, F. Alonso-Fernandez, "Real-Time Drone Detection and Tracking With
  Visible, Thermal and Acoustic Sensors", ICPR 2020.
- F. Svanström, "Drone Detection and Classification using Machine Learning and Sensor Fusion",
  yüksek lisans tezi, Halmstad Üniversitesi, 2020 (veri deposunun istediği atıf).
- Depo: <https://github.com/DroneDetectionThesis/Drone-detection-dataset>; veri:
  doi:10.5281/zenodo.5500576. Lisans: **CC0 1.0** (deponun `LICENSE` dosyası); README, Svanström'ün
  tezine atıf istiyor.

Veri setinin uçak ve helikopter kategorilerindeki 11 + 38 klip, makaleye göre bir YouTube
kanalındaki ("Virtual Airfield operated by SK678387") materyalden alınmış. Üçüncü taraf içeriği
olduğu için Gözcü'nün eğitim verisinden çıkarıldı (gozcu-model `data/manifests/halmstad_v.csv`,
`youtube` sütunu).

### Yazılım

Lisanslar 12 Aralık 2026'da paketlerin kendi meta verisinden ya da proje sayfalarından okundu.
"Nasıl kullanılıyor" sütunu, Gözcü'nün o yazılımla bağını gösteriyor: koduna bağlanan bir kütüphane
mi, yoksa ayrı çalışan bir program mı.

| Yazılım | Gözcü'de ne için | Lisans | Nasıl kullanılıyor |
|---|---|---|---|
| Ultralytics (YOLO11n-cls) | Sınıflandırıcının eğitimi | AGPL-3.0 | Eğitimde kütüphane |
| LiteRT (`ai-edge-litert`) | Kartta çıkarım | Apache-2.0 | Kütüphane |
| OpenCV | Görüntü işleme | Apache-2.0 | Kütüphane |
| NumPy | Sayısal hesap | BSD-3-Clause | Kütüphane |
| Pillow | Kırpıntının küçültülmesi | MIT-CMU | Kütüphane |
| msgpack | Bridge mesajları | Apache-2.0 | Kütüphane |
| arduino-router | Kartta MPU ↔ MCU yönlendirici | GPL-3.0-or-later | Ayrı servis; soketiyle konuşuluyor |
| Arduino_RouterBridge | MCU tarafında Bridge | MPL-2.0 | Sketch'e derleniyor |
| Arduino Zephyr çekirdeği | MCU'da sketch'in platformu | Apache-2.0 | Sketch'e derleniyor |
| MAVLink C kütüphanesi | MCU'da MAVLink | MIT (üretilmiş kod) | Sketch'e derleniyor |
| pymavlink | Yer istasyonu ve SITL araçları | LGPL-3.0 | Kütüphane |
| mavlink-router | HITL'de bağlantıların dağıtımı | Apache-2.0 | Ayrı program |
| ArduPilot (SITL), MAVProxy | Test uçuşları | GPL-3.0 | Ayrı program |
| Gazebo Harmonic, ardupilot_gazebo | Görüntülü simülasyon | Apache-2.0, LGPL-3.0 | Ayrı program |
| ffmpeg | Laptop kamerasının yayını, YKİ'de video | GPL-2.0-or-later (Ubuntu derlemesi) | Ayrı program |
| Leaflet, OpenStreetMap | YKİ haritası | BSD-2-Clause, ODbL | Kütüphane, harita verisi |

Yer istasyonunun geri kalan Python bağımlılıklarının (FastAPI, uvicorn ve diğerleri) tam listesi:
gozcu-gcs [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).

### Teşekkür

- Yarışmayı düzenleyen Robotistan'a ve kartı geliştiren Arduino'ya.
- Veri setini açık yayımlayan Svanström, Alonso-Fernandez ve Englund'a.
- ArduPilot, Gazebo ve MAVLink topluluklarına: bu proje simülasyonu ve otopilotu sıfırdan yazmak
  zorunda kalmadığı için bu sürede bitebildi.

### Takım

- **Hüseyin Emir Akay** ([EmirAkay-007](https://github.com/EmirAkay-007)), Atatürk Üniversitesi
  Bilgisayar Mühendisliği: yer istasyonu, algı hattı ve model, MCU kütüphanesi ve ana sketch (`mcu/`),
  simülasyon ve karşılaşma kampanyası.
- **Ömer Mahfuz Eren** ([maRhfzN](https://github.com/maRhfzN)): kartın kurulumu ve kablolaması, sketch'in
  App Lab'le karta yüklenmesi, karttaki ölçümler ve çekimler.

**Kaynaklar (lisanslar):** paket meta verileri (`pip download`, Aralık 2026); arduino-router:
<https://github.com/arduino/arduino-router> (README'deki SPDX GPL-3.0-or-later ve `LICENSE.txt`); Arduino_RouterBridge:
<https://www.arduinolibraries.info/libraries/arduino_router-bridge>; Arduino Zephyr platformu ve App
Lab: <https://forum.arduino.cc/t/uno-q-and-open-source/1408801/2>; MAVLink: <https://github.com/mavlink/mavlink>
`COPYING` (üreteç LGPL-3.0, üretilmiş kod MIT istisnasıyla); mavlink-router: <https://github.com/mavlink-router/mavlink-router> `LICENSE` (Apache-2.0); Halmstad:
<https://pmc.ncbi.nlm.nih.gov/articles/PMC8573135> ve deponun `LICENSE` dosyası (CC0 1.0).
