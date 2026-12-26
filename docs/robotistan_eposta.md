# Robotistan e-postası (taslak)

> Hub yayını açılınca `[...]` alanları doldurulur ve e-posta gönderilir. Sıra ve alan adları kılavuzun
> örnek şablonundaki gibidir. Telefon ve e-posta adresi bu dosyaya yazılmaz (depo herkese açık);
> yalnız gönderilen e-postaya yazılır.

**Konu:** Arduino UNO Q Yarışması – Edeler Takımı – Gözcü Projesi

---

Merhaba,

Arduino UNO Q Türkiye İnovasyon Proje Yarışması kapsamında tamamladığımız projemize ait bilgileri ve
maker.robotistan.com üzerinde yayınlanması için gerekli dosyaları iletiyoruz.

**Proje Adı:** Gözcü

**Takım Adı:** Edeler

**Takım Üyeleri:** Hüseyin Emir Akay, Ömer Mahfuz Eren

**Proje Kategorisi:** Yapay Zekâ

**Kısa Proje Açıklaması:** Gözcü, küçük insansız hava araçları için tek kamerayla çalışan bir algıla-ve-kaçın
sistemidir. UNO Q'nun Linux tarafı (QRB2210) kameradan gelen görüntüde gökyüzündeki dron, kuş ve
hava araçlarını bir YOLO11n sınıflandırıcısıyla bulur, izler ve çarpışmaya kalan süreyi (τ) hesaplar.
Mikrodenetleyici tarafı (STM32U585) bu öneriyi kendi güvenlik kurallarıyla değerlendirir, kaçınma
manevrasını MAVLink üzerinden otopilota uygulatır ve Linux tarafı susarsa güvenli moda geçer.
Yapay zekâ önerir, mikrodenetleyici karar verir. Sistem, kart üzerinde ArduPilot simülasyonuna bağlı
olarak (HITL) saniyede 9,2 karede çalıştı.

**Kullanılan Cihaz ve Bileşenler:**

- Arduino UNO Q 4 GB
- Alüminyum Soğutucu Seti
- Raspberry Pi 45W USB-C Güç Adaptörü (beyaz)
- 5 mm kırmızı LED (6 adet), 1/4 W 330 Ω direnç (6 adet)
- IC150 toggle anahtar ve uçak tipi emniyet kapağı
- CP2102 USB-TTL dönüştürücü
- 830 pinli breadboard (2 adet), jumper kablolar (erkek-erkek ve dişi-erkek)
- UGREEN Revodok 105 USB-C hub (takımın kendi malzemesi)

Robotistan bağlantılarıyla tam liste ekteki `edeler_bom.xlsx` dosyasındadır.

**Kullanılan Donanım ve Araçlar:** USB lojik analizör (24 MHz, 8 kanal) ve mini USB kablosu.

**Kullanılan Yazılım ve Platformlar:** Arduino App Lab, Python, LiteRT, OpenCV, Ultralytics (eğitim),
ArduPilot SITL, mavlink-router, FastAPI.

**Kaynak kod:**

- <https://github.com/EmirAkay-007/gozcu-gcs> (yer istasyonu, MCU kodu, simülasyon araçları)
- <https://github.com/EmirAkay-007/gozcu-model> (algı hattı ve model)

**Arduino Project Hub Proje Linki:** [HUB-BAĞLANTISI]

Projenin detaylı açıklaması, görselleri, videosu, kaynak kodları ve teknik dosyaları ekteki
sıkıştırılmış dosya içerisinde yer almaktadır:

**Ek Dosya:** `edeler_proje_dosyalari.zip`

Edeler Takımı
Hüseyin Emir Akay
E-posta: [E-POSTA]
Telefon: [TELEFON]
