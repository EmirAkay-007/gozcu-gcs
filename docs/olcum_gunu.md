# Gözcü: çekim ve ölçüm günü

Kartla çalışabileceğimiz tek oturum. Amaç: taahhüt edilen ölçümleri ve demo videosunun ham
çekimlerini **tek seferde, eksiksiz** almak. Kurgu ve yazı sonra karta ihtiyaç duymadan yapılır.
Her bölümün sonunda **kaydedilecekler** yazıyor; gün bitmeden hepsi Drive'a.

Sıra, sketch'i en az kez değiştirecek şekilde: önce ölçüm sketch'i (A), sonra ana sketch (B).
Tahmini süre: A ~45 dk, B ~65 dk, C ~30 dk.

## 0. Önceden hazır olacaklar

- [ ] İki repoda `git pull`; kartta `pip install -r board/requirements.txt` (`.venv-board`).
- [ ] Ana sketch App Lab'de derleniyor, `python board/bridge_out.py --check` geçiyor.
- [ ] Ölçüm sketch'i için App Lab'de ayrı bir app: sketch klasörüne `mcu/latency_test/latency_test.ino`,
      `mcu/latency_test/latency_meter.h` ve `mcu/gozcu_link.h` yan yana.
- [ ] Demo için **yaklaşan hedef videosu**: Halmstad `V_DRONE_001` (Emir telefona atacak), tam ekran oynatılacak.
- [ ] Ekran kaydı programı (SITL haritası ve YKİ için) ve ayrı bir telefonla masayı çekecek kamera.
- [ ] Laptop kamera ayarı ve yayın döngüsü (`gozcu-model/board/README.md`), bir terminalde açık:

```bash
v4l2-ctl -d /dev/video0 -c exposure_dynamic_framerate=0 -c power_line_frequency=1
while true; do
  ffmpeg -hide_banner -loglevel warning -f v4l2 -input_format mjpeg -video_size 1280x720 -framerate 30 -i /dev/video0 \
         -vf "select='isnan(prev_selected_t)+gte(t-prev_selected_t\,0.099)'" -fps_mode vfr \
         -c:v mjpeg -q:v 3 -f mpjpeg -listen 1 http://0.0.0.0:8090/cam.mjpg
  sleep 0.5
done
```

Aşağıda `<LAPTOP-IP>` laptopun `hostname -I` ile görülen ilk adresi. Kart komutları `~/gozcu-model`
içinde, `.venv-board` açıkken.

## A. Ölçüm sketch'i ile (`latency_test`)

App Lab'de ölçüm app'ini çalıştır; monitörde `latency test: ready` görünmeli.

### A1. Canlı algı hızı (60 s)

Telefonda gökyüzü videosu tam ekran, kameranın 30–40 cm önünde.

```bash
python board/perception.py --source http://<LAPTOP-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --duration 60 --out canli_60s.jsonl
```

Kaydedilecek: terminaldeki ÖZET (kare/s, gecikme, `total` p50/p95, en uzun çıkış aralığı), `canli_60s.jsonl`.

### A2. Kameradan karara gecikme (~3 dk)

Kamerayı breadboard'daki **D8 LED'ine** çevir; LED karede net, büyükçe görünsün (10–20 px yeter).

```bash
python board/perception.py --source http://<LAPTOP-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --snapshot kare.jpg
```

`kare.jpg`'de 100 px'lik ızgaradan LED'in yerini oku (ör. LED 610–630 ve 330–350 arasında →
`610,330,20,20`). Sonra:

```bash
python board/perception.py --source http://<LAPTOP-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out bridge --out gecikme.jsonl \
       --latency-roi X,Y,W,H
```

Monitörde 5 s'de bir `status:` satırı akar. `LED levels (off .., on ..)` iki sayı arasında en az 20
fark olmalı; `not ready` yazıyorsa ROI yanlış ya da LED sönük. ~2 dk sonra:
`LATENCY camera->MCU over 100 switches: p50 .. ms, p95 .. ms, worst .. ms; missed ..`

Kaydedilecek: monitör çıktısının tamamı (`gecikme_monitor.txt`), `gecikme.jsonl`, `kare.jpg`,
ve LED'in kamerada yanıp söndüğü 10 s'lik bir telefon videosu (yöntemi göstermek için).

### A3. Güvenli mod: Linux donunca (10 tekrar)

A2'deki `perception.py` çalışırken, kartta **ikinci** bir terminalde:

```bash
P=$(pgrep -f "board/perception.py" | head -1); echo "perception pid $P"
for i in $(seq 10); do kill -STOP $P; sleep 2; kill -CONT $P; sleep 4; done
```

Her donmada monitörde iki satır beklenir: `SAFE MODE: MPU silent, ~150 ms after its last heartbeat`
ve `SAFE MODE: perception stale, ~350 ms ...`. D5 LED'i yanar, sonra söner.

### A4. Güvenli mod: kamera donunca (10 tekrar)

`perception.py` çalışmaya devam ederken, **laptopta** ikinci bir terminalde:

```bash
for i in $(seq 10); do pkill -STOP -f "ffmpeg.*cam.mjpg"; sleep 2; pkill -CONT -f "ffmpeg.*cam.mjpg"; sleep 6; done
```

Her donmada yalnız `SAFE MODE: perception stale, ~350 ms ...` beklenir (heartbeat sürer).
Kartta `kaynak koptu, yeniden bağlanılıyor...` / `kaynak geri geldi` satırları normal.

Kaydedilecek: A3 ve A4'ün monitör çıktısı (`guvenli_mod_monitor.txt`), D5'in yandığı kısa bir video.

## B. Ana sketch ile: demo çekimleri

Ana app'teki sketch, gozcu-gcs'teki `mcu/sketch/sketch.ino` olmalı (13 Aralık sürümü; yer
istasyonuna durum, öneri ve olay metinlerini gönderen sürüm). App Lab'de sketch klasörüne
`sketch.ino`'yu ve yanına `mcu/`'dan `avoid.h`, `avoid.cpp`, `gozcu_link.h`'yi kopyala, yükle.
Seri monitörde `gozcu mcu basladi` ve 5 s'de bir `hb/s ... otopilot var ARM acik` beklenir.

Ana app'i çalıştır. HITL düzenini her zamanki gibi kur (SITL + mavlink-router + kart + YKİ); uçağı
`tools/sitl_auto.py` ile AUTO'da uçur. ARM anahtarı ARM. Ekran kaydını (SITL haritası + YKİ) başlat,
telefonla masayı (kamera, telefon ekranı, LED'ler) çek. Her çekimin başında saati ya da çekim
numarasını sesli söyle: kurguda eşlemek için.

Her tehdidi uçak karenin **düz kenarındayken** başlat (`sitl_auto.py`'nin yazdığı `hdg` birkaç
saniyedir sabit): köşede yatış 45°'yi aşar ve MCU o anda her manevrayı zarf dışı (`G_WHY 1`) diye
reddeder. Kenarlar 2 km olduğu için bu, zamanın ~%4'ü.

### B1. Kamerasız kaçınma (yedek çekim, mutlaka)

```bash
python board/bridge_out.py --fake-threat 12
```

Beklenen: τ ~10 s'ye inince yön LED'leri yanar, SITL'de uçak döner, hedef "geçince" (+1 s) AUTO'ya döner.
İlk satır iz kimliğini yazar (`track id ...`). Her koşu yeni kimlik alır: MCU karara bağladığı bir
kimliğe bir daha öneri yapmadığı için B3 ve B3b'nin de öneri görmesi buna bağlı.

### B2. Gerçek zincir: yaklaşan hedef

Telefonda yaklaşan hedef videosu (`V_DRONE_001`), kameranın önünde. Kartta:

```bash
python board/perception.py --source http://<LAPTOP-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out bridge --out demo_b2.jsonl
```

Beklenen: τ ≤ 10 s'de öneri; AUTO modunda LED + SITL'de kaçınma; YKİ'de Gözcü'nün durumu ve öneri.
(Ana sketch izleri, `Tk_*`, henüz göndermiyor: YKİ'nin iz tablosu boş kalır; durum, öneri ve olay
günlüğü görünür.) Her videoyla 2–3 kez.

### B3. Ret: ARM anahtarı INHIBIT

Anahtar INHIBIT, B1'i tekrarla. Beklenen: orta LED (D8, ret) yanar, uçak dönmez, YKİ'de
"switch on INHIBIT".

### B3b. Ret: zarf dışı, asgari irtifa

Taahhüt edilen hedef "zarf dışı önerilerin tamamının reddi"; INHIBIT yalnız anahtarı gösterir, bu
madde MCU'nun uçuş zarfı denetimini kartta gösterir. Anahtarı yeniden **ARM** yap. Laptopta
`sitl_auto.py`'yi Ctrl+C ile durdur ve alçakta yeniden başlat (uçak inmeden yeni göreve geçer):

```bash
.venv/bin/python -E tools/sitl_auto.py --alt 60
```

Uçak ~40 s'de iner. Ekrandaki `alt` ~60 m'de durunca ve uçak düz kenardayken kartta:

```bash
python board/bridge_out.py --fake-threat 12 --from above
```

Beklenen: hedef yukarıdan geldiği için MCU alçalmayı seçer ama reddeder (60 − 40 = 20 m, asgari
30 m'nin altında): orta LED (D8) yanar, uçak alçalmaz, YKİ'de "refused: below minimum altitude"
(`G_WHY 2`). Sonra `sitl_auto.py`'yi `--alt` olmadan yeniden başlat (100 m) ve B4'e geç.
(Bu akış 12 Aralık'ta ArduPlane 4.7.3 SITL'de MCU kodunun bilgisayar sürümüyle denendi: 60 m'de
yukarıdan tehdit `G_WHY 2` ve D8; 100 m'ye dönünce aynı tehdit kabul, D9+D10.)

### B4. Watchdog: MPU durunca

B2 çalışırken `perception.py`'yi Ctrl+C ile durdur. Beklenen: D5 yanar, YKİ'de "Faults: MPU silent" ve
"perception stale" görünür; yeniden başlatınca söner.

Kaydedilecek: ekran kayıtları, telefon videoları, `demo_b2.jsonl`, YKİ'nin kayıtları (masaüstündeki
"Gözcü GCS logs" klasörü), SITL/MAVProxy log'ları.

## C. Yayın için: fotoğraflar ve dosyalar (~30 dk)

Yarışma kılavuzu jüri puanının 35'ini anlatım, kod ve devre şeması ile malzeme listesine veriyor ve
her aşamanın fotoğraf ya da videoyla gösterilmesini istiyor. Bunların karta bağlı olanları bugün
alınmazsa sonradan alınamaz. Bütün dosyalar `edeler_` ile başlasın: küçük harf, Türkçe karakter ve
boşluk yok (kılavuz kuralı).

**Fotoğraflar** (yatay, iyi ışıkta, arka plan sade; telefonla yeterli):

- [ ] `edeler_kapak.jpg`: düzeneğin tamamı tek karede (kart, breadboard, kamera, telefon, ekranda
      SITL ve YKİ). Kapak görseli olacak; en özenli fotoğraf bu.
- [ ] `edeler_kablolama_ust.jpg`: breadboard ve kartın pinleri yukarıdan, hangi kablonun hangi pine
      gittiği okunacak kadar yakın.
- [ ] `edeler_kart_yakin.jpg`: UNO Q'nun yakın çekimi, bağlı pinler görünür.
- [ ] `edeler_led_tirman.jpg`, `_alcal`, `_sol`, `_sag`, `_ret`, `_guvenli_mod`: her LED durumu için
      bir kare (B1, B3, B3b, B4 sırasında çekilebilir).
- [ ] `edeler_anahtar.jpg` ve `edeler_usb_ttl.jpg`: ARM/INHIBIT anahtarı ve USB-TTL bağlantısı.
- [ ] `edeler_hitl_masa.jpg`: masa düzeni ve ekran (SITL haritası + YKİ) aynı karede.

**Dosyalar:**

- [ ] **App Lab app'inin ZIP'i**: ana app (ölçüm app'i değil) App Lab'den dışa aktarılsın ya da app
      klasörü ZIP'lensin; adı `edeler_app_lab_v1.zip`. Hub'a *ADD ARDUINO APP* ile yüklenecek. ZIP
      açılabilir olsun, gereksiz dosya içermesin, içinde parola ya da anahtar olmasın.
- [ ] **Parça kontrolü**: malzeme listesindeki her parça kartta gerçekten kullanılan parçayla aynı
      mı (LED renkleri, direnç değerleri, anahtar tipi, USB-TTL modeli, hub)? Farkları not et.
- [ ] **Devre şeması kontrolü**: `docs/devre/edeler_devre_semasi.png`'yi breadboard'la karşılaştır.
      Her LED doğru pinde ve uzun bacağı (anot) pin tarafında mı; anahtar D3 ile GND arasında mı; CP2102'nin
      TXD'si D0'a, RXD'si D1'e, GND'si GND'ye mi gidiyor, besleme pini boşta mı? Farkları not et.

## D. Çıkmadan önce

- [ ] A1 ÖZET, A2 LATENCY satırı, A3/A4 SAFE MODE satırları bir metin dosyasında
- [ ] Bütün `.jsonl`, `kare.jpg`, monitör çıktıları, ekran kayıtları ve videolar Drive'da
- [ ] C bölümündeki fotoğraflar ve App Lab ZIP'i Drive'da
- [ ] Ana sketch kartta yüklü bırakıldı
