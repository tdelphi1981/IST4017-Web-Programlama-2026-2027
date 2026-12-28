# Hafta 15 — Kod Örnekleri (Bütünleştirme: Katmanlı Mimari ve Sağlamlaştırma)

Bu klasör Hf.13'ün (Hf.14'ün Docker/compose/nginx/CI'ıyla AYNEN paketlenen)
`sunucu/`/`istemci/` klasörlerinin ÜZERİNE **yeniden düzenlenerek** büyür.
Bu hafta bir REFAKTÖR haftasıdır: **TEK davranış değişikliği** `GET
/etkinlikler`'in artık bir sayfalama zarfı (`{ogeler, toplam, sayfa,
boyut, sonrakiSayfa}`) döndürmesidir; geri kalan HER ŞEY (Docker/
compose/nginx/CI, diğer TÜM uç noktaların HTTP davranışı) Hf.14'ten
DEĞİŞMEDEN kalır.

Sunucu tarafı: `app/depo/` (dört varlık başına bir depo sınıfı, YALNIZ
sorgu), `app/servisler/` (iş kuralı + transaction sınırı + olay yayını),
`app/hatalar.py` + `app/hata_isleyici.py` (dört hata kaynağı → TEK zarf),
`app/rotalar/*.py` (yalnız HTTP↔servis köprüsü). İstemci tarafı: `src/
ortak/` (gerçekten paylaşılan) + `src/ozellikler/{etkinlikler,koltuklar,
biletler,oturum}/` (özellik tabanlı klasörleme, her biri bir `index.ts`
barrel'ı), `@` içe aktarma takma adı, `HataSiniri` (error boundary).

## Klasör yapısı

```
hafta15/
├── sunucu/                    router/servis/depo üç katmanı (bkz. sunucu/README.md)
├── istemci/                   özellik tabanlı klasörleme (bkz. istemci/README.md)
├── nginx/sertifika-uret.sh    Hf.14'ten AYNEN
├── nginx/sertifika-uret.ps1   aynı betiğin PowerShell (Windows) sürümü
├── docker-compose.yml         Hf.14'ten AYNEN
├── .env.example                Hf.14'ten AYNEN
└── .github/workflows/ci.yml   Hf.14'ten AYNEN
```

## Kurulum ve tek komutla ayağa kaldırma

```bash
cd kod_ornekleri/hafta15
cp .env.example .env
bash nginx/sertifika-uret.sh
docker compose up --build -d
# ... test ...
docker compose down -v
```

Windows'ta (PowerShell) `cp` yerine `Copy-Item .env.example .env`, betik
yerine `powershell -ExecutionPolicy Bypass -File .\nginx\sertifika-uret.ps1`
kullanılır; `docker compose` komutları aynıdır.

## Dosya/etiket tablosu

Tam tablo `brifler/hafta15-brif.md` "Kod örnekleri planı"nda ve alt
klasörlerin kendi `README.md`'lerinde. Bu hafta üretilen/güncellenen
dosyaların TAMAMI (Hf.14'ten aynen taşınanlar HARİÇ):

**Sunucu (Python, `# BEGIN`/`# END`):**
`app/hatalar.py` (yeni), `app/depo/{__init__,etkinlik_depo,koltuk_depo,
bilet_depo,kullanici_depo}.py` (yeni paket), `app/servisler/{__init__,
etkinlik_servisi,koltuk_servisi,bilet_servisi,kimlik_servisi}.py` (yeni
paket), `app/modeller.py` (güncellenir — `koltukSayisi`, `EtkinlikSayfasi`),
`app/bagimliliklar.py` (güncellenir — depo/servis bağımlılık zincirleri),
`app/hata_isleyici.py` (güncellenir — dört işleyici), `app/gunluk.py`
(küçük güncelleme), `app/guvenlik_basliklari.py` (küçük ek — Cache-Control
varsayılanı), `app/ws/mesajlar.py` (küçük ek — `HataMesaji.kod`), `app/
rotalar/{etkinlikler,koltuklar,biletler,auth}.py` (incelir — yalnız servis
çağrısı), `app/main.py` (güncellenir — import yolları + 4 exception
handler), `tests/{test_bilet_servisi,test_n1,test_sayfalama,
test_hata_bicimi}.py` (yeni), `tests/{test_biletler,test_etkinlikler,
test_guvenlik,test_transaction}.py` (brif sapması nedeniyle minimal
güncelleme — aşağıya bakınız).

Etiketler (sunucu, alfabetik): `alan_hatasi_isleyici`,
`alan_hatasi_taban_sinifi`, `auth_kayit`, `bilet_depo_metotlari`,
`bilet_depo_sinifi`, `bilet_servisi_iptal_et`, `bilet_servisi_olustur`,
`bilet_servisi_sinifi`, `bulunamadi_hatalari`, `catisma_hatalari`,
`depo_bagimliliklari`, `depo_paketi_disa_aktarim`, `dogrulama_hatasi_
isleyici`, `etkinlik_depo_crud`, `etkinlik_depo_listele_sayfali`,
`etkinlik_depo_sinifi`, `etkinlik_sayfasi_modeli`, `etkinlik_servisi_
listele`, `etkinlik_servisi_sil`, `etkinlik_servisi_sinifi`, `genel_hata_
isleyici`, `hata_govdesi_olustur`, `hata_isleyicileri_baglama`, `hata_
mesaji_modeli` (güncellenir), `http_hatasi_isleyici`, `istek_gunluk_
middleware` (güncellenir), `kimlik_servisi_giris`, `kimlik_servisi_kayit`,
`kimlik_servisi_sinifi`, `koltuk_depo_metotlari`, `koltuk_depo_sinifi`,
`koltuk_servisi_durum_guncelle`, `koltuk_servisi_sinifi`, `kullanici_
depo_metotlari`, `kullanici_depo_sinifi`, `servis_bagimliliklari`,
`sorgu_sayaci_fixture`, `test_404_hata_zarfi`, `test_409_hata_zarfi`,
`test_422_hata_zarfi`, `test_bilet_olustur_basarili`, `test_istek_id_
tutarliligi`, `test_koltuk_bulunamadi_hatasi`, `test_koltuk_dolu_hatasi`,
`test_n1_sabit_sorgu_sayisi`, `test_sayfalama_boyut`, `test_sayfalama_
zarfi`, `test_sonraki_sayfa`, `yetkisiz_islem_hatasi`, ve TÜM aynen kalan
etiketler (`etkinlikler_router`, `koltuklar_router`, `biletler_router`
vb. — bkz. `sunucu/README.md`).

**İstemci (TSX/TS, `// BEGIN`/`// END`):** `sayfa_tipi`, `hata_govdesi_
tipi`, `tip_liste_generic` (`ortak/tipler.ts`); `api_hata_sinifi`
(güncellenir), `api_get/post/patch/delete`, `api_taban_url` (`ortak/api/
istemci.ts`); `veri_onbellegi` (yeni), `use_veri_hook` (güncellenir);
`hata_siniri_bilesen` (yeni); `duzen_bilesen`; `etkinlikler_barrel`,
`koltuklar_barrel`, `biletler_barrel`, `oturum_barrel`; `oturum_sonlandi_
olay_dinleyici` (yeni); `app_router` (güncellenir — `HataSiniri`+`@`);
`vite_alias_yapilandirmasi`, `tsconfig_paths_yapilandirmasi` (yeni); + tüm
taşınan bileşen/hook/tip etiketleri (aynı isimler, bkz. `istemci/
README.md`).

**Nginx eki:** `spa_statik_servis` (aynı etiket, küçük ek — bkz. aşağıdaki
GÜNCELLEME notu), `statik_varlik_onbellek` (yeni).

## Brif sapmaları (GÜNCELLEME — üretim sırasında)

Bunların TAMAMI ilgili dosyalarda/konumlarda ayrıca not edilmiştir; burada
toplu özeti:

1. **"Hf.13/14'ün TÜM testleri (bir dosya hariç) tek satır değişmeden
   geçer" iddiası fiilen imkânsız.** `GET /etkinlikler` zarflaması VE TEK
   hata sözleşmesi kararları (brifin KENDİ kararları) `/etkinlikler`
   listesinin gövdesini inceleyen VEYA eski `{"detail": ...}` biçimini
   okuyan testleri KAÇINILMAZ olarak kırar. Etkilenen 4 dosyada (`test_
   biletler.py`, `test_transaction.py`, `test_etkinlikler.py`, `test_
   guvenlik.py`) yalnızca kırılan assertion satırları güncellenmiştir
   (senaryo/etiket AYNEN); ayrıntı `sunucu/README.md`'de. `docker
   compose` gate'in "Ek kapı" bölümünde istenen `git diff`/klasör
   karşılaştırması bu raporun "Doğrulama" bölümünde yer alır.
2. **`nginx/nginx.conf` diye bir dosya Hf.14'te YOKTUR** — nginx yapılandırması
   fiilen `istemci/nginx.conf`'ta yaşar (Dockerfile'ın `COPY nginx.conf
   /etc/nginx/conf.d/default.conf` satırı buraya işaret eder,
   `docker-compose.yml`/Dockerfile brifçe DOKUNULMAZ olduğu için
   taşınamaz). Cache-Control eki bu YÜZDEN `istemci/nginx.conf`'a
   uygulanmıştır (Ünite 4'ün "Hf.14'ün nginx.conf'u" ifadesiyle zaten
   TUTARLI — brifin yalnızca dosya YOLU ifadesi hafıza hatasıdır).
3. **`tsconfig.json`'da değil `tsconfig.app.json`'da `paths`.** Proje TS
   project references kullanır; kökteki `tsconfig.json`'ın `compilerOptions`'ı
   yoktur, yalnızca `references` içerir — `paths` fiilen derlemeyi yapan
   `tsconfig.app.json`'a eklenmiştir.
4. **TypeScript 7.0.2 `baseUrl`'i kaldırmıştır (`TS5102`).** `paths`
   `"./src/*"` gibi projeye göre (relative) yazılmıştır, ayrı bir
   `baseUrl` alanı YOKTUR.
5. **`vite.config.ts`'de `path.resolve(__dirname, ...)` yerine
   `fileURLToPath(new URL('./src', import.meta.url))`.** Proje `"type":
   "module"` olduğu için `__dirname` doğrudan MEVCUT değildir.
6. **`YoneticiPaneli.tsx` da güncellenmek ZORUNDA kaldı** — brif yalnız
   `EtkinliklerSayfasi.tsx`'in `.ogeler` okumasını gerektirdiğini
   söylüyordu, ama `YoneticiPaneli.tsx` da `etkinlikleriGetir`'i çağırıyor;
   dönüş tipi `Sayfa<Etkinlik>` olduğu için bu sayfa da `.ogeler`'i
   okuyacak biçimde güncellenmiştir (`etkinlikleriGetir`'e üçüncü/opsiyonel
   bir `boyut` parametresi de eklenmiştir, "daha fazla yükle" düğmesi
   İÇİN).
7. **`koltuklar/index.ts` barrel'ı brifin "uygulama görevi"nde tarif
   edilenden (yalnız 4 isim) DAHA GENİŞTİR** — `EtkinlikDetaySayfasi.tsx`
   ayrıca `koltuklariGetir`/`koltukGuncelle`/`Koltuk`/`KoltukDurumu`/
   `GeriSayim`'e ihtiyaç duyar; dosyada BİRİNCİ (brifle BİREBİR örtüşen)
   ihracat bloğu `koltuklar_barrel` etiketiyle ayrı tutulmuş, geri kalanı
   etiketlenmemiş bir "genişletilmiş yüzey" olarak eklenmiştir.

`brifler/hafta15-brif.md`'nin ilgili paragraflarına da birer "GÜNCELLEME
(üretim sırasında)" notu eklenmiştir.

## Doğrulama kanıtı (bu ortamda, 2026-09-07)

### 1. Sunucu — `python -m pytest -q`

```
$ python3.12 -m venv .venv && source .venv/bin/activate
$ pip install -r requirements.txt -r requirements-dev.txt
$ cp .env.example .env
$ python -m pytest -q
....................................................                     [100%]
52 passed, 2 warnings in 40.16s
```

(`.venv`/`.env`/`bilet.db`/`bildirimler/` doğrulama sonrası silinmiştir.)

### 2. "Ek kapı" — `tests/` klasör karşılaştırması (Hf.14 → Hf.15)

```
$ diff <(ls hafta14/sunucu/tests) <(ls hafta15/sunucu/tests)
4a5
> test_bilet_servisi.py
9a11
> test_hata_bicimi.py
10a13,14
> test_n1.py
> test_sayfalama.py

$ for f in hafta15/sunucu/tests/*.py; do
    b=$(basename "$f")
    [ -f "hafta14/sunucu/tests/$b" ] && diff -q "hafta14/sunucu/tests/$b" "$f"
  done
Files hafta14/sunucu/tests/test_biletler.py and hafta15/sunucu/tests/test_biletler.py differ
Files hafta14/sunucu/tests/test_etkinlikler.py and hafta15/sunucu/tests/test_etkinlikler.py differ
Files hafta14/sunucu/tests/test_guvenlik.py and hafta15/sunucu/tests/test_guvenlik.py differ
Files hafta14/sunucu/tests/test_transaction.py and hafta15/sunucu/tests/test_transaction.py differ
```

4 dosya farklıdır (yukarıdaki "Brif sapmaları" §1'de gerekçelendirilmiştir,
`sunucu/README.md`'de satır satır diff vardır); `conftest.py`, `test_auth.
py`, `test_yetki.py`, `test_hiz_siniri.py`, `test_gunluk.py`, `test_
basliklar.py`, `test_ws.py`, `test_bildirim.py` **tek bir satır
değişmeden** aynıdır.

### 3. İstemci — `npm ci && npx tsc -b && npm run build`

```
$ npm ci
added 29 packages
$ npx tsc -b
(çıktı yok — hatasız)
$ npm run build
✓ 112 modules transformed.
dist/index.html                   0.47 kB │ gzip:  0.31 kB
dist/assets/index-*.css            5.53 kB │ gzip:  1.34 kB
dist/assets/index-*.js           247.94 kB │ gzip: 78.77 kB
✓ built in 367ms
```

(`node_modules/`, `dist/` doğrulama sonrası silinmiştir.)

### 4. Docker/compose — `docker compose config` + `up --build` + kapılar

```
$ cp .env.example .env && bash nginx/sertifika-uret.sh
$ docker compose config --quiet
CONFIG OK
$ docker compose up --build -d
 Container hafta15-sunucu-1 Healthy
 Container hafta15-istemci-1 Started
```

`GET /api/etkinlikler` — sayfalama zarfı BİREBİR beklenen biçimde:

```
$ curl -sk https://localhost/api/etkinlikler
{"ogeler":[],"toplam":0,"sayfa":1,"boyut":20,"sonrakiSayfa":false}
```

`404` hata zarfı (`hata.kod`/`hata.mesaj`/`hata.istekId`):

```
$ curl -sk https://localhost/api/etkinlikler/999999
{"hata":{"kod":"etkinlik_bulunamadi","mesaj":"Etkinlik bulunamadı","detay":null,"istekId":"60a74b60-9cbc-4667-bf04-6fb70f68bbcf"}}
```

Sunucu günlüğündeki `istek_id` aynı değeri taşır (`docker logs`):

```
{"...","istek_id":"60a74b60-9cbc-4667-bf04-6fb70f68bbcf","yol":"/etkinlikler/999999","durum_kodu":404,...}
```

Statik varlık/`index.html` önbellek başlıkları (Ünite 4):

```
$ curl -sk -I https://localhost/assets/index-*.js | grep -i cache-control
Cache-Control: public, max-age=31536000, immutable
$ curl -sk -I https://localhost/ | grep -i cache-control
Cache-Control: no-cache
```

Kayıt/giriş akışı (`201`):

```
$ curl -sk -X POST https://localhost/api/auth/kayit -H "Content-Type: application/json" \
  -d '{"kullaniciAdi":"testuser","eposta":"t@t.com","sifre":"sifresifre"}'
{"id":1,"kullaniciAdi":"testuser","eposta":"t@t.com","rol":"musteri","olusturmaZamani":"..."}
```

```
$ docker compose down -v
```

(Doğrulama sonrası `.env`, `nginx/certs/`, tüm konteyner/ağ/hacim/imaj
silinmiştir.)

## Kullanılan doğrulama kapısı

Docker KURULU ve daemon ÇALIŞIYORDU — TAM kapı kullanıldı: sunucu `pytest
-q` (yerel `.venv`), istemci `npm ci && npx tsc -b && npm run
build`, `docker compose config`/`up --build -d` + gerçek `curl` istekleri
(sayfalama zarfı, hata zarfı, önbellek başlıkları, kayıt akışı) + `docker
compose down -v`.

## Notlar / temizlik

- `.venv`, `.env`, `bilet.db`, `bildirimler/`, `node_modules/`, `dist/`,
  `nginx/certs/` doğrulama sonrası silinmiştir (hepsi `.gitignore`'dadır).
- Doğrulama sırasında oluşan TÜM Docker imaj/konteyner/hacim/ağ isimleri
  (`hafta15-*`) doğrulama SONRASI (`docker compose down -v`) silinmiştir.
- Yeni yazılan kodda Unicode noktalama (em dash, tırnak, ok) kullanılmamış,
  ASCII tercih edilmiştir; Hf.14'ten AYNEN taşınan (dokunulmayan) dosyalar
  orijinal noktalamalarını korur.
