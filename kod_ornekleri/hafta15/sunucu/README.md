# Hafta 15 — Kod Örnekleri / Sunucu (Katmanlı Mimari: Router/Servis/Depo)

Bu klasör Hf.13'ün (Hf.14 üzerinden AYNEN taşınan) `sunucu/` klasörünün
ÜZERİNE **yeniden düzenlenerek** büyür. Bu hafta bir REFAKTÖR haftasıdır —
uygulamanın DAVRANIŞI (TEK istisna: `GET /etkinlikler` sayfalama zarfı)
değil, İÇ YAPISI değişir: Hf.8-14'ün tek `Depo` sınıfı `app/depo/` paketine
(dört varlık başına bir sınıf) bölünür; iş kuralları/transaction
sınırı/olay yayını `app/servisler/` paketine taşınır; hata yönetimi
`app/hatalar.py` (alan hataları) + `app/hata_isleyici.py` (dört merkezi
işleyici, TEK zarf biçimi) etrafında toplanır; `GET /etkinlikler` N+1'den
kurtulur ve bir sayfalama zarfı döner.

`Dockerfile`/`.dockerignore`/`requirements*.txt`/`sertifika-uret.sh`/
`sqli-demo/`/`saldiri-lab/`/`sorgular.sql`/`istekler.sh` Hf.14'ten **AYNEN**
(tek satır değişmeden) taşınır — bu hafta bunlara dokunulmaz.

## Yeni/güncellenen dosyalar (özet — tam tablo brif'te)

| Dosya/paket | Değişiklik |
|---|---|
| `app/hatalar.py` | **YENİ**: `AlanHatasi` taban sınıfı + 7 alt sınıf (404/409/403) |
| `app/depo/` | **YENİ paket**: `EtkinlikDeposu`/`KoltukDeposu`/`BiletDeposu`/`KullaniciDeposu` — Hf.8-14'ün tek `Depo`'sunun bölünmesi; hiçbiri `commit()` çağırmaz |
| `app/servisler/` | **YENİ paket**: `EtkinlikServisi`/`KoltukServisi`/`BiletServisi`/`KimlikServisi` — iş kuralı + transaction sınırı + olay yayını |
| `app/modeller.py` | GÜNCELLENDİ: `Etkinlik.koltukSayisi` eklendi, `EtkinlikSayfasi` (yeni sayfalama zarfı) |
| `app/bagimliliklar.py` | GÜNCELLENDİ: 4 `get_*_depo` + 4 `get_*_servisi` fonksiyonu eklendi |
| `app/hata_isleyici.py` | GÜNCELLENDİ: dört işleyici (doğrulama/alan hatası/HTTP/beklenmeyen), TEK zarf (`{"hata": {...}}`) |
| `app/gunluk.py` | KÜÇÜK güncelleme: `request.state.istek_id` de yazılır |
| `app/guvenlik_basliklari.py` | KÜÇÜK ek: `Cache-Control` yoksa `private, no-store` varsayılanı |
| `app/ws/mesajlar.py` | KÜÇÜK ek: `HataMesaji.kod` alanı |
| `app/rotalar/*.py` | İNCELİR: SQL/iş kuralı kalmaz, yalnız servis çağrısı + HTTP çevrimi |
| `app/main.py` | GÜNCELLENDİ: import yolları + dört `add_exception_handler` çağrısı |
| `tests/test_bilet_servisi.py` | **YENİ**: birim test, VT'siz, sahte depo nesneleriyle |
| `tests/test_n1.py` | **YENİ**: sorgu sayacıyla N+1'in çözüldüğünü (sabit 2 `SELECT`) doğrular |
| `tests/test_sayfalama.py` | **YENİ** (Hf.8'in `test_etkinlik_sayfalama`'sının yerini alır) |
| `tests/test_hata_bicimi.py` | **YENİ**: dört hata kaynağının TEK zarfa indirgendiğini doğrular |

Diğer TÜM dosyalar (`app/__init__.py`, `veritabani.py`, `guvenlik.py`,
`ayarlar.py`, `orm_modeller.py`, `hiz_siniri.py`, `govde_siniri.py`,
`bildirim.py`, `ws/yonetici.py`, `ws/rotalar.py`, `tohum.py`) Hf.14'ten
**AYNEN** taşınır.

## Brif sapması (GÜNCELLEME — üretim sırasında)

Brif "Kapsam ve hedefler"de Hf.13/14'ün TÜM test dosyalarının (biri hariç)
**tek bir satır değişmeden** geçeceğini iddia eder. Bu, `GET /etkinlikler`
zarflaması VE TEK hata sözleşmesi kararlarıyla (ikisi de brifin KENDİ
"KARAR"ları) **çelişir**: eski `{"detail": ...}` biçimini VEYA çıplak bir
liste dönüşünü doğrulayan testler bu iki karardan biriyle KESİNLİKLE
kırılır. Kodu ÇALIŞIR durumda tutmak için (brif "Brifle kodun çeliştiği
yer olursa kodu çalışır hale getir" talimatı gereği) aşağıdaki 4 test
dosyasında MİNİMAL, yalnızca gerekli assertion'ları güncelleyen değişiklik
yapılmıştır (etiketler AYNEN korunmuştur, mantık/senaryo DEĞİŞMEMİŞTİR):

- `tests/test_biletler.py`: `ikinci.json()["detail"]` → `ikinci.json()["hata"]["mesaj"]`
- `tests/test_transaction.py`: aynı değişiklik (409 gövdesi)
- `tests/test_etkinlikler.py`: liste uç noktası artık zarf (`.json()["ogeler"]`); 422 gövdesi (`.json()["hata"]["detay"]`); 409 gövdesi (`.json()["hata"]["mesaj"]`); `test_etkinlik_sayfalama` çıkarıldı (brifin kendisi bunun `test_sayfalama.py`'ye taşınmasını istiyor)
- `tests/test_guvenlik.py`: iki yerde `cevap.json()` → `cevap.json()["ogeler"]` (XSS/SQLi testleri `GET /etkinlikler`'i çıplak liste sanıyordu)

`tests/conftest.py`, `test_auth.py`, `test_yetki.py`, `test_hiz_siniri.py`,
`test_gunluk.py`, `test_basliklar.py`, `test_ws.py`, `test_bildirim.py`
gerçekten **tek bir satır değişmeden** geçer (bu dosyalar `/etkinlikler`
listesinin gövdesini hiç incelemez).

## Doğrulama

```
$ python3.12 -m venv .venv && source .venv/bin/activate
$ pip install -r requirements.txt -r requirements-dev.txt
$ cp .env.example .env
$ python -m pytest -q
....................................................                     [100%]
52 passed, 2 warnings in 40.16s
```

(52 = Hf.14'ün 42 testi − 1 taşınan (`test_etkinlik_sayfalama`) + 11 yeni
(3 `test_bilet_servisi.py` + 1 `test_n1.py` + 3 `test_sayfalama.py` + 4
`test_hata_bicimi.py`). `.venv`/`.env`/`bilet.db`/`bildirimler/` doğrulama
sonrası silinmiştir.)
