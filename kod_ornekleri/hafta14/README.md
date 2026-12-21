# Hafta 14 — Kod Örnekleri (Dağıtım: Docker, compose, nginx, ortamlar/12-factor, CI)

Bu klasör Hf.13'ün `sunucu/` ve `istemci/` klasörlerinin ÜZERİNE büyür.
**Sunucu tarafı uygulama kodu (`app/*.py`) neredeyse hiç değişmez** — bu
haftanın konusu kodun NASIL paketlenip çalıştırıldığıdır, kodun kendisi
değildir. Tek istisna: `app/ayarlar.py` (`veritabani_yolu` alanı) ve
`app/veritabani.py` (`create_engine` satırı) — bkz. aşağıdaki "Üretim
sırasında güncellenen KARAR" bölümü. İstemci tarafında yalnızca
`src/api/istemci.ts` (`TABAN_URL`) ve `src/api/ws.ts` (`wsUrl`) güncellenir,
`.env.production` eklenir; geri kalan tüm istemci kodu Hf.13'ten aynen
kalır.

Hafta kökü, CI'ın konumu açısından AYRI bir git deposuymuş gibi düşünülür
(`.github/workflows/ci.yml` burada durur, gerçek bir depoda bu her zaman
depo kökünde olur).

## Klasör yapısı

```
hafta14/
├── sunucu/              Hf.13'ün sunucu kodu + YENİ Dockerfile/.dockerignore
├── istemci/              Hf.13'ün istemci kodu + YENİ Dockerfile/.dockerignore/nginx.conf/.env.production
├── docker-compose.yml    sunucu + istemci (nginx) servisleri, kalıcı hacimler
├── .env.example          compose için (SECRET_KEY/CORS_ORIGINS)
├── nginx/
│   ├── sertifika-uret.sh yerel TLS sertifikası üretir (nginx/certs/ altına)
│   └── sertifika-uret.ps1 aynı betiğin PowerShell (Windows) sürümü
└── .github/workflows/ci.yml   3 iş: sunucu-testleri, istemci-derleme, imaj-derleme
```

## Kurulum ve tek komutla ayağa kaldırma

```bash
cd kod_ornekleri/hafta14
cp .env.example .env                 # SECRET_KEY'i üretimde güçlü bir değerle değiştirin
bash nginx/sertifika-uret.sh         # nginx/certs/anahtar.pem + sertifika.pem üretir
docker compose up --build
```

Windows'ta (PowerShell) `cp` yerine `Copy-Item .env.example .env`, betik
yerine `powershell -ExecutionPolicy Bypass -File .\nginx\sertifika-uret.ps1`
kullanılır; `docker compose` komutları aynıdır.

Tarayıcıda `https://localhost` açılır (kendinden imzalı sertifika uyarısı
kabul edilir). `docker compose down` (hacimler silinmeden) + tekrar `up`
ile `bilet.db` içindeki verinin kalıcı olduğu doğrulanır (bkz. §5 aşağıda).

## Üretim sırasında güncellenen KARAR: dosya hedefli hacimden dizin hedefli hacme

İlk sürümde `bilet.db` bir adlandırılmış hacme DOSYA hedefli bağlanıyordu
(`veri:/uygulama/bilet.db`). Bu, gerçek `docker compose up --build` ile
test edildiğinde, bu makinedeki Docker Engine'de (`29.4.0`, OrbStack arka
ucu) container oluşturma aşamasında şu hatayla BAŞARISIZ olmuştur:

```
Error response from daemon: source /var/lib/docker/.../merged/uygulama/bilet.db is not directory
```

Bu, kod örneğine özgü bir hata DEĞİLDİR — vanilla bir `busybox` imajıyla
(hiçbir proje koduna bağlı olmadan) izole bir tekrar üretimle
DOĞRULANMIŞTIR: bu Docker Engine sürümü bir adlandırılmış hacmi TEK bir
DOSYA hedefine bağlarken imajdaki dosya içeriğini hacme KOPYALAMAYI
desteklemez (yalnızca bir DİZİN hedefi desteklenir — kontrast:
`bildirimler:/uygulama/bildirimler`, aynı ortamda SORUNSUZ çalışır ve
ayrıca doğrulanmıştır).

Koordinatör kararıyla (brif KARAR güncellemesi, bkz.
`brifler/hafta14-brif.md` başındaki "GÜNCELLEME" notu) çözüm: `bilet.db`
artık bir DİZİN hedefli adlandırılmış hacme taşınır (`veri:/uygulama/veri`),
gerçek dosya yolu `VERITABANI_YOLU=/uygulama/veri/bilet.db` ortam
değişkeniyle verilir. Bu, haftanın "sunucu app kodu değişmez" ilkesinin TEK
istisnasını gerektirmiştir:

- `sunucu/app/ayarlar.py`: `Ayarlar` sınıfına `veritabani_yolu: str =
  "bilet.db"` alanı eklendi (varsayılan DEĞİŞMEDİ — yerel geliştirme
  davranışı aynen kalır).
- `sunucu/app/veritabani.py`: `create_engine("sqlite:///bilet.db", ...)`
  satırı `create_engine(f"sqlite:///{get_ayarlar().veritabani_yolu}", ...)`
  oldu (tek satır + bir import).
- `sunucu/Dockerfile` (`veri_dizinleri_hazirla` etiketi): `RUN touch
  bilet.db` yerine `RUN mkdir -p veri bildirimler` + `chown` (ikisi de
  birer DİZİN).
- `docker-compose.yml`: `veri:/uygulama/bilet.db` yerine
  `veri:/uygulama/veri` + `sunucu.environment.VERITABANI_YOLU`.

Bu değişiklik dışında sunucu tarafı uygulama davranışı DEĞİŞMEMİŞTİR;
`Ayarlar(BaseSettings)`'in "config ortamdan gelir" deseni (Ünite 1) aynen
korunmuştur — Python kodu hangi ortamda çalıştığını BİLMEZ, yalnızca farklı
bir ortam değişkeni değeri okur.

## Doğrulama kanıtı (bu ortamda, 2026-09-07)

Bu ortamda Docker Engine BAŞLANGIÇTA çalışmıyordu (`docker info` bağlantı
hatası verdi — OrbStack arka planda kapalıydı); OrbStack başlatıldıktan
sonra (`open -a OrbStack`) `docker info` başarılı oldu ve **gerçek**
`docker build`/`docker compose` komutları bu doğrulamada kullanıldı.

### 1. `docker compose config` — YAML geçerli, değişken enterpolasyonu doğru

```
$ cp .env.example .env && docker compose config --quiet
compose config OK
```

### 2. `docker build ./sunucu` ve `docker build ./istemci` — iki imaj da derleniyor

```
$ docker build -q -t bilet-sunucu-final ./sunucu
$ docker build -q -t bilet-istemci-final ./istemci
BOTH IMAGES BUILT OK
$ docker images
bilet-istemci-final   67.8MB
bilet-sunucu-final    228MB
```

(`python:3.12-slim` tabanlı sunucu imajı `nginx:1.30-alpine` tabanlı çok
aşamalı istemci imajından yaklaşık 3.4 kat büyük — Ünite 2'nin "imaj
boyutu" konusunun somut kanıtı: istemci imajı Node/npm/`node_modules/`'ü
hiç içermez.)

### 3. `sunucu/` — `python -m pytest -q` (Docker'sız, yerel `.venv`)

```
$ cd sunucu && python3.12 -m venv .venv && source .venv/bin/activate
$ pip install -r requirements.txt -r requirements-dev.txt
$ cp .env.example .env
$ python -m pytest -q
..........................................                              [100%]
42 passed, 2 warnings in 36.89s
$ ls bilet.db
ls: bilet.db: No such file or directory
```

(`.venv`, `.env`, testlerin ürettiği `bildirimler/` klasörü doğrulama
sonrası silinmiştir — proje kökünde kalıcı bir dosya bırakılmamıştır. Yeni
`veritabani_yolu` alanının varsayılanı `"bilet.db"` olduğu için yerel
geliştirme/test davranışı tamamen değişmeden kalır.)

### 4. `istemci/` — `npm ci && npx tsc -b && npm run build` (VITE_API_URL ile)

```
$ cd istemci && npm ci
added 29 packages
$ npx tsc -b
(çıktı yok — hatasız)
$ npm run build
✓ 107 modules transformed.
dist/index.html                   0.47 kB
dist/assets/index-*.css            5.53 kB
dist/assets/index-*.js           246.50 kB
✓ built in 345ms
$ grep -o '/api' dist/assets/*.js
/api
```

(`grep`, `VITE_API_URL=/api`'nin — `.env.production`'dan — gerçekten build
zamanında üretilen JavaScript'in içine gömüldüğünü kanıtlar; bu, Ünite 1'in
"build zamanı vs çalışma zamanı" ayrımının somut kanıtıdır. `node_modules/`,
`dist/` doğrulama sonrası silinmiştir.)

### 5. Uçtan uca `docker compose up --build` — NİHAİ (dizin hedefli hacim) ile

```
$ docker compose up --build -d
...
 Container hafta14-sunucu-1 Healthy
 Container hafta14-istemci-1 Started
$ docker exec hafta14-sunucu-1 python -m app.tohum
2 etkinlik, 7 koltuk, 2 kullanıcı eklendi.
$ docker exec hafta14-sunucu-1 ls -la /uygulama/veri/
-rw-r--r-- 1 uygulamaci uygulamaci 28672 ... bilet.db
```

`veri:/uygulama/veri` hacmi ilk bağlandığında beklendiği gibi boş, yazılabilir
bir dizin olarak başlamıştır; `bilet.db` `VERITABANI_YOLU` üzerinden
`/uygulama/veri/bilet.db`'de gerçekten oluşmuştur. nginx üzerinden gerçek
istekler test edilmiştir:

```
$ curl -sk https://localhost/api/etkinlikler
[{"baslik":"Bahar Konseri", ...}, {"baslik":"Kış Masalı", ...}]
$ curl -s -o /dev/null -w "%{http_code} -> %{redirect_url}\n" http://localhost/
301 -> https://localhost/
$ curl -sk -o /dev/null -w "%{http_code}\n" https://localhost/etkinlikler/12
200   # try_files SPA fallback, Hf.7'nin "sayfa yenilemede 404" sorunu çözülür
$ curl -sk -D - -o /dev/null https://localhost/api/etkinlikler | grep -i strict-transport
strict-transport-security: max-age=31536000   # FastAPI'nin güvenlik başlıkları nginx'ten geçiyor
```

WebSocket akışı (Python `websockets` istemcisiyle, `wss://localhost/ws/
etkinlikler/1` üzerinden): kimlik mesajı gönderildi, ardından `PATCH
/api/koltuklar/1` ve `PATCH /api/koltuklar/2` (nginx `/api/` önekini
soyarak sunucuya iletti) çağrıldı; istemci CANLI yayını aldı:

```
WS mesaji: {"tip":"koltuk_guncellendi","koltukId":2,"durum":"dolu"}
PATCH durum: 200
```

**Kalıcılık kanıtı** (brifin Ünite 3 "Şimdi Siz Deneyin" senaryosu):

```
$ docker compose down          # hacimler SİLİNMEDEN
$ docker compose up -d
$ curl -sk https://localhost/api/etkinlikler/1/koltuklar
[{"sira":1,"koltukNo":1,...,"durum":"dolu"},{"sira":1,"koltukNo":2,...,"durum":"dolu"}, ...]
```

Koltuk 1 ve 2, `docker compose down` + tekrar `up` sonrasında HÂLÂ `dolu`
görünmektedir — `veri:` hacminin `bilet.db`'yi konteyner yaşam döngüsünden
bağımsız tuttuğunun somut kanıtıdır (dizin hedefli hacimle de, dosya hedefli
hacimle vaat edilenle AYNI davranış — yalnızca Docker Engine'in İÇ
mekanizması farklı, kullanıcı deneyimi AYNI).

Doğrulama sonrası `docker compose down -v` ile TÜM konteyner/ağ/hacim
silinmiş, `hafta14-sunucu`/`hafta14-istemci` imajları da kaldırılmıştır.

### 6. CI iş akışı doğrulaması

```
$ brew install actionlint
$ actionlint .github/workflows/ci.yml
(çıktı yok — hatasız, exit 0)
```

`python -c "import yaml; yaml.safe_load(open('.github/workflows/ci.yml'))"`
ile de sözdizimi doğrulanmıştır (not: PyYAML `on:` anahtarını YAML 1.1
kuralına göre `True` boole değerine çözer — bu, GitHub Actions'ın KENDİ
şema-farkında ayrıştırıcısını etkilemez, yalnızca genel amaçlı bir YAML
kütüphanesinin bilinen bir tuhaflığıdır; `actionlint` bunu doğru işler).

## Kullanılan doğrulama kapısı

**Docker KURULU ve daemon ÇALIŞIYORDU (OrbStack başlatıldıktan sonra) — TAM
kapı kullanıldı**: `docker compose config`, `docker build ./sunucu`,
`docker build ./istemci`, `docker compose up --build` + kalıcılık testi
(nihai, dizin hedefli hacimle), sunucu `pytest -q` (yerel `.venv`,
Docker'sız), istemci `npm ci && npx tsc -b && npm run build`
(Docker'sız), `actionlint`.

## Notlar / temizlik

- Doğrulama sırasında oluşan TÜM Docker imaj/konteyner/hacim isimleri
  (`bilet-sunucu*`, `bilet-istemci*`, `hafta14-*`) doğrulama SONRASI
  silinmiştir; `docker images`/`docker volume ls` bu depoya ait KALICI bir
  iz bırakmaz.
- `.env`, `nginx/certs/`, `sunucu/.venv`, `sunucu/.env`,
  `sunucu/bildirimler/`, `istemci/node_modules/`, `istemci/dist/` doğrulama
  sonrası silinmiştir (hepsi `.gitignore`'dadır, commit edilmez).
- ₺ sembolü kullanılmamıştır; kod dosyalarındaki (Dockerfile/nginx.conf/
  docker-compose.yml/ci.yml/`.ts`) yeni yorumlar ASCII noktalamayla
  yazılmıştır.
