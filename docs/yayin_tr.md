# Gözcü: Arduino UNO Q ile küçük İHA'lar için kameralı algıla ve kaçın sistemi

**Edeler Takımı:** Hüseyin Emir Akay, Ömer Mahfuz Eren · **Kategori:** Yapay Zekâ

**Demo videosu:** `edeler_video.mp4` (86 saniye)

![Gözcü çalışırken: sağa dönüş kararı, yanan yön LED'leri ve simülasyonda dönen uçak](gorsel/edeler_kapak.jpg)

Gözcü, küçük insansız hava araçları için tek bir Arduino UNO Q üzerinde çalışan bir algıla ve kaçın sistemi. Kartın Linux tarafı kameradan gelen görüntüde dron, kuş ve hava araçlarını buluyor, izliyor ve görüntüde ne hızla büyüdüklerinden çarpışmaya kalan süreyi (τ, "tau") hesaplıyor. Mikrodenetleyici tarafı her öneriyi uçuş sınırlarına ve fiziksel bir anahtara göre denetliyor; otopilota komut veren tek parça o. Sistemi masada, gerçek kart simüle bir ArduPilot uçağını uçururken denedik.

**Öne çıkan sonuçlar**

- Algı, masa düzeninde kartta **saniyede 9,2 kare** işledi (hedef en az 8).
- Simülasyonda kafa kafaya gelen hafif uçakla **6 karşılaşmanın hiçbiri** tehlikeli yakın geçişle bitmedi: öneri çarpışmadan yaklaşık 9 saniye önce geldi, en yakın geçiş 202 metre oldu. Diğer karşılaşma türlerinde mesafe açıldı ama çoğunda yetmedi (bölüm 8).
- Dört yönden gelen tehditte kart doğru manevrayı seçti ve simüle uçak döndü, alçaldı ya da tırmandı.
- Kayıtlı bir klipteki **gerçek dron, simüle uçağı 5 denemenin 5'inde döndürdü** (bilgisayarda, kartın algı ve mikrodenetleyici koduyla).
- Kameradan karara gecikmeyi ve güvenli moda geçiş süresini kartta **ölçemedik**; bunu aşağıda açıkça yazıyoruz.

## 1. Problem: gökyüzünde herkes görünmüyor

İnsanlı bir uçakta çarpışmaya karşı son savunma pilotun gözüdür. İnsansız bir uçakta bunu yapacak bir sistem gerekir. İlk akla gelen çözüm transponder ve ADS-B gibi konum yayınlayan cihazlardır, ama bunlar yalnız taşıyanı gösterir ve herkes taşımaz. ABD'de Part 107 kapsamındaki küçük dronların ADS-B yayını yapması yasaktır (14 CFR 107.53), planör ve balonlar başkaları için zorunlu olan bazı hava sahalarında ADS-B'siz uçabilir, kuşlar ise hiçbir şey yayınlamaz. Bu trafiği görmek için hedefin kendisini algılayan bir sensör gerekir.

Kamera hafiftir, ucuzdur ve çoğu İHA'da zaten vardır. Zorluk başka yerde:

- **Hedef küçük.** Kaçmak için zaman varken hedef görüntüde birkaç pikseldir.
- **Zaman az.** Kafa kafaya yaklaşmada karar için yalnız birkaç saniye vardır.
- **Mesafe bilinmiyor.** Tek kamera uzaklığı ölçmez; τ, hedefin görüntüde büyüme hızından çıkarılmak zorundadır.
- **Hesap küçük bir kartta.** Bütün bunlar uçağın üstünde, gerçek zamanlı çalışmalıdır.

Başarıyı havacılığın kullandığı ölçütle sayıyoruz. **Yakın havada çarpışma (NMAC)**, iki aracın aynı anda yatayda 152 metreden ve dikeyde 30 metreden daha yakın geçmesidir.

## 2. Çözüm fikri: yapay zekâ önerir, mikrodenetleyici karar verir

Gökyüzündeki nesneyi bulan yapay zekâ yanılabilir. Bu yüzden Gözcü'de uçağa komut veren parça o değildir. UNO Q'nun iki işlemcisi bu ayrımı donanımda kurmamızı sağladı:

- **MPU (Qualcomm QRB2210, Linux, Python): algı.** Hedefleri bulur, izler, τ'yu hesaplar. Yalnız **raporlar**; uçakla hiç konuşmaz.
- **MCU (STM32U585, Arduino sketch'i): karar.** Raporu okur, yaklaşan tehdit için manevra seçer, manevrayı uçuş sınırlarına ve anahtara göre denetler, uygunsa otopilota tek bir komut gönderir.

Algı ne kadar yanılırsa yanılsın uçağı uçuş sınırlarının dışına, asgari irtifanın altına ya da anahtar kapalıyken bir manevraya sokamaz.

> **Neden UNO Q?** Algı; Linux, Python, OpenCV ve bir sinir ağı istiyor. Güvenlik kararı ise Linux donsa bile çalışmayı sürdüren, zamanlaması belirli bir mikrodenetleyici istiyor. UNO Q ikisini tek kartta, aralarında hazır bir bağlantıyla (Bridge) veriyor. Başka türlü iki ayrı kart ve kendi yazacağımız bir bağlantı gerekecekti.

![Gözcü'nün mimarisi](diyagram/edeler_mimari_ozet.png)

## 3. Çalışma prensibi

### Kareden τ'ya beş adım

1280×720'lik bir kareyi sinir ağına sığdırmak için küçültmek, birkaç piksellik hedefi yok eder. Bu yüzden önce ucuz görüntü işleme **nereye bakılacağını** tam çözünürlükte buluyor, sinir ağı yalnız o küçük parçalar için **"bu ne?"** sorusunu cevaplıyor:

1. **Gökyüzü maskesi:** yer, ağaç ve binalar ayıklanır; adaylar gökyüzünde aranır.
2. **Adaylar:** gökyüzündeki küçük açık ve koyu lekeler bulunur, karede en çok 8 aday alınır.
3. **Kırpıntı:** her adayın çevresi tam çözünürlükten kesilir. Eğitim verisi de aynı fonksiyonla üretildi.
4. **Sınıflandırıcı:** YOLO11n-cls, 96×96 giriş, dört sınıf: dron, kuş, hava aracı, arka plan.
5. **Takip ve τ:** Kalman filtresi hedefi kareler arasında izler. τ, son 1,5 saniyedeki büyüme hızından hesaplanır ve ancak hedef en az %10 büyüdüyse raporlanır.

![Algı bir drona kilitlenmiş: iz, boyut, açı ve τ](gorsel/edeler_kilitlenme.jpg)

### Model

Sınıflandırıcıyı, Halmstad dron veri setinin (CC0 1.0) videolarından kestiğimiz kırpıntılarla eğittik. Arka plan örnekleri, aday üreticimizin gerçekten verdiği yanlış alarmlardan oluşuyor. Veriyi kayıt oturumuna göre böldük, yani test sahnelerini model hiç görmedi.

4454 test görüntüsünde hedeflerin **%95,7'si** arka plandan ayrıldı, arka planda yanlış alarm **%1,2** oldu. Boyuta göre hedef yakalama oranı:

| Hedef boyu (piksel) | < 8 | 8–16 | 16–32 | 32–64 | > 64 |
|---|---|---|---|---|---|
| Dron | 0,87 | 0,98 | 1,00 | 1,00 | 1,00 |
| Kuş | 1,00 | 1,00 | 0,97 | 0,92 | – |
| Hava aracı | 0,98 | 0,99 | 0,88 | 0,86 | 1,00 |
| **Hepsi** | **0,94** | **0,99** | **0,98** | **0,89** | **1,00** |

İz, sınıftan bağımsız olarak "arka plan değil" kararıyla açılıyor; sınıf adı yalnız ekrandaki etikettir. Güvenlik için önemli olan hedefin arka plan sanılmasıdır: dronların %3,9'u, kuşların %0,5'i, hava araçlarının %7,8'i.

**Neden INT8 değil FP32?** 512 örnekte INT8 modelin hedef yakalama oranı 0,961'den 0,859'a, dron dediği dronlar 128'de 87'den 9'a düştü. Burada en pahalı hata kaçırılan bir dron olduğu için FP32'de kaldık ve hızı başka yerden kazandık.

## 4. Yapım aşamaları

Her aşamanın sonunda bir şey ölçtük; bir sonraki aşamanın kararı o ölçümden çıktı.

### Aşama 1: Önce sözleşme ve yer istasyonu

Kartla çalışmaya başlamadan önce mikrodenetleyici ile yer istasyonunun ne konuşacağını yazılı bir mesaj sözleşmesine bağladık. Yer istasyonunu buna göre yazdık ve Gözcü'yü taklit eden bir programla simülasyonda denedik. Kart geldiğinde yalnız bir tarafın gerçek olması gerekiyordu.

![Yer istasyonu simülasyonda: kamera görüntüsü, izler, harita ve Gözcü'nün kararı](screenshots/interface.jpg)

### Aşama 2: Veri ve model

Etiketleri okuyan araçları, kırpıntı üreticisini ve eğitimi hazırladık. İlk modelin hatalarının bir kısmı aslında etiket hatasıydı: arka plan sınıfına etiketsiz kuş ve dronlar karışmıştı. Bunlardan 430 kırpıntıyı bulup çıkardık.

![Modelin test görüntülerindeki karışıklık matrisi](model/edeler_karisiklik.png)

### Aşama 3: Gerçek görüntü ve gökyüzü maskesi

Telefonla çektiğimiz gökyüzü videoları ilk büyük dersi verdi. En kontrastlı adaylar bina ve ağaçlardan geliyor, gerçek bir martıyı listenin dışına itiyordu. Gökyüzü maskesi buradan doğdu.

![Solda maske yok: 8 adayın çoğu tarlaya gidiyor. Sağda maske var: tarla dışarıda, adaylar gökyüzünde ve ufukta](gorsel/edeler_gokyuzu_maskesi.jpg)

### Aşama 4: Kartta hız

Karttaki ilk ölçümde bir karenin işlenmesi 1088 ms sürüyordu (p95). Aday sayısını 8'e indirdik, adayları yarım çözünürlükte aradık ve iş parçacığı sayısını ayarladık: yaklaşık 168 ms. Kamera yayınını MJPEG'e çevirince masa düzeninde 105 ms'ye indi.

![Arduino UNO Q ve bağlantıları](gorsel/edeler_kart_yakin.jpg)

### Aşama 5: Karar kodu mikrodenetleyicide

Kaçınmayı önce Python'da yazıp simülasyonda uçurduk, sonra mikrodenetleyici için C++'a çevirdik. İki sürümün her durumda aynı kararı verdiğini testlerle sabitledik. Son sözü kullanıcıya bırakan fiziksel bir ARM/INHIBIT anahtarı ekledik: INHIBIT konumunda hiçbir manevra uçulmuyor.

![Emniyet kapaklı ARM/INHIBIT anahtarı](gorsel/edeler_anahtar.jpg)

### Aşama 6: 54 sanal karşılaşma

Simülasyon kampanyası iki önemli hata gösterdi. İlki, kaçınmanın erken bitmesiydi: dönüş hedefi kameradan çıkarınca uçak görevine geri dönüyor, yani yeniden hedefe yöneliyordu. Artık son τ dolana kadar bekliyoruz. İkincisi, τ'nun geç gelmesiydi: büyüme şartını %20'den %10'a indirince öneri 5 saniye yerine 9 saniye önce gelmeye başladı.

![Kafa kafaya gelen hafif uçak: büyüme şartını değiştirmenin etkisi](gorsel/edeler_kampanya.png)

### Aşama 7: Gerçek kart, simüle uçak

Kartı, simülasyondaki uçakla aynı masada birleştirdik. Kamera bir ekrana bakıyor, görüntü Wi-Fi ile karta gidiyor, algı ve karar kartta çalışıyor, uçak simülasyonda uçuyor. Fotoğraflara bakarken iki LED kablosunun ters takıldığını fark ettik; bu yüzden iki manevra yanlış kenarda görünüyordu. İki kablonun yerini değiştirmek yetti.

![Test düzeneği: dizüstünün kamerası tablete bakıyor, algı ve karar kartta (tabletteki üçüncü taraf video bulanıklaştırıldı)](gorsel/edeler_kamera_duzeni.jpg)

### Aşama 8: Dört yön ve gerçek dron

Son olarak kartta dört yönü sırayla denedik ve zinciri gerçek bir dron klibiyle baştan sona çalıştırdık. Sonuçları 7. bölümde.

## 5. Devre ve bağlantılar

### Malzeme listesi

| Parça | Adet | Görevi |
|---|---|---|
| [Arduino® UNO™ Q - 4 GB](https://www.robotistan.com/arduino-uno-q-4gb-en) | 1 | Linux tarafında algı, mikrodenetleyicide karar |
| [Aluminyum Soğutucu Seti (Heat Sink)](https://www.robotistan.com/aluminum-heat-sink-kit) | 1 set | Kartın soğutması |
| [Raspberry Pi 45W USB-C White Power Adapter](https://www.robotistan.com/raspberry-pi-45w-usb-c-white-power-adapter-en) | 1 | Kartın beslemesi |
| [5 mm Kırmızı Led Paketi (10'lu)](https://www.robotistan.com/5mm-red-led-package-10) | 6 LED | Yön, ret ve güvenli mod göstergesi |
| [1/4 W 330 R Direnç Paketi (10'lu)](https://www.robotistan.com/14w-330r-resistor-package-10) | 6 direnç | LED akım sınırlama |
| [IC150 4 Feet Medium Toggle Switch](https://www.robotistan.com/ic150-4-feet-medium-toggle-switch) | 1 | ARM/INHIBIT anahtarı |
| [Uçak Tipi Toggle Anahtar Emniyet Kapağı (Siyah)](https://www.robotistan.com/ucak-tipi-toggle-anahtar-emniyet-kapagi-siyah) | 1 | Anahtarın kapağı |
| [USB 2.0 to TTL UART Module 6 Pin Converter - CP2102](https://www.robotistan.com/usb-ttl-converter) | 1 | Mikrodenetleyici ile bilgisayar arasında MAVLink |
| [Büyük Boy Breadboard - 830 Pin](https://www.robotistan.com/breadboard-2) | 2 | Devre |
| [Jumper Kablo E-E (M-M) 65'li Karışık Paket](https://www.robotistan.com/jumper-kablo-e-e-m-m-65li-karisik-paket) | 1 paket | Breadboard bağlantıları |
| [40 Pin Ayrılabilen Dişi-Erkek F-M Jumper Kablo](https://www.robotistan.com/40-pin-ayrilabilen-disi-erkek-f-m-jumper-kablo-100mm) | 1 paket | Kart ile breadboard arası |
| UGREEN Revodok 105 USB-C hub (takımın kendi malzemesi) | 1 | Bilgisayara ek USB girişi |

**Araçlar:** bağlantıları doğrulamak için [USB Lojik Analizör - 24 MHz 8 Kanal](https://www.robotistan.com/usb-lojik-analizor-24-mhz-8-kanal) ve [Mini USB Güç Aktarım Kablo - 50 cm](https://www.robotistan.com/mini-usb-cable-50cm).

**Yazılım:** Arduino App Lab, Python, LiteRT, OpenCV, Ultralytics (eğitim), ArduPilot SITL, mavlink-router, FastAPI.

### Pinler

| Pin | Bağlantı |
|---|---|
| D0 / D1 (Serial1) | CP2102 USB-TTL üzerinden MAVLink, 115200 baud |
| D3 | ARM/INHIBIT anahtarı ile GND arası, `INPUT_PULLUP`, LOW = ARM |
| D5 | Güvenli mod LED'i |
| D6 / D7 | Sol üst / sağ üst LED |
| D8 | Orta LED: reddedilen öneri |
| D9 / D10 | Sol alt / sağ alt LED |

Her LED 330 Ω dirençle sürülüyor; 3,3 V'ta LED başına akım yaklaşık 4 mA. CP2102'nin besleme pini **bağlanmıyor**, yalnız RXD, TXD ve GND kullanılıyor.

![Devre şeması](devre/edeler_devre_semasi.png)

![USB-TTL dönüştürücü: yalnız RXD, TXD ve GND bağlı](gorsel/edeler_usb_ttl.jpg)

![Tamamlanmış devre çalışırken: alçalma kararında alt iki LED yanıyor (devre fotoğrafta 90° dönük)](gorsel/edeler_proje.jpg)

## 6. Yazılım mantığı

### İki işlemci arasındaki bağlantı

Gözcü, UNO Q'nun Bridge bağlantısında yalnız tek yönlü bildirim kullanıyor; böylece yavaş bir mikrodenetleyici algıyı hiç bekletmiyor. Saniyede 20 kez giden `gozcu_hb` "Linux tarafı yaşıyor" demek. Her karede giden `gozcu_trk` ise en tehlikeli hedefin sınıfını, açısını, boyutunu ve τ'sunu taşıyor.

Mikrodenetleyici iki bekçiyle (watchdog) Linux tarafını denetliyor: 150 ms kalp atışı gelmezse Linux donmuş, 350 ms iz raporu gelmezse kamera donmuş sayılıyor. İkisinde de **güvenli mod** başlıyor: D5 LED'i yanıyor ve yeni öneri yapılmıyor.

### Karar kuralı

- **Ne zaman?** Hedef yaklaşıyorsa ve **τ ≤ 10 saniye** ise. Aynı hedef için ikinci kez öneri yapılmaz.
- **Hangi manevra?** Hedef belirgin biçimde yukarıdaysa alçal, aşağıdaysa tırman. Neredeyse tam karşıdaysa **sağa dön**. Değilse hedeften uzağa dön.
- **Ne zaman reddedilir?** Anahtar INHIBIT'teyse; uçak 45°'den fazla yatmış ya da 25°'den fazla yunuslamışsa; alçalma uçağı 30 metrenin altına indirecekse; hava hızı 12 m/s'nin altındayken tırmanma istenirse. Ret durumunda ortadaki LED (D8) yanar ve nedeni yer istasyonuna gider.
- **Nasıl uçulur?** Otopilota tek bir `MAV_CMD_DO_REPOSITION` komutu gider: 400 metre ileride, 60° yanda ya da 40 metre yukarıda/aşağıda bir nokta.
- **Ne zaman biter?** Tehdit geçtikten 1 saniye sonra uçak görevine döner; en geç 20 saniyede biter. Pilot modu değiştirirse Gözcü hemen çekilir.

LED'ler manevranın yönünü gösteriyor: tırmanma D6 + D7, alçalma D9 + D10, sola dönüş D6 + D9, sağa dönüş D7 + D10.

Sözleşmede üç çalışma modu var (yalnız uyar, onay iste, kendisi uygula). Bu sürümün kart kodu yalnız üçüncüsünü (AUTO) uyguluyor.

## 7. Testler ve sonuçlar

Bir güvenlik sistemini doğrudan uçuşta denemek hem riskliydi hem de bu sürede mümkün değildi. Gözcü'yü üç katmanda sınadık:

1. **Bilgisayarda:** 334 otomatik test. Mikrodenetleyicinin C++ kodu Python ikiziyle binlerce rastgele durumda karşılaştırılıyor.
2. **Simülasyonda:** gerçek ArduPlane otopilotuna karşı 54 sanal karşılaşma.
3. **Masada:** gerçek kart, simüle uçak (HITL).

![Üç test katmanı](diyagram/edeler_test_katmanlari.png)

![Masadaki düzen: kart, yer istasyonu ve simüle uçak arasındaki bağlantılar](diyagram/edeler_masa_duzeni.png)

### Hedefler ve ölçümler

| Hedef | Sonuç |
|---|---|
| Algı en az 8 kare/s | ✓ **9,21 kare/s** (masa düzeni, 60 s). Kart 720p H.264'ü kendisi çözerken 6,3 |
| Kameradan karara gecikme < 250 ms (p95) | **Ölçülmedi.** Algının içinde, yakalamadan çıkışa 118 ms (p95); kamera aktarımı ve Bridge bu sayıda yok |
| Linux susunca güvenli mod < 200 ms | **Süre ölçülmedi.** 150 ms'lik eşik bilgisayarda test edildi, güvenli mod kartta görüldü |
| Kamera donunca güvenli mod < 500 ms | **Süre ölçülmedi.** 350 ms'lik eşik bilgisayarda test edildi, güvenli mod kartta görüldü |
| Uçuş sınırı dışındaki öneriler reddedilir | ✓ Bilgisayarda 3000 rastgele durum; ✓ kartta anahtar ve asgari irtifa |
| En az 50 karşılaşma | ✓ 54 |

### Kartta dört yön

Karta sırayla dört yönden sentetik tehdit gönderdik; uçak simülasyondaydı.

| Tehdit | Karar ve LED'ler | Uçak ne yaptı |
|---|---|---|
| Soldan | Sağa dön, D7 + D10 | Yön 8° → 79° |
| Sağdan | Sola dön, D6 + D9 | Yön 338° → 272° |
| Yukarıdan | Alçal, D9 + D10 | İrtifa 100 → 85 m |
| Aşağıdan | Tırman, D6 + D7 | İrtifa 100 → 134 m |

![Dört manevra ve LED'leri](gorsel/edeler_dort_yon.jpg)

Tehdit programı bitip kalp atışı kesilince D5 yandı ve güvenli mod başladı; uçak görevine devam etti.

### Gerçek drondan dönüşe

Lisansı serbest bir dron klibini (`V_DRONE_001`, CC0) saniyede 9 kareyle algıya yayınladık. Algının Bridge mesajlarını, bilgisayar için derlenen aynı sketch aldı ve simüle uçağı uçurdu. **5 denemenin 5'inde** ilk öneri dronun kendisinden geldi (τ 7,8 s), karar sağa dönüş oldu ve uçak 91°'den 161°'ye döndü.

![Tam zincir: kamerada dron, Gözcü'de AVOID, haritada sağa dönen uçak](gorsel/edeler_tam_zincir.jpg)

Aynı zincir kartta canlı kamerayla da baştan sona çalıştı: ekranda oynayan videodan gelen öneriler simüle uçağı döndürdü. Bunu tespitin doğruluğuna değil, zincirin çalıştığına kanıt sayıyoruz. Kayıtlardan birinde öneriyi tetikleyen nesne büyük olasılıkla dron değil, yerdeki bir cisimdi.

## 8. Sınırlar

- **Karşılaşmaların çoğu hâlâ yakın geçiş.** 54 karşılaşmanın 48'i Gözcü'yle de NMAC sayıldı. Gözcü bunu yalnız kafa kafaya gelen hafif uçakta tamamen önledi; diğerlerinde mesafeyi açtı ama yetmedi. Nedenleri: tek kameranın görüş alanı, küçük hedefte τ'nun hesaplanamaması ve geç gelen öneri.
- **Yere yakın yanlış alarmlar.** Gözcü gökyüzüne bakmak için tasarlandı. Bina, ağaç ya da zemin görüntüyü doldurunca bir kısmını dron sanabiliyor.
- **Uçuş yapılmadı.** Testler simülasyon ve masadan ibaret; kamera, ekrana bakan bir dizüstü kamerasıydı.
- **Hız kaynağa bağlı.** 10 kare/s MJPEG kaynakta 9,2; kart H.264 çözerken 6,3 kare/s.
- **Veri ağırlıkla tek kaynaktan** (İsveç, gündüz). Başka kamera, ışık ve iklimde ölçülmedi.
- **Tek kamera, aynı anda tek tehdit.**

## 9. Kendiniz kurun

Adımların tamamı, komutları ve beklenen çıktılarıyla iki depoda duruyor. Kısaca:

1. **Kart, Linux tarafı:** `gozcu-model` deposunu klonlayın, `bash board/setup.sh` çalıştırın, modeli `v1-model` sürümünden indirin.
2. **Kamera:** bilgisayardan 10 kare/s MJPEG yayını açın; `board/perception.py --out -` her kare için bir satır yazar.
3. **Kart, mikrodenetleyici:** App Lab uygulamamızı (`edeler_gozcu_app_lab_v1.zip`) açın, **MAVLink** (Oleg Kalachev) ve **Arduino_RouterBridge** kütüphanelerini ekleyin.
4. **Yer istasyonu ve simülasyon:** `gozcu-gcs` deposunda `./start.sh`, ArduPlane SITL ve mavlink-router.
5. **Kamerasız deneme:** `python board/bridge_out.py --fake-threat 12 --from right` (ya da `left`, `above`, `below`).

mavlink-router üç ucu birbirine bağlıyor:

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

Yer istasyonu buna `./start.sh --conn udpin:127.0.0.1:14551` ile bağlanır. Kart olmadan denemek için `mcu/README.md` içindeki "The whole chain on one computer" bölümüne bakın.

## 10. Kod, lisans ve teşekkür

- [github.com/EmirAkay-007/gozcu-gcs](https://github.com/EmirAkay-007/gozcu-gcs) (MIT): yer istasyonu, mikrodenetleyici kodu, simülasyon araçları.
- [github.com/EmirAkay-007/gozcu-model](https://github.com/EmirAkay-007/gozcu-model) (AGPL-3.0): algı, eğitim ve kart uygulaması.

**Veri:** Halmstad drone detection dataset, CC0 1.0. F. Svanström, F. Alonso-Fernandez, C. Englund, "A dataset for multi-sensor drone detection", *Data in Brief* 39 (2021) 107521; F. Svanström, yüksek lisans tezi, Halmstad Üniversitesi, 2020. Harita: © OpenStreetMap katkıcıları.

**Yazılım:** Ultralytics, LiteRT, OpenCV, NumPy, Pillow, msgpack, arduino-router, Arduino_RouterBridge, MAVLink, pymavlink, mavlink-router, ArduPilot SITL, ffmpeg, FastAPI, Leaflet. Lisansları depolarda yazıyor.

Yarışmayı düzenleyen Robotistan'a, kartı geliştiren Arduino'ya, veri setini açan araştırmacılara ve ArduPilot ile MAVLink topluluklarına teşekkür ederiz.

## 11. Takım

- **Hüseyin Emir Akay** ([EmirAkay-007](https://github.com/EmirAkay-007)), Atatürk Üniversitesi Bilgisayar Mühendisliği: yer istasyonu, algı ve model, mikrodenetleyici kodu, simülasyon.
- **Ömer Mahfuz Eren** ([maRhfzN](https://github.com/maRhfzN)): kartın kurulumu ve kablolaması, sketch'in App Lab ile yüklenmesi, karttaki ölçümler ve çekimler.
