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
  `[KISMEN]` metni şimdi, sayıları/görselleri sonra.
- **Dürüstlük kuralı:** tutmayan hedef (ör. ≥ 8 Hz) gizlenmez; ölçülen değer, nedeni ve ne
  yapılabileceği yazılır.

| # | Bölüm | Durum | Beklenen girdi |
|---|---|---|---|
| 1 | Özet ve demo videosu | `[ÖLÇÜM]` | B1/B2 çekimleri, kurgu |
| 2 | Problem | `[KARTSIZ]` | dış kaynak atıfları |
| 3 | Mimari: "YZ önerir, MCU karar verir" | `[KARTSIZ]` | diyagramın görsel hali |
| 4 | Donanım ve devre şeması | `[KISMEN]` | fotoğraflar, şema, pinlerin ana sketch'le teyidi |
| 5 | Algı hattı | `[KARTSIZ]` | — |
| 6 | Model ve performans | `[KISMEN]` | Dell'deki değerlendirme çıktıları |
| 7 | MCU karar mantığı | `[KARTSIZ]` | modların ana sketch'teki durumu |
| 8 | Test yöntemi (HITL) | `[KISMEN]` | HITL düzeninin fotoğrafı |
| 9 | Sonuçlar ve hedefler | `[ÖLÇÜM]` | A1–A4, B1–B4, Dell değerlendirmesi |
| 10 | Sınırlamalar | `[KARTSIZ]` | ölçüm gününden gelecek yeni maddeler |
| 11 | Kendin kur | `[KISMEN]` | ana sketch'in nerede yayımlanacağı |
| 12 | Lisans ve atıflar | `[KARTSIZ]` | lisans teyitleri |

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

## 2. Problem `[KARTSIZ]`

**Amaç:** Küçük İHA'lar için neden *görsel* algıla-ve-kaçın gerektiğini kurmak.

**İçerik notları**
- Çarpışma riski taşıyan trafiğin önemli kısmı kendini elektronik olarak bildirmez: diğer küçük
  İHA'lar, hafif uçakların bir kısmı, kuşlar. Transponder/ADS-B'ye dayanan sistemler bunları görmez.
- Küçük İHA'da radar/lidar ağırlık, güç ve maliyet yüzünden zor; kamera hafif ve ucuz.
  Zorluk şu: hedef uzakta birkaç piksel, karar için az zaman var, gömülü işlemcide çalışmalı.
- Neden UNO Q: tek kartta iki "beyin". Linux tarafı ağır algıyı, gerçek zamanlı MCU güvenlik
  kararını taşır. Bu ayrım bölüm 3'teki mimarinin temeli.
- Başarı ölçütü olarak NMAC tanımı: yatayda < 152,4 m (500 ft) ve dikeyde < 30,5 m (100 ft).

**Doğrulanmalı (dış kaynak gerekiyor; kaynaksız iddia yazılmayacak)**
- Transponder/ADS-B taşıma zorunluluğunun kimleri kapsadığı (Türkiye SHGM ve EASA/FAA için birer atıf).
- NMAC tanımının kaynağı (ör. RTCA DO-365 / ASTM F3442 ailesi; hangisi olduğu teyit edilecek).
- Varsa küçük İHA–hava aracı yakın geçiş istatistiği için bir resmi kaynak.

---

## 3. Mimari: "YZ önerir, MCU karar verir" `[KARTSIZ]`

**Amaç:** Sistemin güvenlik fikrini tek diyagram ve kısa bir metinle anlatmak.

**İçerik notları**
- İlke: run-time assurance / Simplex. Algı yanılabilir; MCU her öneriyi zarfa göre denetler ve
  Gözcü'nün otopilota komut veren tek parçasıdır. YKİ yalnız raporlar ve ister, manevra göndermez.
- Diyagram: Kamera → MPU (gökyüzü maskesi, adaylar, sınıflandırıcı, takip, τ) ⇄ Bridge ⇄ MCU
  (öneri kuralı, zarf, iki watchdog, ARM/INHIBIT) ⇄ MAVLink (Serial1) ⇄ otopilot ⇄ YKİ.
  Başlangıç: `README.md` "The Gözcü system" mermaid diyagramı; güncel hale getirilecek (Bridge
  adları, watchdog süreleri, LED'ler).
- **Bridge (MPU → MCU):** arduino-router, MessagePack-RPC, `/var/run/arduino-router.sock`, mesaj
  en çok 256 bayt. Yalnız bildirim (cevap beklenmez): yavaş ya da olmayan bir MCU algıyı bekletmez.
  Hepsi tam sayı; MessagePack float'ının `float`'a nasıl düştüğüne bağımlılık yok.
  - `gozcu_hb`: 20 Hz kalp atışı, ayrı iş parçacığından.
  - `gozcu_trk`: her karede en tehlikeli iz, 8 × int32 (kare, n, id, sınıf, az×100, el×100,
    px×10, τ×100).
- **İki watchdog:** MPU 150 ms susarsa ve algı sonucu 350 ms bayatlarsa güvenli mod (D5 yanar,
  öneri yok). Taahhüt edilen hedefler 200 / 500 ms; MCU'nun eşikleri (150 / 350 ms) bunların altında.
- **Kesin sıra:** `Bridge.begin()` mutex'leri her çağrıda yeniden kurduğu için yalnız bir kez ve
  `Monitor.begin()`'den önce çağrılır (`gozcu_link::begin()`). Okuyucuya faydalı bir UNO Q tuzağı.
- YKİ ile sözleşme: yalnız standart MAVLink (`NAMED_VALUE_*`, `STATUSTEXT`, `COMMAND_LONG/ACK`),
  bileşen 191. Ayrıntı için bağlantı: `docs/message_contract.md`.

**Kaynaklar:** `README.md`, `docs/message_contract.md`, `mcu/gozcu_link.h`,
gozcu-model `board/bridge_out.py`.

**Açık:** Hub mermaid'i işler mi, doğrulanmalı. İşlemiyorsa diyagram PNG/SVG olarak eklenir.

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

## 5. Algı hattı `[KARTSIZ]`

**Amaç:** Her aşamanın ne yaptığı ve **neden öyle** olduğu; okuyucu kendi verisine uyarlayabilsin.

**İçerik notları** (sıra `gozcu/pipeline.py` ile aynı)
1. **Gökyüzü maskesi** (`gozcu/sky.py`): gri kare ~160 px'e küçültülür; yer = Otsu altı ve dokulu
   ya da çok dokulu; gökyüzü = üst kenara bağlı yer-olmayan bölge; delikler doldurulur, maske
   biraz genişletilir. Neden: telefon kliplerinde en kontrastlı adaylar bina/ağaç/ufuktan geliyor,
   gerçek martıyı listeden itiyordu. Renk kullanılmaz (kapalı havada gök gri). Laptopta ~1,6 ms
   (1280×720).
2. **Adaylar** (`gozcu/candidates.py`): top-hat / black-hat, yarım çözünürlükte, en çok 8.
   Neden 8: kart hızı (bölüm 6). Bedeli: 2–4 px kuşlar kaybolabiliyor (bölüm 6, 10).
3. **Kırpıntı** (`gozcu/crop.py`): pencere clamp(4 × nesne, 32, 256) px, tam çözünürlükten, 128×128
   gri. Eğitimde ve kartta **aynı fonksiyon**: eğitim/çalışma farkı yok.
4. **Sınıflandırıcı** (`gozcu/classify.py`): YOLO11n-cls, 96 px, LiteRT FP32, batch 8; 4 sınıf.
   96 px'e küçültme Pillow bilinear ile: Ultralytics'in eğitimdeki dönüşümüyle piksel piksel aynı;
   OpenCV ile küçültmek test kırpıntılarında tahminlerin %1,4'ünü değiştiriyordu.
5. **Takip** (`gozcu/track.py`): açı uzayında sabit hızlı Kalman; Mahalanobis kapısı (%99);
   yeni iz yalnız p_hedef ≥ 0,9 tespitten doğar, ≥ 0,5 ile sürer; 3 karenin 2'sinde görülünce
   onay, 3 kayıpta silme. Dar ilk kapının gerekçesi: çarpışma rotasındaki hedefin açısal hızı ~0.
6. **τ** (`Tracker.tau`): son 1,5 s'de ölçeğin (√alan) ln'i üzerinde Theil-Sen eğimi; ancak
   pencerenin son üçte birinin medyanı ilk üçte birinkinin ≥ 1,10 katıysa raporlanır. Sabit hızla
   yaklaşan hedefte τ gerçek τ ≈ 10,7 s'de görünmeye başlar ve ~0,7 s yüksek çıkar (eğim pencerenin
   ortalaması). Özel değerler: −1 yaklaşmıyor, −2 bilinmiyor (< ~1,2 s, < 6 nokta, medyan < 10 px).
   1,20 → 1,10 değişikliğinin hikâyesi kısa bir kutu olabilir: 1,20'de τ ancak ~5 s kala geliyordu,
   MCU'nun τ ≤ 10 s öneri kuralına yetmiyordu (gozcu-model `4323537`).
- **Canlı kaynak:** yalnız en yeni kare işlenir (gecikme kuyrukta birikmez); kaynak koparsa 0,5 s
  aralıkla yeniden bağlanılır ve bu sürede çıktı olmadığından MCU güvenli moda geçer (tasarım gereği).
- **Laptop MJPEG yayını:** `select=…gte(t-prev_selected_t,0.099)` + `-fps_mode vfr`; `-r 10`'un
  bağlanma anında kopya karelerle doldurma sorunu (gozcu-model `board/README.md`).

**Kaynaklar:** gozcu-model `gozcu/*.py` docstring'leri, `board/README.md`, `board/perception.py`.

**Not:** `Tk_RATE` v1'de ham açısal hızdır (Kalman'ın açı hızlarının büyüklüğü), uçağın kendi
dönüşü çıkarılmaz; Bridge onu MCU'ya taşımaz, karar τ'ya dayanır. Sözleşme ve README bunu yazıyor.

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

## 7. MCU karar mantığı `[KARTSIZ]`

**Amaç:** Güvenliğin nerede ve nasıl sağlandığı; okuyucu kodu açmadan kuralları görsün.

**İçerik notları**
- **Öneri kuralı:** iz yaklaşıyorsa (τ > 0) ve τ ≤ 10 s ise öneri. Karara bağlanmış iz kimliği bir
  daha öneri almaz; kaçınma sürerken ya da güvenli modda yeni öneri verilmez. τ = −1/−2 asla öneri
  doğurmaz.
- **Manevra seçimi** (`avoid.h`): hedef belirgin yukarıdaysa alçal, aşağıdaysa tırman
  (|EL|, |AZ|'den en az 3° büyükse); neredeyse tam karşıdan (|AZ| ≤ 5°) sağa dön (karşılaşan
  uçakların kuralı); değilse hedeften uzağa dön.
- **Zarf dışı ret (G_WHY):** anahtar INHIBIT → ret; yatış > 45° ya da yunuslama > 25° → zarf dışı;
  alçalış 30 m'nin altına indirecekse → asgari irtifa; hava hızı < 12 m/s iken tırmanış → hız.
- **Kaçınma:** `MAV_CMD_DO_REPOSITION` (GUIDED'a geçirir), 400 m ileride 60° yana ya da ±40 m;
  80 m bekleme yarıçapı; cevap gelmezse 1 s arayla en çok 3 deneme.
- **Bitiş kuralı (tek çıkış):** max(son tehdit, son görülme + son τ) + 1 s'de eski moda (AUTO)
  dönüş; en çok 20 s. Neden: dönüş hedefi kameradan erken çıkarıyor; iz kaybolunca bırakmak uçağı
  CPA'dan ~7 s önce geri veriyor, AUTO onu hedefe doğru çeviriyordu (`docs/message_contract.md`).
  Mod arada GUIDED'dan çıkarsa pilot devralmıştır: MCU hiçbir şey göndermez.
- **Modlar:** WARN (yalnız uyar), CONFIRM (operatör YKİ'den onaylar, süre dolunca düşer), AUTO.
- **Güvenli mod:** iki watchdog (bölüm 3); D5 yanar; öneri ve kaçınma başlatılmaz.
- **Gömülü uygunluk:** `avoid.cpp` Cortex-M33 için 844 bayt (`-Os`), yalnız `sinf/cosf/lroundf`,
  heap yok, double yok.
- **Python ↔ C++ eşliği:** `tests/test_avoid_cpp.py` 3000 rastgele durumda manevra/ret/nokta
  (~2 cm içinde) ve 300 koşuda akışın aynı adımda bittiğini denetler.

**Kaynaklar:** `mcu/avoid.h`, `mcu/avoid.cpp`, `tools/avoid.py`, `mcu/README.md`,
`docs/message_contract.md`.

**Doğrulanmalı:** WARN/CONFIRM/AUTO'nun ana sketch'te hangi ölçüde uygulandığı (sözleşmede üçü de
var; `example.ino` AUTO yolunu gösteriyor). Ana sketch'te olmayan mod metinde "tasarlandı" diye geçer.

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

## 12. Lisans ve atıflar `[KARTSIZ]`

**Amaç:** Her parçanın lisansı ve emeği geçenlerin adı.

**İçerik notları**
- **Bu proje:** gozcu-model **AGPL-3.0** (eğitimde kullanılan Ultralytics de AGPL-3.0);
  gozcu-gcs **MIT**. Üçüncü taraf listesi: `THIRD_PARTY_NOTICES.md`.
- **Veri:** Halmstad drone-detection-dataset (Svanström vd.), README'de CC0-1.0, YouTube kaynaklı
  klipler hariç tutuldu. Demo klibi `V_DRONE_001` de buradan. Atıf: veri setinin makalesi.
- **Yazılım:** Ultralytics YOLO11 (AGPL-3.0), LiteRT, OpenCV, ArduPilot ve SITL (GPL-3.0),
  MAVProxy (GPL-3.0), Gazebo Harmonic (Apache-2.0), ardupilot_gazebo (LGPL-3.0), pymavlink
  (LGPL-3.0), mavlink-router, Leaflet (BSD-2), OpenStreetMap verisi (ODbL), arduino-router ve
  Arduino_RouterBridge, MAVLink C kütüphanesi.
- **Takım:** Hüseyin Emir Akay: YKİ, algı hattı ve model, MCU kütüphanesi (`mcu/`), simülasyon ve
  karşılaşma kampanyası. Arkadaş (GitHub `maRhfzN`): kart, kurulumu ve kablolaması, App Lab
  sketch'i, karttaki ölçümler. (gozcu-gcs `README.md` "Team" ile aynı.)
- Teşekkür: Robotistan ve Arduino (yarışma, kart).

**Doğrulanmalı**
- Halmstad lisansı yayından önce veri setinin kendi sayfasından teyit edilecek (devir notu §4).
- LiteRT, OpenCV, mavlink-router, arduino-router, Arduino_RouterBridge ve MAVLink C kütüphanesinin
  lisansları kaynağından okunup yazılacak.
- AOT / Drone-vs-Bird kullanılmadıysa listeye girmez (bölüm 6).
- Arkadaşın adının yayında nasıl geçeceği (şimdilik yalnız GitHub adı; arkadaş listesinde).
