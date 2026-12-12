# Gözcü: çekim ve ölçüm günü

Kartla çalışabileceğimiz tek oturum. Amaç: taahhüt edilen ölçümleri ve demo videosunun ham
çekimlerini **tek seferde, eksiksiz** almak. Kurgu ve yazı sonra karta ihtiyaç duymadan yapılır.
Her bölümün sonunda **kaydedilecekler** yazıyor; gün bitmeden hepsi Drive'a.

Sıra, sketch'i en az kez değiştirecek şekilde: önce ölçüm sketch'i (A), sonra ana sketch (B).
Tahmini süre: A ~45 dk, B ~60 dk.

## 0. Önceden hazır olacaklar

- [ ] İki repoda `git pull`; kartta `pip install -r board/requirements.txt` (`.venv-board`).
- [ ] Ana sketch App Lab'de derleniyor, `python board/bridge_out.py --check` geçiyor.
- [ ] Ölçüm sketch'i için App Lab'de ayrı bir app: sketch klasörüne `mcu/latency_test/latency_test.ino`,
      `mcu/latency_test/latency_meter.h` ve `mcu/gozcu_link.h` yan yana.
- [ ] Demo için **yaklaşan hedef videoları** (Emir seçip gönderecek): telefonda tam ekran oynatılacak.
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

Ana app'i çalıştır. HITL düzenini her zamanki gibi kur (SITL + mavlink-router + kart + YKİ); uçağı
`tools/sitl_auto.py` ile AUTO'da uçur. ARM anahtarı ARM. Ekran kaydını (SITL haritası + YKİ) başlat,
telefonla masayı (kamera, telefon ekranı, LED'ler) çek. Her çekimin başında saati ya da çekim
numarasını sesli söyle: kurguda eşlemek için.

### B1. Kamerasız kaçınma (yedek çekim, mutlaka)

```bash
python board/bridge_out.py --fake-threat 12
```

Beklenen: τ ~10 s'ye inince yön LED'leri yanar, SITL'de uçak döner, hedef "geçince" (+1 s) AUTO'ya döner.

### B2. Gerçek zincir: yaklaşan hedef

Telefonda yaklaşan hedef videosu, kameranın önünde. Kartta:

```bash
python board/perception.py --source http://<LAPTOP-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out bridge --out demo_b2.jsonl
```

Beklenen: τ ≤ 10 s'de öneri; AUTO modunda LED + SITL'de kaçınma; YKİ'de Gözcü'nün durumu ve öneri.
(YKİ izleri MCU'nun MAVLink'le gönderdiği `Tk_*` alanlarından gösterir; ana sketch göndermiyorsa
iz tablosu boş kalır, kaçınma yine çalışır.) Her videoyla 2–3 kez.

### B3. Ret: ARM anahtarı INHIBIT

Anahtar INHIBIT, B1'i tekrarla. Beklenen: orta LED (D8, ret) yanar, uçak dönmez, YKİ'de
"switch on INHIBIT".

### B4. Watchdog: MPU durunca

B2 çalışırken `perception.py`'yi Ctrl+C ile durdur. Beklenen: D5 yanar, YKİ'de "Faults: MPU silent" ve
"perception stale" görünür; yeniden başlatınca söner.

Kaydedilecek: ekran kayıtları, telefon videoları, `demo_b2.jsonl`, YKİ'nin kayıtları (masaüstündeki
"Gözcü GCS logs" klasörü), SITL/MAVProxy log'ları.

## C. Çıkmadan önce

- [ ] A1 ÖZET, A2 LATENCY satırı, A3/A4 SAFE MODE satırları bir metin dosyasında
- [ ] Bütün `.jsonl`, `kare.jpg`, monitör çıktıları, ekran kayıtları ve videolar Drive'da
- [ ] Ana sketch kartta yüklü bırakıldı
