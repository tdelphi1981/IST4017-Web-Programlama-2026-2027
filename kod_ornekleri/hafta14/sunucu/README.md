# Hafta 14 — Kod Örnekleri / Sunucu (Dağıtım: Docker)

> **Hafta 14 notu:** bu klasör Hf.13'ün `sunucu/` klasörünün BİREBİR
> kopyasıdır — `requirements*.txt`, `sertifika-uret.sh`, `tests/*` TEK bir
> satır bile değişmeden kalır (bu hafta uygulama KODU değil, kodun
> PAKETLENİP ÇALIŞTIRILMASI değişir). **Tek istisna:** `app/ayarlar.py`
> (`veritabani_yolu: str = "bilet.db"` alanı eklendi, varsayılan değişmedi)
> ve `app/veritabani.py` (`create_engine` satırı bu ayardan okur) — Docker
> Engine'de dosya hedefli bir adlandırılmış hacmin çalışmaması nedeniyle
> `bilet.db`'nin dizin hedefli bir hacme (`VERITABANI_YOLU` ortam
> değişkeniyle) taşınması gerekti; ayrıntı ve kanıt için hafta KÖKÜNDEKİ
> `../README.md`'ye bakınız. Bu haftaya ÖZGÜ diğer yeni içerik `Dockerfile`
> ve `.dockerignore`'dır (aşağıdaki tablo).

Bu klasör Hf.12'nin `sunucu/` klasörünün ÜSTÜNE büyür. **Alan modeli
değişmez** (`Kullanici`/`Etkinlik`/`Koltuk`/`Bilet` Hf.12'deki gibi kalır);
bu hafta yalnızca YENİ bir iletişim katmanı (WebSocket) ve YENİ bir çalışma
modeli (asenkron rota + arka plan görevi) eklenir: bir `BaglantiYoneticisi`
ile etkinlik başına canlı koltuk yayını, mesaj tabanlı WebSocket kimlik
doğrulaması, `PATCH /koltuklar/{id}` ve `POST /biletler` rotalarının
`async def`'e dönmesi ve `BackgroundTasks` ile bir sahte bildirim
simülasyonu.

## Hafta 14 — yeni/güncellenen dosyalar

| Dosya | İçerik | Etiketler |
|---|---|---|
| `app/ayarlar.py` | GÜNCELLENDİ: `veritabani_yolu: str = "bilet.db"` eklendi (varsayılan aynen kalır) | `ayarlar_sinifi` (güncellendi), `get_ayarlar_fonksiyonu` (aynen) |
| `app/veritabani.py` | GÜNCELLENDİ: `engine = create_engine(f"sqlite:///{get_ayarlar().veritabani_yolu}", echo=False)` | `veritabani_engine` (güncellendi), diğerleri (aynen) |
| `Dockerfile` | `python:3.12-slim` taban, root olmayan kullanıcı (WORKDIR de sahiplendirilir), bağımlılık katmanı kod kopyalamadan önce, `veri/`/`bildirimler/` (ikisi de birer DİZİN) önceden oluşturulup sahiplendirilir, `--reload`/`--ssl-*` YOK | `taban_imaj`, `root_olmayan_kullanici`, `bagimlilik_katmani`, `uygulama_kopyala`, `veri_dizinleri_hazirla`, `calistirma_komutu` |
| `.dockerignore` | `.venv/`, `__pycache__/`, `tests/`, `.env`, `*.db`, `bildirimler/`, `.git`, `sqli-demo/`, `saldiri-lab/`, `*.pem` | `dockerignore_desenleri` |

## Dosya / etiket tablosu

Hf.12'den AYNEN taşınanlar (içerik ve etiket adları DEĞİŞMEDİ): `app/
__init__.py`, `app/veritabani.py`, `app/guvenlik.py`, `app/orm_modeller.
py`, `app/modeller.py`, `app/depo.py`, `app/guvenlik_basliklari.py`, `app/
hiz_siniri.py`, `app/govde_siniri.py`, `app/gunluk.py`, `app/hata_isleyici.
py`, `app/bagimliliklar.py`, `app/rotalar/__init__.py`, `app/rotalar/
etkinlikler.py`, `app/rotalar/auth.py`, `app/tohum.py`, `sertifika-uret.
sh`, `sqli-demo/zayif.py`, `sqli-demo/guvenli.py`, `saldiri-lab/*.sh`,
`sorgular.sql`, `istekler.sh`, `tests/conftest.py`, `tests/test_auth.py`,
`tests/test_yetki.py`, `tests/test_transaction.py`, `tests/test_biletler.
py`, `tests/test_cors.py`, `tests/test_etkinlikler.py`, `tests/test_
guvenlik.py`, `tests/test_basliklar.py`, `tests/test_hiz_siniri.py`,
`tests/test_gunluk.py`.

| Dosya | İçerik | Etiketler |
|---|---|---|
| `requirements.txt` | DEĞİŞMEDİ — yeni paket EKLENMEDİ (`websockets` `uvicorn[standard]` extra'sıyla ZATEN gelir) | `calisma_zamani_bagimliliklari` (aynen) |
| `app/ayarlar.py` | GÜNCELLENDİ: `Ayarlar(BaseSettings)`'e `bildirim_klasoru: str = "bildirimler"` eklendi | `ayarlar_sinifi` (güncellendi), `get_ayarlar_fonksiyonu` (aynen) |
| `app/ws/__init__.py` | **YENİ**: boş paket işaretleyici | — |
| `app/ws/mesajlar.py` | **YENİ**: `KimlikMesaji`, `KoltukGuncellendiMesaji`, `HataMesaji` (`KamelModel`'den türer) | `kimlik_mesaji_modeli`, `koltuk_guncellendi_mesaji_modeli`, `hata_mesaji_modeli` |
| `app/ws/yonetici.py` | **YENİ**: `BaglantiYoneticisi` sınıfı (etkinlik başına aktif bağlantı kümeleri + `yayinla`) ve modül düzeyinde `yonetici` singleton'ı | `baglanti_yoneticisi_sinifi`, `baglanti_yoneticisi_ornek` |
| `app/ws/rotalar.py` | **YENİ**: `ws_router`, `/ws/etkinlikler/{etkinlik_id}` uç noktası, mesaj tabanlı kimlik doğrulama (geçersizse `close(code=4401)`) | `websocket_router`, `websocket_endpoint`, `websocket_kimlik_dogrulama` |
| `app/bildirim.py` | **YENİ**: `bildirim_gonder` — `asyncio.sleep(2)` ile gecikme simülasyonu, `bildirimler/bilet-{id}.txt` dosyasına yazar (gerçek e-posta sağlayıcısı YOK) | `sahte_bildirim_gonderici` |
| `app/rotalar/koltuklar.py` | GÜNCELLENDİ: `koltuk_durum_guncelle` `def`'ten `async def`'e döner; `Depo.koltuk_guncelle(...)` (commit içerir) BAŞARIYLA döndükten SONRA `await yonetici.yayinla(...)` çağrılır | `koltuklar_router`/`koltuk_liste`/`koltuk_detay`/`koltuk_olustur`/`koltuk_sil` (aynen), `koltuk_durum_guncelle` (güncellendi) |
| `app/rotalar/biletler.py` | GÜNCELLENDİ: `bilet_olustur` `def`'ten `async def`'e döner, bir `background_tasks: BackgroundTasks` parametresi alır; `Depo.bilet_ekle(...)` BAŞARIYLA döndükten SONRA hem `background_tasks.add_task(bildirim_gonder, ...)` hem `await yonetici.yayinla(...)` çağrılır | `biletler_router`/`biletlerim_router`/`bilet_liste`/`biletlerim_liste`/`bilet_detay`/`bilet_iptal` (aynen), `bilet_olustur` (güncellendi) |
| `app/main.py` | GÜNCELLENDİ: `app.include_router(ws_router)` eklendi; middleware yığını DEĞİŞMEDİ | `uygulama_olustur`/`router_baglama` (aynen), `websocket_router_baglama` (yeni), diğerleri (aynen) |
| `.env.example` | GÜNCELLENDİ: `BILDIRIM_KLASORU=bildirimler` satırı eklendi | `env_ornek` (güncellendi) |
| `.gitignore` | GÜNCELLENDİ: `bildirimler/` satırı eklendi | — |
| `tests/test_ws.py` | **YENİ**: `websocket_connect` ile bağlanıp kimlik doğrulayan ve `PATCH /koltuklar/{id}` sonrası yayını doğrulayan test; geçersiz token ile bağlantının `4401` kapandığını doğrulayan test | `test_koltuk_guncelleme_yayinlanir`, `test_gecersiz_token_baglanti_red` |
| `tests/test_bildirim.py` | **YENİ**: `POST /biletler`'in tetiklediği arka plan bildirim görevinin (izole `tmp_path` klasöründe) beklenen dosyayı ürettiğini doğrular | `test_bilet_olusturma_arka_plan_bildirim` |

Tüm etiket adları `brifler/hafta13-brif.md`'deki tabloyla BİREBİR aynıdır;
hiçbir etiket iç içe değildir. Ek Python paketi EKLENMEDİ.

### Briften sapmalar / tasarım notları (açıkça belirtilir)

- **`KoltukPlani.tsx` etiket adı** (istemci tarafı, aşağıda tekrar
  belirtilir): brif tablosunda `koltuk_plani_props` olarak GEÇER; Hf.12'deki
  gerçek etiket adı `props_koltuk_plani` idi. Brif AÇIKÇA `koltuk_plani_
  props` istediği için etiket bu adla YENİDEN adlandırılmıştır.
- **`app/ws/rotalar.py` — kimlik doğrulamanın ayrı bir fonksiyona
  ÇIKARILMASI**: brif tablosu `websocket_endpoint` ve `websocket_kimlik_
  dogrulama`'yı İKİ AYRI etiket olarak İSTER; "bir etiket sınırı bir
  fonksiyon gövdesinin ortasından geçmez" kuralına UYMAK için kimlik
  doğrulama mantığı `_kimlik_dogrulamasini_bekle` adında AYRI, TAM olarak
  o etiketin İÇİNE sığan bir yardımcı fonksiyona ÇIKARILMIŞTIR; `websocket_
  endpoint` uç nokta fonksiyonu bu yardımcıyı ÇAĞIRIR. Aynı gerekçeyle
  istemci tarafında `KoltukPlani.tsx`'in canlı birleşim mantığı
  `useCanliKoltukListesi` adında ayrı bir hook'a çıkarılmıştır (`koltuk_
  plani_canli_birlesim` etiketi bu hook'u, `koltuk_plani_render` etiketi
  ise `KoltukPlani` bileşeninin kendisini sarar).
- **`test_esz_zamanli_rezervasyon_threading` (Hf.12'den AYNEN)**: bu OPSİYONEL
  test gerçek iş parçacıklarıyla eşzamanlılık sınar; `bilet_olustur`
  artık `async def` olduğundan iki eşzamanlı istek TestClient'ın tek
  event loop'unda sıralanır — bu, testi DAHA az flaky yapar (bu ortamda
  10+ ardışık tam koşuda hiç başarısız OLMADI).
- **Arka plan bildirim görevinin test SÜRESİNE etkisi**: `POST /biletler`
  çağıran HERHANGİ bir test (bu haftanın YENİ testleri dahil, Hf.12'den
  AYNEN gelen `test_biletler.py`/`test_transaction.py`/`test_yetki.py`
  içindekiler de DAHİL), `TestClient`'ın `BackgroundTasks`'ı senkron
  çalıştırması NEDENİYLE gerçek bir 2 saniyelik `asyncio.sleep`i BEKLER —
  bu YÜZDEN tüm test takımının süresi Hf.12'ye göre belirgin biçimde
  UZAR (bu ortamda ~12sn'den ~37sn'ye). Bu davranış brifin kendi
  `test_bilet_olusturma_arka_plan_bildirim` testinde AÇIKÇA öngörülmüştür
  (`TestClient`'ın `BackgroundTasks`'ı senkron çalıştırdığı doğrulanır);
  `conftest.py` brifçe "aynen" bırakıldığı için bu paylaşılan gecikme
  TÜM `POST /biletler` çağıran testlere YANSIR — bu, `conftest.py`'ye
  dokunmadan kabul edilen bir yan etkidir. Varsayılan `BILDIRIM_KLASORU`
  ile çalışan testler (yalnızca `test_bildirim.py` KENDİ testini `tmp_path`
  ile izole eder) gerçek proje kökünde bir `bildirimler/` klasörü
  ÜRETİR; bu klasör `.gitignore`'dadır ve doğrulama sonrası elle silinmiştir.

## Kurulum

Python **3.12** (asgari) gerektirir:

```bash
cd kod_ornekleri/hafta13/sunucu
python3.12 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env             # SECRET_KEY'i kendi geliştirme değerinizle değiştirin
```

`.env` dosyası `.gitignore`'DADIR (ASLA commit edilmez); `.env.example`
yalnızca bir ŞABLONdur.

## Yerel HTTPS sertifikası (Hf.12'den DEĞİŞMEDEN)

```bash
cd kod_ornekleri/hafta13/sunucu
bash sertifika-uret.sh    # anahtar.pem + sertifika.pem üretir
```

Windows'ta (PowerShell): `powershell -ExecutionPolicy Bypass -File .\sertifika-uret.ps1`
(`openssl.exe` Git for Windows ile gelir; betik onu PATH'te ya da Git
klasöründe bulur).

## Çalıştırma

```bash
uvicorn app.main:app --reload
# ya da HTTPS ile (wss:// istemek isteyen bir tarayıcı için):
uvicorn app.main:app --ssl-keyfile anahtar.pem --ssl-certfile sertifika.pem
```

Örnek veri yüklemek için (bir `yonetici` ve bir `musteri1` hesabı DAHİL):

```bash
python -m app.tohum
```

Yönetici: `yonetici` / `yonetici123`. Müşteri: `musteri1` / `musteri123`.

## Testler

```bash
python -m pytest -q
```

Hf.12'nin 39 testi + bu haftanın 3 yeni testi (`test_ws.py` 2, `test_
bildirim.py` 1) = **42 test**. Test veritabanı `:memory:` olduğundan proje
kökünde `bilet.db` dosyası BIRAKMAZ; `bildirimler/` klasörü (yalnızca
Hf.12'den AYNEN gelen ve `bildirim_klasoru`'nü İZOLE ETMEYEN testlerin
gerçek `POST /biletler` çağrılarından) OLUŞUR ama `.gitignore`'dadır.

## Beklenen çıktılar (özet)

- `ws://localhost:8000/ws/etkinlikler/{id}`'e bağlanıp `{"tip": "kimlik",
  "token": "..."}` gönderen bir istemci, AYNI etkinliğe bir `PATCH /
  koltuklar/{id}` ya da `POST /biletler` isteği geldiğinde `{"tip":
  "koltuk_guncellendi", "koltukId": ..., "durum": "dolu"}` mesajını CANLI
  alır.
- Geçersiz bir token ile gönderilen kimlik mesajı bağlantıyı `4401`
  kapanış koduyla KAPATIR.
- `curl -w '\nSüre: %{time_total}s\n' -X POST .../biletler ...` cevap
  SÜRESİ arka plandaki 2 saniyelik bildirim simülasyonundan HİÇ
  ETKİLENMEZ (cevap milisaniyeler içinde döner); `bildirimler/bilet-N.txt`
  dosyası birkaç saniye SONRA oluşur.
- `python -m pytest -q` HATASIZ geçer (42 test).
- `npm ci && npx tsc -b && npm run build` (istemci) HATASIZ geçer.

## Doğrulama kanıtı (bu ortamda, 2026-09-07)

```
$ python3.12 -m venv .venv && source .venv/bin/activate
$ pip install -r requirements.txt -r requirements-dev.txt
... fastapi-0.141.1 ... pydantic-2.13.5 ... sqlalchemy-2.0.52 ...
    pyjwt-2.13.0 ... bcrypt-5.0.0 ... pydantic-settings-2.15.0 ...
    pytest-9.1.1 ... httpx-0.28.1 ... websockets-17.1 (uvicorn[standard] ile)

$ python -m pytest -q
..........................................                              [100%]
42 passed, 58 warnings in ~37s
$ ls bilet.db
ls: bilet.db: No such file or directory
```

(Uyarılar Hf.7'den DEVAM eden, framework kaynaklı `DeprecationWarning`/
`InsecureKeyLengthWarning`'lerdir — bu haftanın kodu YENİ bir uyarı türü
EKLEMEZ. 42 testlik bu takım ARDIŞIK 3 tam koşuda de HİÇ flaky
davranmamıştır.)

Gerçek bir `uvicorn` süreciyle, `websockets` kütüphanesi (Python
istemcisi) + `httpx` kullanılarak uçtan uca WebSocket akışı:

```
$ python -m app.tohum
2 etkinlik, 7 koltuk, 2 kullanıcı eklendi.
$ uvicorn app.main:app --port 8001 &

$ python - <<'PY'    # httpx ile token al, websockets ile bağlan (ad hoc doğrulama betiği)
... (httpx.Client ile /auth/token + websockets.connect ile /ws/etkinlikler/1) ...
PY
PATCH edilecek koltuk id: 1 baslangic durum: bos
Kimlik mesajı gönderildi, bağlantı açık.
PATCH durum kodu: 200 {'sira': 1, 'koltukNo': 1, 'id': 1, 'etkinlikId': 1, 'durum': 'dolu'}
WS'den alınan yayın mesajı: {"tip":"koltuk_guncellendi","koltukId":1,"durum":"dolu"}
```

Geçersiz token ile bağlantı reddi:

```
$ python -c "... websockets.connect(...); ws.send(kimlik-mesaji-gecersiz-token); ws.recv() ..."
Bağlantı kapandı, kod: 4401
```

Arka plan bildirim görevinin gerçek zamanlaması (`curl` ile):

```
$ curl -s -w '\nSure: %{time_total}s\n' -X POST http://127.0.0.1:8001/biletler \
    -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
    -d '{"koltukId": 3}'
{"koltukId":3,"id":2,"kullaniciId":2,"satinAlmaZamani":"...","durum":"olusturuldu"}
Sure: 0.007206s
$ ls bildirimler/    # istekten HEMEN sonra
(klasor henuz yok)
$ sleep 2 && cat bildirimler/bilet-2.txt
Bilet #2 için bildirim gönderildi: musteri1 bir bilet satın aldı
```

## İstemci kapısı

`istemci/` klasörü Hf.12'nin kopyasıdır (üzerine `tipler.ts`, `api/ws.ts`,
`hooks/useWebSocket.ts`, `bilesenler/BaglantiDurumu.tsx`, `bilesenler/
KoltukPlani.tsx`, `sayfalar/EtkinlikDetaySayfasi.tsx` eklendi/güncellendi).
Doğrulama:

```
$ cd ../istemci && npm ci && npx tsc -b && npm run build
✓ 107 modules transformed
✓ built in <1s
```

## Notlar / tasarım kararları

- `.venv/`, `__pycache__/`, `.pytest_cache/`, `bilet.db`, `.env`, `*.pem`,
  `bildirimler/` commit'lenmez (`.gitignore`).
- WebSocket kimlik doğrulaması bağlantı SONRASI bir uygulama-katmanı
  mesajıyla yapılır (`?token=` sorgu parametresi DEĞİL) — token hiçbir
  günlüğe (`IstekGunlukMiddleware` dahil) DÜŞMEZ.
- `yonetici.yayinla(...)` çağrısı HER ZAMAN `Depo` metodunun (commit
  içeren) BAŞARIYLA dönmesinden SONRA yapılır — istemciler yalnızca
  GERÇEKTEN olmuş olayları görür.
- `async SQLAlchemy` KAPSAM DIŞIDIR; `async def`'e dönen iki rota
  (`koltuk_durum_guncelle`, `bilet_olustur`) İÇİNDE hâlâ senkron `Depo`/
  `Session` çağrıları vardır — SQLite'ın yerel bir dosya olması ve tek bir
  sorgunun çok kısa sürmesi nedeniyle pratikte kabul edilebilir bir
  basitleştirmedir (ders notu Ünite 4).
- `BaglantiYoneticisi` TEK bir süreç içinde bellekte çalışır; birden fazla
  konteynerle yatay ölçeklenme (Hf.14) bu dersin kapsamı DIŞINDADIR.
- Celery/RQ/ARQ kod örneklerine KONMAMIŞTIR; yalnızca ders notunda isim
  olarak anılır (brif kararı).
- Middleware ekleme SIRASI (CORS → GuvenlikBasliklari → GovdeSiniri →
  İstekGunluk) Hf.12'den DEĞİŞMEDEN kalır; WebSocket router'ı da AYNI
  middleware zincirinden geçer.
