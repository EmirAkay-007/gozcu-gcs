# Gözcü: küçük İHA'lar için kamerayla algıla-ve-kaçın (yayın metni)

> **Durum: İSKELET (12 Aralık 2026).** Başlıklar onaylı 12 bölümlük plandır. Her bölümün altında
> o bölüme girecek içerik, sayıların kaynağı ve açık sorular var. Bölüm yazıldıkça notlar metinle
> değiştirilir; yayından önce bu dosyada ne `İçerik notları` ne de `doğrulanmalı` kalmalı.

## Bu dosya nasıl kullanılır

- **Tek kaynak burası.** Maker Robotistan'a (Türkçe) ve Arduino Project Hub'a (İngilizce) buradan
  kopyalanır. Önce Türkçe biter, İngilizce çeviri sonra (ayrı dosya: `docs/yayin_en.md`).
- **Her sayının kaynağı yazılır.** Kaynak bir dosya, bir betiğin çıktısı ya da ölçüm günü kodudur
  (`[A1]` … `[B4]`, bkz. `docs/olcum_gunu.md`). Kaynağı olmayan sayı metne girmez.
- **Durum etiketleri:** `[KARTSIZ]` şimdi yazılabilir · `[ÖLÇÜM]` ölçüm gününü (17–18 Ara) bekler ·
  `[KISMEN]` metni şimdi, sayıları/görselleri sonra · `[YAZILDI]` metin taslağı hazır; içinde kalan
  `Yayından önce` notları kapanınca yayına girer.
- **Dürüstlük kuralı:** tutmayan hedef (ör. ≥ 8 Hz) gizlenmez; ölçülen değer, nedeni ve ne
  yapılabileceği yazılır.

| # | Bölüm | Durum | Beklenen girdi |
|---|---|---|---|
| 1 | Özet ve demo videosu | `[ÖLÇÜM]` | B1/B2 çekimleri, kurgu |
| 2 | Problem | `[YAZILDI]` | yeni SHT-İHA'nın transponder hükmü |
| 3 | Mimari: "YZ önerir, MCU karar verir" | `[YAZILDI]` | diyagramın görsel hali (Hub) |
| 4 | Donanım ve devre şeması | `[KISMEN]` | fotoğraflar, şema, pinlerin ana sketch'le teyidi |
| 5 | Algı hattı | `[YAZILDI]` | sky maskesi süresinin kaynağı |
| 6 | Model ve performans | `[KISMEN]` | Dell'deki değerlendirme çıktıları |
| 7 | MCU karar mantığı | `[YAZILDI]` | modların ve kimlik kuralının ana sketch'teki durumu |
| 8 | Test yöntemi (HITL) | `[KISMEN]` | HITL düzeninin fotoğrafı |
| 9 | Sonuçlar ve hedefler | `[ÖLÇÜM]` | A1–A4, B1–B4, Dell değerlendirmesi |
| 10 | Sınırlamalar | `[KARTSIZ]` | ölçüm gününden gelecek yeni maddeler |
| 11 | Kendin kur | `[KISMEN]` | ana sketch'in nerede yayımlanacağı |
| 12 | Lisans ve atıflar | `[YAZILDI]` | Halmstad veri lisansı, v1 veri setleri, arkadaşın adı |

**Project Hub eşlemesi.** Hub'daki proje sayfalarında metinden ayrı yapılandırılmış alanlar var:
*Devices & Components*, *Software & Tools*, *Project description*, *Code* (yayın sırasında
yeniden bakılacak). Bölüm 4'ün parça listesi *Devices & Components*'a, bölüm 11'in yazılım listesi
*Software & Tools*'a, iki repo *Code*'a girer; geri kalan her şey *Project description*'dır.

---

## 1. Özet ve demo videosu `[ÖLÇÜM]`

**Amaç:** Okuyucu 30 saniyede ne yapıldığını, neden önemli olduğunu ve neyin ölçüldüğünü görsün.

**İçerik notları**
- Tek paragraf özet: UNO Q'nun Linux tarafı (QRB2210) kameradan hava trafiğini bulur, izler ve
  çarpışmaya kalan süreyi (τ) kestirir; mikrodenetleyici (STM32U585) her öneriyi uçuş zarfına göre
  denetler ve otopilota tek komutu o verir. Test: masada kart, SITL'de uçan uçak (HITL).
- Üç-dört öne çıkan sonuç, bölüm 9'daki tablodan (ölçüm gününden sonra seçilecek). Aday:
  kafa kafaya hafif uçakta NMAC 6/6 → 0/6 (SITL kampanyası, bkz. bölüm 9).
- 6,3 kare/s'nin ≥ 8 Hz hedefinin altında kaldığı özette de bir cümleyle söylenir (bölüm 9, 10).
- **Demo videosu (30–60 s), öneri akış:**
  1. 0–5 s: başlık, tek cümle problem.
  2. 5–15 s: masa düzeni (kamera, telefonda yaklaşan hedef videosu, kart, LED'ler) [B2 telefon çekimi].
  3. 15–45 s: bölünmüş ekran: masa | SITL haritası + YKİ. τ düşer, öneri, yön LED'i, uçağın
     dönüşü, hedef geçince AUTO'ya dönüş [B2 ekran kaydı].
  4. 45–60 s: kısa ret (INHIBIT, orta LED) [B3] ve güvenli mod (D5) [B4]; kapanışta repo adresleri.
- Yedek: B2 tutmazsa ana sahne B1 (kamerasız `--fake-threat`) olur ve videoda bu açıkça yazılır.

**Kaynaklar:** `docs/olcum_gunu.md` (B1–B4), seçilen klip Halmstad `V_DRONE_001`.

**Açık:** Videonun barındırılacağı yer (YouTube liste dışı mı?) ve Hub'a gömme biçimi.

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
  sınıfı için zorunlu tutuyordu.
- **Kuşlar** hiçbir şey yayımlamıyor.

Yani küçük bir İHA'nın karşılaşabileceği trafiğin önemli bir kısmı (başka küçük İHA'lar, alçakta
uçan hafif hava araçlarının bir kısmı, kuşlar) elektronik olarak görünmez. Onu görmek için hedefin
kendisini algılayan, kooperatif olmayan bir sensör gerekiyor.

### Neden kamera

Radar ve lidar da bu iş için kullanılıyor; ancak bizim değerlendirmemizce küçük bir İHA'nın taşıma ve
güç bütçesine sığmaları zor. Kamera hafif, ucuz ve zaten birçok İHA'da var. Zorluğu başka yerde:

- **Hedef küçük:** çarpışma için zaman varken hedef uzaktadır, yani görüntüde birkaç piksel.
- **Zaman az:** karşı karşıya yaklaşan iki hava aracında karar için yalnız birkaç saniye var
  (bölüm 9'daki kampanyada öneri çarpışmadan ~9 s önce geliyor).
- **Mesafe bilinmiyor:** tek kamera uzaklığı ölçmez; çarpışmaya kalan süre (τ), hedefin görüntüde
  ne hızla büyüdüğünden kestirilmek zorunda.
- **Hesap gömülü:** bütün bunlar uçağın üstünde, küçük bir kartta, gerçek zamanlı çalışmalı.

### Başarı ölçütü

Gözcü'nün sonuçlarını havacılıkta yerleşik bir ölçütle değerlendiriyoruz: **yakın havada çarpışma**
(near mid-air collision, NMAC): iki hava aracı arasındaki mesafenin aynı anda yatayda 500 ft'in
(152,4 m) ve dikeyde 100 ft'in (30,5 m) altına inmesi. Bu eşikler 1969'da FAA'nın NMAC çalışma grubundan geliyor ve
güvenlik modellemesinde hâlâ kullanılıyor. Bölüm 9'daki karşılaşma kampanyası her karşılaşmayı bu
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

> **Yayından önce:** SHGM SHT-İHA'yı 30 Temmuz 2026'da baştan yeniledi; transponder/ADS-B hükmünün
> yeni metinde ne olduğu doğrulanmalı (yeni metin bulunamadı, yukarıdaki eski metindir).

---

## 3. Mimari: "Yapay zekâ önerir, mikrodenetleyici karar verir" `[YAZILDI]`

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
hedefin içinde kalsın. Kalp atışı 50 ms'de bir geliyor, iz raporu kartta 100–170 ms'de bir; yani
eşikler 3 kayıp kalp atışına ve 2–3 kayıp kareye karşılık geliyor. İki ayrı watchdog olmasının
nedeni, ikinci durumun birincisinden ayırt edilememesi: kamera donduğunda MPU hâlâ kalp atışı
gönderir.

Güvenli moda kaçınmanın ortasında geçilirse uçak hemen geri çevrilmez: kaçınma, MCU'nun aldığı son
τ dolana kadar sürer (bölüm 7). Algıyı kaybetmek, uçağı yeniden hedefin yoluna sokmamalı.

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

> **Yayından önce:** Hub mermaid'i işlemiyorsa diyagram PNG/SVG olarak eklenecek (doğrulanmalı).

---

## 4. Donanım ve devre şeması `[KISMEN]`

**Amaç:** Okuyucu düzeneği kurabilsin; Hub'ın *Devices & Components* listesi buradan çıkar.

**İçerik notları**
- **Parça listesi:** Arduino UNO Q 4 GB; USB-C hub (model adı yazılacak); kamera; 5 LED + dirençler;
  ARM/INHIBIT anahtarı; USB-TTL dönüştürücü (MCU Serial1 ↔ laptop'taki mavlink-router); breadboard.
- **Kamera dürüstçe:** Testlerde görüntü, laptop kamerasının Wi-Fi üzerinden 10 fps MJPEG yayınıdır
  (gozcu-model `board/README.md`); demo hedefi telefonda oynatılan videodur. Bu, uçuşa hazır bir
  kamera düzeni değil; bölüm 10'da da yazılır.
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
- Devre şeması: Fritzing ya da KiCad ile tek sayfa (hangisi, karar verilecek).
- Fotoğraflar ölçüm günü: masa düzeninin tamamı, LED'lerin yakın çekimi, anahtar.

**Kaynaklar:** devir notundaki pin eşlemesi; `mcu/latency_test/latency_test.ino` (D8, D5);
`docs/message_contract.md` (115200 baud gerekçesi).

**Not:** Pin eşlemesi 12 Aralık'ta kesinleşti, LED'ler devrede bu pinlerde; `mcu/example.ino` da
aynı eşlemeyi kullanıyor. Ana sketch'te teyidi arkadaş listesinde.

**Doğrulanmalı:** USB-C hub ve kameranın model adları.

---

## 5. Algı hattı `[YAZILDI]`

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

1280×720'lik karede ~1,6 ms sürüyor. Bedeli de var: ufkun altında, yer zemininde uçan
hedefler aranmıyor; maske düz uçuşu ve ileri bakan kamerayı varsayıyor (bölüm 10).

### 2. Adaylar

Morfolojik *top-hat* gökten açık, *black-hat* gökten koyu küçük lekeleri öne çıkarıyor (açık renkli
bir dron, koyu bir kuş). Eşik sabit değil: yanıt haritasının yalnız gökyüzü piksellerinden
hesaplanan medyanı + 6 × (ölçeklenmiş) mutlak sapma, en az 12. Yerdeki dokunun yüksek yanıtı eşiği
yukarı itip gökteki küçük hedefleri bastırmasın diye. Kalan bağlı bileşenler yanıt gücüne göre
sıralanıyor; büyük olanlar (ufuk çizgisi, ağaç sırası, direk) nokta hedef olmadığı için atılıyor.

Kartta iki hız ayarı yapıldı (12 Aralık ölçümü, bölüm 6):

- **Yarım çözünürlük:** adaylar yarım boyutlu karede, yarıya inmiş çekirdeklerle aranıyor. Aynı
  piksel boyundaki hedefler yakalanıyor, aday üretimi ~3 kat hızlanıyor. Kırpıntılar yine tam
  kareden alındığı için sınıflandırıcının gördüğü değişmiyor.
- **En çok 8 aday:** sınıflandırıcı 8'lik sabit bir batch'le çalışıyor; 8 aday karede tam bir
  çağrı demek.

İkisinin birlikte bedeli: eski ayara (64 aday, tam çözünürlük) göre 2–4 piksellik kuşlar
kaybolabiliyor ve martı izleri parçalanabiliyor; kaybolan izlerin çoğu ise bulut ve çatı kaynaklı
yanlış alarm (bölüm 6, 10).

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
elendi (bölüm 6). Küçük ama önemli bir ayrıntı: 128'den 96'ya küçültme eğitimdeki dönüşümle piksel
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
(bölüm 9). Bilinen kusuru: eğim pencerenin ortalaması olduğu için τ ~0,7 s yüksek çıkıyor.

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

> **Yayından önce:** gökyüzü maskesinin ~1,6 ms'si gozcu-model README'sinden; hangi makinede
> ölçüldüğü doğrulanmalı (laptop mu, kart mı).

---

## 6. Model ve performans `[KISMEN]`

**Amaç:** Modelin nasıl eğitildiği ve hız-doğruluk kararlarının sayısal gerekçesi.

**İçerik notları**
- **Veri:** Halmstad drone-detection-dataset görünür-bant videoları (YouTube kaynaklı klipler hariç).
  4 sınıf: dron / kuş / hava_aracı / arka_plan; arka_plan = aday üreticinin gerçek yanlış alarmları,
  en az bir oranı düz gökyüzünden (model "doku = arka plan" kestirmesini öğrenmesin).
- **Bölme oturum bazında** (~%70/15/15): aynı uçuştan kesilmiş klipler aynı tarafta kalır.
- **Etiket temizliği (E4-1):** train iki parçaya bölünüp out-of-fold modellerle puanlandı; 430
  kırpıntı çıkarıldı (130 görsel olarak nesne, 164 hareketinden nesne, 136 hedef pencerede ama
  merkezde değil; `data/manifests/exclude_v1.csv`).
- **Eğitim:** YOLO11n-cls (ImageNet ön eğitimli), 96 px, 60 epoch, kosinüs, erken durdurma kapalı
  (val top1 komşu epoch'larda 0,29'a kadar oynuyordu); küçük hedef için augmentasyon kararları:
  silme yok, RandAugment yok, dikey ayna yok, yalnız parlaklık değişimi (`hsv_v 0.4`); `cls_pw 0.5`
  (`configs/e4_full.yaml`).
- **Performans tablosu (kart, 12 Ara, klip 141109 720p30):**

  | Ayar | Canlı total p95 | Dosya modu | Not |
  |---|---|---|---|
  | 64 aday, tam çözünürlük | 1088 ms | — | eski varsayılan |
  | **8 aday, yarım çözünürlük, 3 iş parçacığı** | **~168 ms (~6,3 kare/s)** | 103 ms | seçilen |

  Fark: canlıda 720p H.264 çözme işlemciyi paylaşıyor. Sıcaklık 50–59 °C. Laptop MJPEG yayını
  10,12 fps, en büyük boşluk 127,6 ms.
- **FP32 / INT8:** INT8'de dron recall 0,961 → 0,859; INT8 elendi, FP32 kaldı.
- **8 / 64 aday** (`tools/compare_cands.py`, telefon klipleri): 189 izin 153'ü 8 adayda kayboluyor;
  çoğu bulut/çatı yanlış alarmı, ama 2–4 px kuşlar da kayboluyor ve martı izleri parçalanıyor.
  Yine de 8: hız kazancı daha önemli.
- **Piksel boyutuna göre başarı ve kuş ↔ dron karışması:** `tools/eval_cls.py` ikisini de üretiyor
  (boyut dilimi < 8 / 8–16 / 16–32 / 32–64 / > 64 px recall; 4×4 karışıklık matrisi; kuş→dron,
  dron→kuş oranları). Çıktılar Dell'de: `eval_test.txt`, `confusion_test.png`, `errors_test.jpg`.

**Kaynaklar:** devir notu §4; gozcu-model `configs/e4_full.yaml`, `data/manifests/`,
`tools/eval_cls.py`, `tools/compare_cands.py`.

**Doğrulanmalı**
- Dell'de v1 modelinin (`gozcu_v1_cls96_fp32_b8.tflite`'ın kaynağı olan koşu) `eval_test.txt`'si
  var mı; hangi koşu adı ve hangi bölme (test) olduğu.
- 0,961 / 0,859, 12 Aralık'ta laptopta yapılan INT8 export'unun özet çıktısından; hangi test
  kümesiyle ölçüldüğü özet dosyasından okunup metne yazılacak (dosyayı Emir verecek).
- v1 eğitiminde AOT ya da Drone-vs-Bird kullanıldı mı? Repoda yalnız Halmstad'dan kırpıntı üreten
  betik var; kullanılmadıysa bölüm 12'den de çıkarılır.

---

## 7. MCU karar mantığı `[YAZILDI]`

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
oldu, 9 s önce geldiğinde hiçbiri (bölüm 5, 9).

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

| Mod | Ne olur |
|---|---|
| WARN | Yalnız uyarır ve kaydeder; öneri yok |
| CONFIRM | Öneri yapar, operatör yer istasyonundan süre dolmadan onaylarsa uçar |
| AUTO | Öneriyi hemen kendisi karara bağlar; zarf uygunsa uçar |

Operatörün kararı öneri kimliğini taşıyor (`G_PROP`), bu yüzden geç gelen bir tıklama başka bir
öneriyi onaylayamaz. Zarf denetimi ve fiziksel anahtar operatörün de önünde: MCU onaylanan öneriyi
uçmadan önce zarfı yeniden denetliyor, anahtar INHIBIT'teyse operatörün onayını da reddediyor.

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

**Kod:** gozcu-gcs `mcu/avoid.h`, `mcu/avoid.cpp`, `mcu/gozcu_link.h`, `mcu/example.ino`,
`tools/avoid.py`, `docs/message_contract.md`.

> **Yayından önce (arkadaş listesi):** öneri kuralının "karara bağlanmış kimlik" kısmı ve üç mod ana
> sketch'te uygulanıyor; hangilerinin uygulandığı ve kimliğin nasıl tutulduğu doğrulanmalı.
> Uygulanmayan mod metinde "tasarlandı" diye geçecek.

---

## 8. Test yöntemi (HITL) `[KISMEN]`

**Amaç:** Hangi iddianın hangi düzenekte sınandığını ayırmak; okuyucu sonuçları doğru okusun.

**İçerik notları** — üç katman, her biri neyi ölçtüğü ve neyi **ölçmediği** ile:
1. **Bilgisayarda:** birim ve uçtan uca testler (gozcu-gcs'te 333 test, `ace8780`); sahte kamera +
   sahte router ile uçtan uca gecikme p50 71 ms, p95 117 ms, kayıp yok. Yalnız mantık testi, kart değil.
2. **SITL karşılaşma kampanyası** (`tools/encounters.py`, ArduPlane V4.7.3): 54 karşılaşma =
   3 tür (kafa kafaya, yandan kesen, arkadan yetişen) × 3 hedef (hafif uçak 10 m / 25–40 m/s,
   büyük dron 3 m / 15–25 m/s, küçük dron 0,5 m / 8–15 m/s) × 6. Hedefler, kaçınma olmasa
   0–20 m'den geçecek şekilde kurulur. İzler geometriden gelir ama algının sınırları bilerek konur:
   görüş alanı ve ufuk, ≥ 4 px'te görülme, 0,35 s onay, Tracker'ın τ kuralının aynısı, 0,25 s
   gecikme. **Ölçtüğü:** karar ve kaçınma zinciri gerçek otopilotta. **Ölçmediği:** algının kendisi.
3. **HITL:** SITL ⇄ mavlink-router ⇄ USB-TTL ⇄ kartın MCU'su; MPU'da gerçek algı, laptop kamerası
   telefondaki yaklaşan hedef videosunu çeker. Gecikme: MCU D8'i rastgele yakar, kamera görür,
   MCU kendi saatiyle ölçer (kamera + Wi-Fi + çözme + algı + Bridge). Güvenli mod: algı sürecini
   (`kill -STOP`) ve laptop yayınını (`pkill -STOP ffmpeg`) dondurarak.
- Diyagram: üç katmanın kutu şeması + HITL bağlantı şeması; HITL fotoğrafı ölçüm günü.

**Kaynaklar:** `tools/encounters.py`, `tools/encounter_geom.py`, `mcu/README.md`,
`docs/olcum_gunu.md`.

**Not:** Kampanyadaki kamera görüş açısı (70°) bir varsayım; laptop kamerasının HFOV ölçümü
12 Aralık'taki kapsam daraltmasında bilerek bırakıldı (Dell'de ~10 dk'lık iş, yapılırsa sayı
buraya girer, yapılmazsa metinde "varsayım" diye yazılır).

**Doğrulanmalı:** Test sayısı yayından önce testler yeniden koşularak güncellenecek.

---

## 9. Sonuçlar ve taahhüt edilen hedefler `[ÖLÇÜM]`

**Amaç:** Hedef ↔ ölçüm ↔ sonuç tek tabloda; tutmayanlar da.

**Hedef tablosu (doldurulacak)**

| Hedef | Nasıl ölçüldü | Sonuç | Kaynak |
|---|---|---|---|
| Algı ≥ 8 Hz | kart, canlı MJPEG | 6,3 kare/s canlı; dosya modunda ~10 kare/s; **tutmadı**, gerekçe bölüm 10 | 12 Ara ölçümü, `[A1]` |
| Kameradan karara gecikme p95 < 250 ms | LED testi, 100 değişim | — | `[A2]` |
| Güvenli mod: MPU sustu < 200 ms | `kill -STOP`, 10 tekrar | — | `[A3]` |
| Güvenli mod: kamera dondu < 500 ms | `pkill -STOP ffmpeg`, 10 tekrar | — | `[A4]` |
| Zarf dışı önerilerin tamamı reddedilir | bilgisayarda 3000 rastgele durum; kartta INHIBIT ve asgari irtifa | testlerde ✓; kart — | `test_avoid_cpp.py`, `[B3]`, `[B3b]` |
| ≥ 50 karşılaşma | SITL kampanyası | ✓ 54 | `docs/kampanya/kampanya_g110.txt` |
| Gözcü açık/kapalı en yakın geçiş | SITL kampanyası | aşağıdaki tablo | `docs/kampanya/kampanya_g110.txt` |
| Piksel boyutuna göre başarı | `eval_cls.py` | — | Dell `eval_test.txt` |
| Kuş ↔ dron karışması | `eval_cls.py` | — | Dell `eval_test.txt` |

**Kampanya özeti** (SITL ArduPlane V4.7.3, 54 karşılaşma, 60° dönüş, +1 s; τ modeli Tracker kuralıyla aynı)

| | min_growth 1,20 | **min_growth 1,10** |
|---|---|---|
| Hafif uçak, kafa kafaya: öneri, çarpışmadan kaç s önce | 5 s | 9 s |
| Hafif uçak, kafa kafaya: en yakın geçiş | 89 m | **202 m** |
| Hafif uçak, kafa kafaya: NMAC | 6/6 | **0/6** |
| Kaçınma yapılan karşılaşmalarda NMAC | 30/30 | 21/27 |
| AUTO'ya dönüş | 54/54 | 54/54 (CPA'dan ~2 s sonra) |
| Kaçınmada rotadan sapma (medyan) | 181 m | 251 m |

- Zayıf hücreler açıkça yazılır: yandan kesen hafif uçak 6'nın 5'inde görüş alanına girmiyor;
  kafa kafaya küçük dron 6'nın 4'ünde τ yok, 2'sinde görülmedi (son ana kadar < 10 px); kafa kafaya
  büyük dron öneri 5 s önce, en yakın geçiş 6 → 90 m ama yine NMAC.
- Gerçek zincir (B2): öneri anındaki τ, LED, SITL dönüşü; YKİ kaydından zaman çizelgesi.
- Yanlış öneri: `tools/find_demo_clips.py` taraması (291 video; öneri üreten klip 1,20'de 123,
  1,10'da 148); telefon kliplerinde çatı/bina kaynaklı yanlış öneriler (141551, 141604).

**Kaynaklar:** devir notu §4, `docs/olcum_gunu.md`, `docs/kampanya/kampanya_g110.txt`,
`docs/kampanya/kampanya_g120.txt`.

**Doğrulanmalı:** "Gözcü kapalı" satırı için ayrı koşu yok; taban çizgisi kurulum gereği planlanan
0–20 m geçiştir. Bu ifade kampanya tablosuyla karşılaştırılıp öyle yazılacak.

---

## 10. Sınırlamalar `[KARTSIZ]`

**Amaç:** Neyin kanıtlanmadığını okuyucu bizden duysun.

**İçerik notları**
- **Hız:** canlıda 6,3 kare/s, ≥ 8 Hz hedefinin altında. Neden: laptop kamerası 10 fps + MJPEG/H.264
  çözme maliyeti işlemciyi algıyla paylaşıyor; dosya modunda ~10 kare/s. Yapılabilecekler:
  donanımsal çözme, daha düşük çözünürlük, INT8'in doğruluk kaybını gidermek.
- **Kamera ve sahne:** test görüntüsü laptop kamerasının Wi-Fi yayını; hedef telefondaki video.
  Uçuşta, titreşimde, gerçek pozlamada denenmedi. Kamera HFOV'u varsayım (70°).
- **Gökyüzü maskesi:** düz uçuş ve ileri bakan kamera varsayımı; yatışta ufuk döner, maske
  döndürülmüyor. Ufkun altındaki (yer zeminindeki) hedefler aranmıyor. Telefon kliplerinde çatı/bina
  kaynaklı yanlış öneriler sürüyor.
- **Küçük hedefler:** 8 aday sınırı 2–4 px kuşları kaçırabiliyor; τ için medyan ≥ 10 px gerekiyor,
  küçük dron son ana kadar bu boyuta ulaşmayabiliyor.
- **τ:** ancak ~10,7 s kala ve ~0,7 s yüksek; yandan kesen hedeflerin çoğu görüş alanına hiç girmiyor.
- **`Tk_RATE`:** v1'de uçağın kendi dönüşü çıkarılmıyor (ham açısal hız).
- **Veri:** model ağırlıkla tek veri setinden (Halmstad); başka kamera ve iklimde doğruluk ölçülmedi.
- **Sistem:** gerçek uçuş yok; doğrulama SITL + HITL. Sözleşme v1 taslak. YKİ'de operatör kilidi yok.

**Kaynaklar:** `gozcu/sky.py` "Bilinen sınırlar", devir notu §4, bölüm 9'daki zayıf hücreler.

---

## 11. Kendin kur `[KISMEN]`

**Amaç:** Başka biri sistemi baştan kurup aynı ölçümleri alabilsin.

**İçerik notları** — sıra:
1. Kart: `gozcu-model` klonla, `bash board/setup.sh` (`.venv-board`),
   `gh release download v1-model -D models/v1`.
2. Laptop kamerası yayını (`board/README.md` döngüsü) → kartta `perception.py --source http://…`.
3. MCU: App Lab'de ana sketch + `gozcu_link.h` + `avoid.h/.cpp`; `python board/bridge_out.py --check`
   beklenen: `gozcu_trk: the sketch answered`, `heartbeats: ~60 sent, 0 failed`.
4. YKİ: `gozcu-gcs` klonla, `./start.sh`.
5. Simülasyon: `sim/README.md` (ArduPilot, Gazebo Harmonic, SITL_Models yaması); HITL için
   mavlink-router'da MCU uç noktası (`AllowMsgIdOut = 0,30,33,74,76,77`, `docs/message_contract.md`).
6. Ölçümler: `docs/olcum_gunu.md` A ve B bölümleri.
- Hub *Software & Tools*: Arduino App Lab, Python 3.13 (kart), LiteRT, OpenCV, ArduPilot SITL,
  Gazebo Harmonic, mavlink-router, FastAPI (YKİ).

**Doğrulanmalı:** Ana sketch (arkadaşın App Lab app'i) henüz hiçbir repoda yok. Karar (12 Ara):
arkadaştan gozcu-gcs'te `mcu/main/` altına eklemesi istenecek; gelince 3. adım ona bağlanır.

---

## 12. Lisans ve atıflar `[YAZILDI]`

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
- Depo: <https://github.com/DroneDetectionThesis/Drone-detection-dataset>; veri:
  doi:10.5281/zenodo.5500576.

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
  Bilgisayar Mühendisliği: yer istasyonu, algı hattı ve model, MCU kütüphanesi (`mcu/`), simülasyon ve
  karşılaşma kampanyası.
- **[maRhfzN](https://github.com/maRhfzN)**: kart, kurulumu ve kablolaması, App Lab sketch'i, karttaki
  ölçümler.

**Kaynaklar (lisanslar):** paket meta verileri (`pip download`, Aralık 2026); arduino-router:
<https://github.forks.workers.dev/arduino/arduino-router> (SPDX GPL-3.0-or-later); Arduino_RouterBridge:
<https://www.arduinolibraries.info/libraries/arduino_router-bridge>; Arduino Zephyr platformu ve App
Lab: <https://forum.arduino.cc/t/uno-q-and-open-source/1408801/2>; MAVLink: <https://github.com/Inv3nt0r1/mavlink>
(MAVLink README'sinin aynası); mavlink-router: meson tanımındaki `license: 'Apache 2.0'`; Halmstad:
<https://pmc.ncbi.nlm.nih.gov/articles/PMC8573135>.

> **Yayından önce:**
> - Halmstad verisinin lisansı doğrulanmalı. Makale verinin lisansını yazmıyor (CC BY yalnız makalenin),
>   GitHub README'si "Free to download, use and edit" diyor; gozcu-model README'sindeki "CC0-1.0"
>   Zenodo kaydından (doi:10.5281/zenodo.5500576) teyit edilmeli.
> - v1 eğitiminde AOT ya da Drone-vs-Bird kullanıldıysa "Veri" bölümüne eklenecek (gozcu-model
>   README'si üçünü de listeliyor).
> - Arkadaşın adının nasıl geçeceği (arkadaş listesi).
> - Lisans kaynaklarından üçü ayna sayfa (arduino-router, MAVLink, mavlink-router); asıl repolardan
>   teyit edilmeli.
