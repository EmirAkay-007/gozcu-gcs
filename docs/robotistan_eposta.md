# Robotistan e-postası (taslak)

> Hub yayını açılınca `[HUB-BAĞLANTISI]` doldurulur ve e-posta gönderilir. Ek: `edeler_proje_dosyalari.zip`.

**Konu:** Arduino UNO Q Yarışması – Edeler Takımı – Gözcü Projesi

---

Merhaba,

Arduino UNO Q Türkiye İnovasyon Proje Yarışması için projemizi gönderiyoruz.

**Proje adı:** Gözcü

**Takım adı:** Edeler

**Takım üyeleri:** Hüseyin Emir Akay, Ömer Mahfuz

**Kategori:** Yapay Zekâ

**Kısa tanıtım:** Gözcü, küçük insansız hava araçları için tek kamerayla çalışan bir algıla-ve-kaçın
sistemidir. UNO Q'nun Linux tarafı (QRB2210) kameradan gelen görüntüde gökyüzündeki dron, kuş ve
hava araçlarını bir YOLO11n sınıflandırıcısıyla bulur, izler ve çarpışmaya kalan süreyi (τ) hesaplar.
Mikrodenetleyici tarafı (STM32U585) bu öneriyi kendi güvenlik kurallarıyla değerlendirir, kaçınma
manevrasını MAVLink üzerinden otopilota uygulatır ve Linux tarafı susarsa güvenli moda geçer.
Yapay zekâ önerir, mikrodenetleyici karar verir. Sistem, kart üzerinde ArduPilot simülasyonuna bağlı
olarak (HITL) saniyede 9,2 karede çalıştı.

**Cihaz ve bileşenler:**

- Arduino UNO Q 4 GB
- Alüminyum Soğutucu Seti
- Raspberry Pi 45W USB-C Güç Adaptörü (beyaz)
- 5 mm kırmızı LED (6 adet), 1/4 W 330 Ω direnç (6 adet)
- IC150 toggle anahtar ve uçak tipi emniyet kapağı
- CP2102 USB-TTL dönüştürücü
- 830 pinli breadboard (2 adet), jumper kablolar (erkek-erkek ve dişi-erkek)
- UGREEN Revodok 105 USB-C hub (takımın kendi malzemesi)

Robotistan bağlantılarıyla tam liste ekteki `edeler_bom.xlsx` dosyasındadır.

**Donanım ve araçlar:** USB lojik analizör (24 MHz, 8 kanal) ve mini USB kablosu.

**Yazılım ve platformlar:** Arduino App Lab, Python, LiteRT, OpenCV, Ultralytics (eğitim),
ArduPilot SITL, mavlink-router, FastAPI.

**Kaynak kod:**

- <https://github.com/EmirAkay-007/gozcu-gcs> (yer istasyonu, MCU kodu, simülasyon araçları)
- <https://github.com/EmirAkay-007/gozcu-model> (algı hattı ve model)

**Ekteki dosyalar (`edeler_proje_dosyalari.zip`):** proje metni (`edeler_proje_metni.pdf`), demo
videosu (`edeler_video.mp4`), kapak görseli (`edeler_kapak.jpg`), devre şeması
(`edeler_devre_semasi.pdf`), malzeme listesi (`edeler_bom.xlsx`), App Lab uygulaması
(`edeler_app_lab_v1.zip`) ve fotoğraflar (`edeler_*.jpg`).

**Arduino Project Hub bağlantısı:** [HUB-BAĞLANTISI]

Saygılarımızla,
Hüseyin Emir Akay – Edeler Takımı
