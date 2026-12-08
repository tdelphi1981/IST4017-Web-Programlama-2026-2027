# Hafta 12 — Kod Örnekleri / Sunucu (Üretim Güvenliği: HTTPS/TLS, Güvenlik Başlıkları, Hız Sınırlama, Gizli Yönetimi, Günlükleme)

Bu klasör Hf.11'in `sunucu/` klasörünün ÜSTÜNE büyür. **Alan modeli
değişmez** (`Kullanici`/`Etkinlik`/`Koltuk`/`Bilet` Hf.11'deki gibi kalır);
bu hafta yalnızca TAŞIMA/ÜRETİM katmanına sertleştirmeler eklenir: yerel
HTTPS (kendinden imzalı sertifika), altı güvenlik başlığı, `/auth/token`
için sabit pencereli hız sınırlama + istek gövdesi boyut sınırı, `.env`'in
genişlemesi (CORS/TLS/hız-gövde sınırı ayarları) ve yapılandırılmış (JSON)
günlükleme + istek kimliği + denetim izi.

## Dosya / etiket tablosu

Hf.11'den AYNEN taşınanlar (içerik ve etiket adları DEĞİŞMEDİ): `app/
__init__.py`, `app/veritabani.py`, `app/guvenlik.py`, `app/bagimliliklar.
py`, `app/orm_modeller.py`, `app/modeller.py`, `app/depo.py`, `app/
rotalar/__init__.py`, `app/rotalar/etkinlikler.py`, `app/rotalar/
koltuklar.py`, `app/rotalar/biletler.py`, `app/tohum.py`, `sqli-demo/
zayif.py`, `sqli-demo/guvenli.py`, `saldiri-lab/*.sh`, `sorgular.sql`,
`istekler.sh`, `tests/conftest.py`, `tests/test_auth.py`, `tests/
test_yetki.py`, `tests/test_transaction.py`, `tests/test_biletler.py`,
`tests/test_cors.py`, `tests/test_etkinlikler.py`, `tests/test_guvenlik.py`.

| Dosya | İçerik | Etiketler |
|---|---|---|
| `requirements.txt` | DEĞİŞMEDİ — yeni paket EKLENMEDİ | `calisma_zamani_bagimliliklari` (aynen) |
| `app/ayarlar.py` | GÜNCELLENDİ: `Ayarlar(BaseSettings)`'e `cors_origins`, `ssl_keyfile`, `ssl_certfile`, `govde_boyutu_limiti_bayt`, `hiz_siniri_max_deneme`, `hiz_siniri_pencere_saniye` eklendi | `ayarlar_sinifi` (güncellendi), `get_ayarlar_fonksiyonu` (aynen) |
| `app/guvenlik_basliklari.py` | **YENİ**: `GuvenlikBasliklariMiddleware` — her cevaba altı güvenlik başlığını ekler | `guvenlik_basliklari_middleware` |
| `app/hiz_siniri.py` | **YENİ**: modül düzeyinde sayaç deposu + `hiz_sinirlayici(request) -> None` (sabit pencere, `429` + `Retry-After`) | `hiz_siniri_deposu`, `hiz_sinirlayici_fonksiyonu` |
| `app/govde_siniri.py` | **YENİ**: `GovdeSiniriMiddleware` — `Content-Length`'i okuyup limiti aşan istekleri gövdeyi okumadan `413` ile reddeder | `govde_siniri_middleware` |
| `app/gunluk.py` | **YENİ**: `JSONFormatter`, `gunlukleyiciyi_kur()`, `IstekGunlukMiddleware` (istek kimliği + JSON günlükleme + güvenlik olayı işaretleme) | `json_formatter`, `gunlukleyici_kurulum`, `istek_gunluk_middleware` |
| `app/hata_isleyici.py` | GÜNCELLENDİ: `genel_500_isleyici` artık gerçek hatayı (traceback dahil) `logger.error(...)` ile SUNUCU günlüğüne yazar (istemciye dönen mesaj DEĞİŞMEDİ) — Hf.11'in `# TODO` yorumu burada tamamlandı | `genel_hata_isleyici` (güncellendi) |
| `app/rotalar/auth.py` | GÜNCELLENDİ: `POST /auth/token` artık `Depends(hiz_sinirlayici)` alır; başarısız girişte `logger.warning(..., extra={"event": "guvenlik_olayi", "tur": "basarisiz_giris"})` çağrısı eklendi | `auth_router` (aynen), `token_al` (güncellendi — Hf.11'deki `auth_token` etiketinin YERİNİ alır) |
| `app/main.py` | GÜNCELLENDİ: `cors_ayari` artık `ayarlar.cors_origins`'ten okur; middleware'ler belirli bir sırayla eklenir (aşağıda) | `uygulama_olustur`/`tablo_olustur`/`router_baglama` (aynen), `cors_ayari` (güncellendi), `guvenlik_basliklari_baglama`/`govde_siniri_baglama`/`gunluk_middleware_baglama` (yeni), `hata_isleyici_baglama` (güncellendi) |
| `sertifika-uret.sh` | **YENİ**: TEK bir `openssl req -x509 ...` komutu, YALNIZCA yerel geliştirme için | `sertifika_uretimi` |
| `sertifika-uret.ps1` | `sertifika-uret.sh`'in PowerShell (Windows) sürümü; aynı `openssl req -x509 ...` komutu (`openssl.exe` Git for Windows ile gelir) | `sertifika_uretimi` |
| `.env.example` | GÜNCELLENDİ: `CORS_ORIGINS`, `SSL_KEYFILE`, `SSL_CERTFILE`, `GOVDE_BOYUTU_LIMITI_BAYT`, `HIZ_SINIRI_MAX_DENEME`, `HIZ_SINIRI_PENCERE_SANIYE` satırları eklendi | `env_ornek` (güncellendi) |
| `tests/test_basliklar.py` | **YENİ**: altı güvenlik başlığının bir `GET /etkinlikler` cevabında VAR olduğunu doğrular | `test_guvenlik_basliklari_var` |
| `tests/test_hiz_siniri.py` | **YENİ**: 6. yanlış girişin `429`/`Retry-After` döndüğünü, limit ALTINDA kalan denemelerin NORMAL `401` döndüğünü doğrular | `test_hiz_siniri_asimi_429`, `test_hiz_siniri_limit_alti` |
| `tests/test_gunluk.py` | **YENİ**: cevapta `X-Request-Id` başlığının VAR olduğunu, log kayıtlarında şifre/kullanıcı adı METNİNİN HİÇ geçmediğini doğrular | `test_istek_id_basligi_var`, `test_log_hassas_veri_icermez` |

Tüm etiket adları `brifler/hafta12-brif.md`'deki tabloyla BİREBİR aynıdır;
hiçbir etiket iç içe değildir. Ek Python paketi EKLENMEDİ.

### Briften sapmalar / tasarım notları (açıkça belirtilir)

- **`auth.py` etiket adı**: brif tablosunda `POST /auth/token` fonksiyonunun
  etiketi `token_al` olarak GEÇER; Hf.11'deki gerçek etiket adı `auth_token`
  idi. Brif AÇIKÇA `token_al` istediği için (fonksiyonun KENDİSİ `auth_token`
  adını KORUR, yalnızca `# BEGIN`/`# END` etiketi `token_al` olarak
  YENİDEN adlandırılmıştır) bu değişiklik burada UYGULANMIŞTIR.
- **`app/hiz_siniri.py` — `hiz_siniri_deposu` test izolasyonu**: bu sözlük
  modül düzeyinde (bellekte, TEK bir pytest süreci boyunca) tutulur; brif
  `tests/conftest.py`'yi "aynen" bırakır, bu yüzden `test_hiz_siniri.py`
  KENDİ testlerinin başında `hiz_siniri_deposu.clear()` çağırarak önceki
  test dosyalarının (ör. `test_auth.py`'nin `/auth/token`'a attığı 2 gerçek
  istek) sayacı DOLDURMASINI ENGELLER — bu, conftest.py'ye DOKUNMADAN
  test izolasyonu sağlayan en KÜÇÜK müdahaledir.
- **İstemci `cevabiIsle` — "TEK bir nokta" kararı**: brif `apiGet`/
  `apiPost`/`apiPatch`/`apiDelete`'in "ORTAK hata-işleme NOKTASINA" bir
  429 dalı EKLENMESİNİ İSTER ve "TEK bir noktada, TEK bir davranışla
  SINIRLIDIR" der; bu ORTAK nokta dosyadaki paylaşılan `cevabiIsle`
  yardımcı fonksiyonudur. 429 dalı BURAYA eklenmiştir; dört sarmalayıcının
  (`apiGet` vb.) KENDİ gövdeleri TEK BİR karakter DEĞİŞMEDEN kalır (DRY —
  aynı kontrolü dört yerde TEKRARLAMAK yerine).
- **`ayarlar.py` — `cors_origins` ayrıştırması**: `pydantic-settings`,
  `list[str]` gibi "karmaşık" tipleri VARSAYILAN olarak `.env`'den JSON
  dizisi olarak OKUMAYA ÇALIŞIR (`CORS_ORIGINS=["..."]`); brif ise DÜZ,
  virgülle ayrılmış bir metin İSTER (`CORS_ORIGINS=http://localhost:5173`).
  Bu YÜZDEN alan `Annotated[list[str], NoDecode]` ile işaretlenip bir
  `field_validator(mode="before")` ile virgülden BÖLÜNÜR (pydantic-settings
  2.15'in resmi `NoDecode` özelliği; bu ortamda DOĞRULANMIŞTIR).

## Kurulum

Python **3.12** (asgari) gerektirir:

```bash
cd kod_ornekleri/hafta12/sunucu
python3.12 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env             # SECRET_KEY'i kendi geliştirme değerinizle değiştirin
```

`.env` dosyası `.gitignore`'DADIR (ASLA commit edilmez); `.env.example`
yalnızca bir ŞABLONdur.

## Yerel HTTPS sertifikası

```bash
cd kod_ornekleri/hafta12/sunucu
bash sertifika-uret.sh    # anahtar.pem + sertifika.pem üretir
```

Windows'ta (PowerShell): `powershell -ExecutionPolicy Bypass -File .\sertifika-uret.ps1`
(`openssl.exe` Git for Windows ile gelir; betik onu PATH'te ya da Git
klasöründe bulur).

Bu betik TEK bir `openssl req -x509 -newkey rsa:2048 -nodes ...` komutunu
sarar; ürettiği `anahtar.pem`/`sertifika.pem` YALNIZCA yerel geliştirme
içindir, `.gitignore`'da (`*.pem`) commit'lenmez.

## Çalıştırma

**HTTP (Hf.7'den beri alışılmış):**

```bash
uvicorn app.main:app --reload
```

**HTTPS (bu haftanın yeni çalıştırma biçimi):**

```bash
uvicorn app.main:app --ssl-keyfile anahtar.pem --ssl-certfile sertifika.pem
```

`https://localhost:8000` adresini tarayıcıda açtığınızda bir "bağlantınız
güvenli değil" UYARISI görürsünüz — bu BEKLENENDİR (sertifika güvenilen
bir CA tarafından imzalanmamıştır, şifreleme YİNE de ÇALIŞIR); `curl -k`
(sertifika doğrulamasını atlayarak) bu uyarıyı ATLAR.

Örnek veri yüklemek için (bir `yonetici` ve bir `musteri1` hesabı DAHİL):

```bash
python -m app.tohum
```

Yönetici: `yonetici` / `yonetici123`. Müşteri: `musteri1` / `musteri123`.

## Testler

```bash
python -m pytest -q
```

Hf.11'in 34 testi + bu haftanın 5 yeni testi (`test_basliklar.py` 1,
`test_hiz_siniri.py` 2, `test_gunluk.py` 2) = **39 test**. Test veritabanı
`:memory:` olduğundan proje kökünde dosya BIRAKMAZ.

## Beklenen çıktılar (özet)

- `curl -k https://localhost:8000/etkinlikler -i` cevabında ALTI güvenlik
  başlığı (`content-security-policy`, `x-content-type-options`,
  `x-frame-options`, `referrer-policy`, `permissions-policy`,
  `strict-transport-security`) VE `x-request-id` GÖRÜNÜR.
- `/auth/token`'a art arda 6 yanlış şifreyle istek atıldığında İLK 5'i
  `401`, 6.'sı `429` + `Retry-After` DÖNER.
- `1 MB`'ı AŞAN bir `POST /etkinlikler` gövdesi gövde HİÇ okunmadan `413`
  DÖNER.
- Konsola her istek İÇİN tek satırlık bir JSON günlük satırı YAZILIR;
  `401`/`403`/`429` durumları AYRICA `event: "guvenlik_olayi"` alanıyla
  işaretlenir; HİÇBİR satırda şifre/token/kullanıcı adı METNİ GEÇMEZ.
- `python -m pytest -q` HATASIZ geçer (39 test).

## Doğrulama kanıtı (bu ortamda, 2026-09-07)

```
$ python3.12 -m venv .venv && source .venv/bin/activate
$ pip install -r requirements.txt -r requirements-dev.txt
... fastapi-0.141.1 ... pydantic-2.13.5 ... sqlalchemy-2.0.52 ...
    pyjwt-2.13.0 ... bcrypt-5.0.0 ... pydantic-settings-2.15.0 ...
    pytest-9.1.1 ... httpx-0.28.1 ...

$ python -m pytest -q
.......................................                                  [100%]
39 passed, 2 warnings in ~12s
$ ls bilet.db
ls: bilet.db: No such file or directory
```

(2 uyarı Hf.7'den DEVAM eden, framework kaynaklı `DeprecationWarning`'lerdir
— bu haftanın kodu YENİ bir uyarı EKLEMEZ.)

Sertifika üretimi VE gerçek HTTPS akışı (`uvicorn` arka planda çalışırken):

```
$ bash sertifika-uret.sh
Oluşturuldu: anahtar.pem, sertifika.pem (365 gün geçerli, YALNIZCA yerel
geliştirme içindir)
$ openssl x509 -in sertifika.pem -noout -subject -dates
subject=CN=localhost
notBefore=Sep  7 11:36:35 2026 GMT
notAfter=Sep  7 11:36:35 2027 GMT

$ python -m app.tohum
2 etkinlik, 7 koltuk, 2 kullanıcı eklendi.
$ uvicorn app.main:app --host 0.0.0.0 --port 8443 --ssl-keyfile anahtar.pem --ssl-certfile sertifika.pem &

$ curl -sk https://localhost:8443/etkinlikler -i
HTTP/1.1 200 OK
content-security-policy: default-src 'self'; script-src 'self'; frame-ancestors 'none'
x-content-type-options: nosniff
x-frame-options: DENY
referrer-policy: strict-origin-when-cross-origin
permissions-policy: geolocation=(), camera=(), microphone=()
strict-transport-security: max-age=31536000
x-request-id: a6041fce-2c62-4766-abdf-69f3d46d75e2
[{"baslik":"Bahar Konseri", ...}]

$ for i in 1 2 3 4 5 6; do curl -sk -X POST https://localhost:8443/auth/token \
    -d "username=yanlis&password=yanlis" -o /dev/null -w "HTTP %{http_code}\n"; done
HTTP 401
HTTP 401
HTTP 401
HTTP 401
HTTP 401
HTTP 429      # + Retry-After: 59 başlığı

$ python3 -c "print('x'*1_000_001)" > /tmp/buyuk_govde.txt
$ curl -sk -X POST https://localhost:8443/etkinlikler \
    -H "Content-Type: application/json" --data-binary @/tmp/buyuk_govde.txt -i
HTTP/1.1 413 Request Entity Too Large

$ tail -3 (uvicorn günlüğü)
{"zaman": "2026-09-07T14:36:57", "seviye": "WARNING", "mesaj": "basarisiz giris denemesi", "event": "guvenlik_olayi", "tur": "basarisiz_giris"}
{"zaman": "2026-09-07T14:36:57", "seviye": "WARNING", "mesaj": "guvenlik olayi", "istek_id": "65f0...", "yol": "/auth/token", "metot": "POST", "durum_kodu": 401, "sure_ms": 1.34, "event": "guvenlik_olayi"}
{"zaman": "2026-09-07T14:37:03", "seviye": "WARNING", "mesaj": "guvenlik olayi", "istek_id": "1472...", "yol": "/auth/token", "metot": "POST", "durum_kodu": 429, "sure_ms": 0.8, "event": "guvenlik_olayi"}
```

`500` durumunda gerçek traceback'in SUNUCU günlüğüne yazılıp istemciye
sızmadığı, `get_depo` bağımlılığını geçici olarak bir `RuntimeError`
fırlatacak şekilde override ederek AYRICA doğrulanmıştır (bu ortamda,
konsol çıktısında `"seviye": "ERROR"` + `"hata_turu": "RuntimeError"` +
tam `iz` alanı görülmüş, istemciye dönen gövde YİNE `{"detail": "Beklenmeyen
bir hata oluştu"}` olarak KALMIŞTIR).

## İstemci kapısı

`istemci/` klasörü Hf.11'in kopyasıdır (yalnızca `src/api/istemci.ts`
güncellendi). Doğrulama:

```
$ cd ../istemci && npm ci && npx tsc -b && npm run build
✓ 104 modules transformed
✓ built in <1s
```

## Notlar / tasarım kararları

- `.venv/`, `__pycache__/`, `.pytest_cache/`, `bilet.db`, `.env`,
  `*.pem` commit'lenmez (`.gitignore`).
- **`slowapi` (PyPI, güncel sürüm `0.1.10`) VE bir `guvenlik_olaylari` VT
  tablosu BİLİNÇLİ olarak bu klasöre KONMADI** — brif bunları yalnızca
  birer `ipucu`/büyüme yönü olarak İSMEN anmayı İSTİYOR.
- Hız sınırlama bir MIDDLEWARE değil, yalnızca `/auth/token` rotasına bağlı
  bir `Depends`'tir (gerekçe: brif "Kapsam ve hedefler" bölümü).
- Middleware ekleme SIRASI (CORS → GuvenlikBasliklari → GovdeSiniri →
  İstekGunluk) ve çalışma zamanı sırasının (İstekGunluk EN DIŞTA) NEDENİ
  `app/main.py`'deki yorum satırlarında AÇIKLANMIŞTIR.
- `sqli-demo/`, `saldiri-lab/`, `sorgular.sql`, `istekler.sh` Hf.11'den
  DEĞİŞMEDEN taşınmıştır; `saldiri-lab/idor.sh` ve `xss-payload.sh` içinde
  `/auth/token`'a birer istek VARDIR — hız sınırının 60 saniyelik penceresi
  İÇİNDE `test suite` + bu betikler + manuel 429 denemesi ART ARDA
  ÇALIŞTIRILIRSA (AYNI IP'den) sayaç BİRİKEBİLİR; bu betikler TEK BAŞINA
  çalıştırıldığında (limit 5) sorun YOKTUR.
