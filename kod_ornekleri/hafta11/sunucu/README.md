# Hafta 11 — Kod Örnekleri / Sunucu (Web Güvenliği I: Uygulama Katmanı Saldırıları)

> **ETİK/HUKUK UYARISI:** bu klasördeki (`saldiri-lab/`, `sqli-demo/`) TÜM
> saldırı örnekleri/betikleri YALNIZCA KENDİ yerel Bilet Sistemi'nize
> karşı, EĞİTİM amaçlı, savunmayı ÖĞRETMEK için tasarlanmıştır. Başkasına
> ait, izinsiz bir sisteme karşı bu tekniklerin denenmesi HUKUKA
> AYKIRIDIR ve bu ders KESİNLİKLE bunu ÖNERMEZ/ÖĞRETMEZ.

Bu klasör Hf.10'un `sunucu/` klasörünün ÜSTÜNE büyür. **Alan modeli
değişmez** (`Kullanici`/`Etkinlik`/`Koltuk`/`Bilet` Hf.10'daki gibi kalır);
bu hafta yalnızca birkaç SERTLEŞTİRME (hardening) eklenir: bir genel hata
işleyici, birkaç Pydantic alan kısıtı, bir sıralama beyaz listesi, bir
sayfalama üst sınırı ve Hf.10'dan beri KORUNMASIZ kalmış `GET
/biletler/{bilet_id}` rotasının sahiplik kontrolüyle (IDOR kapanışı)
kapatılması.

## Dosya / etiket tablosu

Hf.10'dan AYNEN taşınanlar (içerik ve etiket adları DEĞİŞMEDİ): `app/
__init__.py`, `app/veritabani.py`, `app/ayarlar.py`, `app/guvenlik.py`,
`app/bagimliliklar.py`, `app/orm_modeller.py`, `app/rotalar/__init__.py`,
`app/rotalar/auth.py`, `app/rotalar/koltuklar.py`, `app/tohum.py`,
`.env.example`, `tests/conftest.py`, `tests/test_auth.py`, `tests/
test_yetki.py`, `tests/test_transaction.py`, `tests/test_biletler.py`,
`tests/test_cors.py`, `tests/test_etkinlikler.py`, `sorgular.sql`,
`istekler.sh`, `requirements-dev.txt`.

| Dosya | İçerik | Etiketler |
|---|---|---|
| `requirements.txt` | DEĞİŞMEDİ — yeni paket EKLENMEDİ | `calisma_zamani_bagimliliklari` (aynen) |
| `app/hata_isleyici.py` | **YENİ**: `genel_500_isleyici` — beklenmeyen bir hata `500` durumunda ham `Traceback`/SQL metni yerine SABİT, genel bir mesaj döner (OWASP A10:2025) | `genel_hata_isleyici` |
| `app/modeller.py` | GÜNCELLENDİ: `EtkinlikOlustur.baslik` (`max_length=200`), `KullaniciKayit.sifre` (`min_length=8, max_length=72` — bcrypt'in 72 bayt sınırına bağlı), `KullaniciKayit.kullaniciAdi` (`min_length=3, max_length=50`) | `etkinlik_modelleri` (güncellendi), `kullanici_modelleri` (güncellendi) |
| `app/depo.py` | GÜNCELLENDİ: modül düzeyinde `SIRALAMA_ALANLARI` beyaz listesi; `etkinlik_listele` artık `sirala` parametresi alır, `order_by(SIRALAMA_ALANLARI[sirala])` kullanır — hiçbir ham string `order_by`'a geçirilmez | `depo_siralama_beyaz_listesi` (yeni), `depo_etkinlik_metotlari` (güncellendi) |
| `app/rotalar/etkinlikler.py` | GÜNCELLENDİ: `GET ""` artık `sirala: Literal["tarih", "baslik"]` ve `boyut: int = Query(20, le=100)` alır | `etkinlikler_router` (aynen), `etkinlik_liste` (güncellendi), diğerleri (aynen) |
| `app/rotalar/biletler.py` | GÜNCELLENDİ: `bilet_detay` artık `Depends(get_current_user)` alır; sahiplik kontrolü (`bilet.kullanici_id == giris_yapan.id` DEĞİLSE VE yönetici DEĞİLSE `403`) — **IDOR kapanışı** | `biletler_router`/`bilet_olustur`/`bilet_liste`/`bilet_iptal`/`biletlerim_router`/`biletlerim_liste` (aynen), `bilet_detay` (güncellendi) |
| `app/main.py` | GÜNCELLENDİ: `app.add_exception_handler(Exception, genel_500_isleyici)` bağlandı | `uygulama_olustur`/`tablo_olustur`/`cors_ayari`/`router_baglama` (aynen), `hata_isleyici_baglama` (yeni) |
| `tests/test_guvenlik.py` | **YENİ**: IDOR/XSS/SQLi/sertleştirme senaryolarını otomatik testler olarak sabitler | `test_idor_403`, `test_xss_payload_duz_doner`, `test_sqli_veri_sizdirmaz`, `test_boyut_siniri_422`, `test_siralama_beyaz_liste_422` |
| `sqli-demo/zayif.py` | **YENİ**, ORM DIŞI, bağımsız `sqlite3` betiği — SQL sorgusunu f-string ile (string birleştirme) oluşturur, `' OR '1'='1' --` payload'ıyla "GİRİŞ BAŞARILI" yazdırır | `zayif_sorgu_olustur`, `zayif_girisi_dogrula`, `zayif_calistir` |
| `sqli-demo/guvenli.py` | **YENİ**, AYNI yapı, `?` parametreli sorgu — AYNI payload'la "GİRİŞ BAŞARISIZ" yazdırır | `guvenli_sorgu_olustur`, `guvenli_girisi_dogrula`, `guvenli_calistir` |
| `saldiri-lab/idor.sh` | **YENİ**: müşteri bir bilet satın alır, ayrı bir saldırgan hesabı bu biletin id'siyle `GET /biletler/{id}` dener → `403` | `idor_giris_musteri1`, `idor_bilet_satin_al`, `idor_saldirgan_kayit_giris`, `idor_saldiri_denemesi` |
| `saldiri-lab/xss-payload.sh` | **YENİ**: yönetici bir XSS payload'lu etkinlik oluşturur, ham JSON cevabında payload'ın AYNEN durduğunu gösterir | `xss_giris_yonetici`, `xss_payload_etkinlik_olustur`, `xss_ham_cevap_goster` |
| `saldiri-lab/cors-bypass.sh` | **YENİ**: izinsiz bir `Origin` başlığıyla istek atar — `200` ve tam veri döner (CORS bir sunucu savunması DEĞİLDİR) | `cors_izinsiz_origin_istegi`, `cors_cevap_analizi` |
| `saldiri-lab/sqli.sh` | **YENİ**: `mekan` payload'ı, beyaz liste dışı `sirala`, aşırı `boyut` denemeleri | `sqli_mekan_payload_denemesi`, `sqli_siralama_beyaz_liste_denemesi`, `sqli_boyut_siniri_denemesi` |
| `saldiri-lab/*.ps1` | Dört betiğin PowerShell (Windows) sürümleri (`idor.ps1`, `xss-payload.ps1`, `cors-bypass.ps1`, `sqli.ps1`); aynı istekler aynı sırada | `.sh` karşılıklarıyla aynı etiketler |

Tüm etiket adları `brifler/hafta11-brif.md`'deki tabloyla BİREBİR aynıdır;
hiçbir etiket iç içe değildir. Ek Python paketi EKLENMEDİ.

## Kurulum

Python **3.12** (asgari) gerektirir:

```bash
cd kod_ornekleri/hafta11/sunucu
python3.12 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env             # SECRET_KEY'i kendi geliştirme değerinizle değiştirin
```

`.env` dosyası `.gitignore`'DADIR (ASLA commit edilmez); `.env.example`
yalnızca bir ŞABLONdur.

## Çalıştırma

```bash
cd kod_ornekleri/hafta11/sunucu
source .venv/bin/activate
uvicorn app.main:app --reload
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

Hf.10'un 29 testi + bu haftanın 5 yeni `test_guvenlik.py` testi =
**34 test**. Test veritabanı `:memory:` olduğundan proje kökünde dosya
BIRAKMAZ.

## Saldırı laboratuvarı (`saldiri-lab/`, `sqli-demo/`)

Sunucu ayrı bir terminalde çalışırken (`uvicorn app.main:app --port
8000` + `python -m app.tohum`), her betik BAĞIMSIZ çalıştırılabilir:

```bash
bash saldiri-lab/idor.sh          # saldırgan başkasının biletini 403 ile GÖREMEZ
bash saldiri-lab/xss-payload.sh   # payload API'den DEĞİŞTİRİLMEDEN döner
bash saldiri-lab/cors-bypass.sh   # curl CORS'a takılmaz (200 + tam veri)
bash saldiri-lab/sqli.sh          # SQLi/sıralama/boyut denemeleri veri sızdırmaz
```

Windows'ta (PowerShell) aynı betiklerin `.ps1` sürümleri kullanılır:

```powershell
powershell -ExecutionPolicy Bypass -File .\saldiri-lab\idor.ps1
powershell -ExecutionPolicy Bypass -File .\saldiri-lab\xss-payload.ps1
powershell -ExecutionPolicy Bypass -File .\saldiri-lab\cors-bypass.ps1
powershell -ExecutionPolicy Bypass -File .\saldiri-lab\sqli.ps1
```

`sqli-demo/` betikleri sunucudan BAĞIMSIZDIR, doğrudan çalıştırılır:

```bash
python sqli-demo/zayif.py         # "GİRİŞ BAŞARILI" (güvensiz, string birleştirme)
python sqli-demo/guvenli.py       # "GİRİŞ BAŞARISIZ" (güvenli, parametreli sorgu)
```

## Beklenen çıktılar (özet)

- Giriş yapmadan `GET /biletler/{id}`: `401`. Giriş yapıp BAŞKASININ
  biletiyle: `403`. Sahibi ya da yönetici: `200`.
- `POST /etkinlikler` başlığına bir XSS payload'u (`<img src=x
  onerror=alert(1)>`) YAZILABİLİR; `GET /etkinlikler` bu payload'ı
  HİÇBİR sunucu-taraflı kaçışlama OLMADAN, AYNEN döner (KASITLI — XSS
  savunması render katmanındadır, bkz. istemci `EtkinlikKarti.tsx`).
- `?mekan=Salon' OR '1'='1` gibi bir SQLi payload'ı `GET /etkinlikler`'e
  hiçbir satır (TÜM tablo DEĞİL) sızdırmaz.
- `?sirala=parola` (beyaz liste dışı) ve `?boyut=999999` (üst sınır aşımı)
  SQL'e hiç ULAŞMADAN `422` döner.
- Beklenmeyen bir sunucu hatası her zaman `{"detail": "Beklenmeyen bir
  hata oluştu"}` ile `500` döner — ham `Traceback`/SQL metni ASLA sızmaz.
- `python -m pytest -q` HATASIZ geçer (34 test).

## Doğrulama kanıtı (bu ortamda, 2026-09-07)

```
$ python3.12 -m venv .venv && source .venv/bin/activate
$ pip install -r requirements.txt -r requirements-dev.txt
... fastapi-0.141.1 ... pydantic-2.13.5 ... sqlalchemy-2.0.52 ...
    pyjwt-2.13.0 ... bcrypt-5.0.0 ... pydantic-settings-2.15.0 ...
    pytest-9.1.1 ... httpx-0.28.1 ...

$ python -m pytest -q
..................................
34 passed, 2 warnings in ~12s
$ ls bilet.db
ls: bilet.db: No such file or directory
```

(2 uyarı Hf.7'den DEVAM eden, framework kaynaklı `DeprecationWarning`'lerdir
— bu haftanın kodu YENİ bir uyarı EKLEMEZ.)

`sqli-demo/` betikleri:

```
$ python sqli-demo/zayif.py
GİRİŞ BAŞARILI
$ python sqli-demo/guvenli.py
GİRİŞ BAŞARISIZ
```

Sunucu arka planda başlatılıp (`uvicorn app.main:app --port 8000`) gerçek
`curl` akışıyla IDOR senaryosu doğrulanmıştır:

```
$ rm -f bilet.db && uvicorn app.main:app --port 8000 &
$ python -m app.tohum
2 etkinlik, 7 koltuk, 2 kullanıcı eklendi.

$ bash saldiri-lab/idor.sh
(1) musteri1 giriş yaptı, token alındı.
(2) musteri1 bilet satın aldı: bilet id = 1
(3) yeni bir 'saldirgan' hesabı açıldı, giriş yapıldı.
(4) saldirgan, musteri1'in bileti (id=1) üzerinde GET deniyor:
HTTP/1.1 403 Forbidden
{"detail":"Bu bilet size ait değil"}

$ bash saldiri-lab/xss-payload.sh
# GET /etkinlikler cevabında "<img src=x onerror=alert(1)>" AYNEN döner.

$ bash saldiri-lab/cors-bypass.sh
# HTTP/1.1 200 OK, tam veri döner — access-control-allow-origin başlığı
# izinsiz origin'e (kotu-site.com) EŞİT DEĞİLDİR.

$ bash saldiri-lab/sqli.sh
# (1) [] (veri sızmadı) (2) 422 (beyaz liste dışı sirala) (3) 422 (boyut>100)
```

## İstemci kapısı

`istemci/` klasörü Hf.10'un BİREBİR kopyasıdır (bkz. `../istemci/README.md`
— içeriği DE Hf.10'dan DEĞİŞMEMİŞTİR, TEK bir satır bile). Doğrulama:

```
$ cd ../istemci && npm ci && npx tsc -b && npm run build
✓ 104 modules transformed
✓ built in <1s
```

## Notlar / tasarım kararları

- `.venv/`, `__pycache__/`, `.pytest_cache/`, `bilet.db`, `.env`
  commit'lenmez (`.gitignore`).
- **IDOR kapanışı admin override İÇERİR** (`DELETE /biletler/{id}`'in
  AKSİNE): yönetici `GET /biletler` liste rotasında zaten TÜM biletleri
  okuma yetkisine sahip olduğundan, tutarlılık için `GET /biletler/{id}`'de
  de bu yetki KORUNUR — silme/iptal (`DELETE`) rotasında admin override
  HÂLÂ YOKTUR (Hf.10'un bilinçli kararı DEĞİŞMEDİ).
- **`dangerouslySetInnerHTML` karşı-örneği bu klasöre KONMAZ** (brif
  açıkça İSTEMİYOR) — yalnızca ders notu metninde kısa bir alıntı olarak
  gösterilir.
- **CORS kodu (`app/main.py` `cors_ayari`) DEĞİŞMEDİ** — bu hafta yalnızca
  "bu ayarın NEDEN doğru olduğu" güvenlik diliyle yeniden isimlendirilir;
  `saldiri-lab/cors-bypass.sh` sunucunun BUNU DEĞİŞTİRMEDEN de neden
  güvenli kaldığını (CORS bir tarayıcı politikasıdır) gösterir.
- **Genel hata işleyici FastAPI'nin KENDİ `HTTPException`/doğrulama
  işleyicilerini EZMEZ**: 401/403/404/409/422 gibi BİLİNÇLİ fırlatılan
  durumlar bu genel işleyiciden ETKİLENMEZ (Starlette, istisnanın sınıf
  hiyerarşisinde EN ÖZEL eşleşen işleyiciyi seçer) — yalnızca hiçbir
  yerde yakalanmamış, BEKLENMEYEN bir istisna `500`'e düşer (bu ortamda
  `get_depo` bağımlılığı geçici olarak bir `RuntimeError` fırlatacak
  şekilde override edilip doğrulanmıştır).
- `sqli-demo/` betikleri `app/` paketinden TAMAMEN BAĞIMSIZDIR — hiçbir
  ORM/FastAPI bağımlılığı GEREKTİRMEZ, yalnızca standart kütüphanenin
  `sqlite3` modülünü kullanır.
- `sorgular.sql` yalnızca KARŞILAŞTIRMA amaçlıdır, sunucu tarafından
  ÇALIŞTIRILMAZ (Hf.8'den DEĞİŞMEDİ).
