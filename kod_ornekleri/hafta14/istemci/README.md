# Hafta 14 — Kod Örnekleri / İstemci (Dağıtım: Docker)

> **Hafta 14 notu:** bu klasör Hf.13'ün `istemci/` klasörünün kopyasıdır;
> geri kalan TÜM istemci kodu (hook/context/bileşen/sayfa) DEĞİŞMEDEN
> kalır. Yalnız `src/api/istemci.ts`'in `TABAN_URL` tanımı ve `src/api/
> ws.ts`'in `wsUrl` fonksiyonu güncellenir, `Dockerfile`/`.dockerignore`/
> `nginx.conf`/`.env.production` YENİ eklenir (aşağıdaki tablo). Docker/
> compose/CI kurulumu için hafta KÖKÜNDEKİ `../README.md`'ye bakınız.

Bu klasör Hf.12'nin `istemci/` klasörünün ÜSTÜNE büyür. Bugün eklenen tek
şey, sunucudaki `/ws/etkinlikler/{id}` WebSocket uç noktasını dinleyip canlı
koltuk güncellemelerini `KoltukPlani`'ye yansıtan bir katman: `wsUrl`
yardımcı fonksiyonu, `useWebSocket` özel hook'u, bir `BaglantiDurumu`
göstergesi ve `KoltukPlani`/`EtkinlikDetaySayfasi`'nin bu hook'a bağlanması.

## Hafta 14 — yeni/güncellenen dosyalar

| Dosya | İçerik | Etiketler |
|---|---|---|
| `src/api/istemci.ts` | GÜNCELLENDİ: `TABAN_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000"` | `api_taban_url` (güncellendi), diğerleri (aynen) |
| `src/api/ws.ts` | GÜNCELLENDİ: `wsUrl` hem mutlak hem göreceli `TABAN_URL` biçimini işler | `ws_url_uretimi` (güncellendi) |
| `.env.production` | YENİ: `VITE_API_URL=/api` | `env_production` |
| `Dockerfile` | YENİ: çok aşamalı build (`node:24-alpine` → `nginx:1.30-alpine`) | `insa_asamasi`, `bagimlilik_kurulumu`, `derleme_calistir`, `servis_asamasi`, `statik_dosyalari_kopyala`, `nginx_yapilandirmasi_kopyala` |
| `.dockerignore` | YENİ: `node_modules/`, `dist/`, `.git`, `*.local` | `dockerignore_desenleri` |
| `nginx.conf` | YENİ: TLS sonlandırma, `/api`/`/ws`/SPA yönlendirme | `http_yeniden_yonlendirme`, `https_sunucu_blogu`, `api_yonlendirme`, `ws_yonlendirme`, `spa_statik_servis` |

## Dosya / etiket tablosu

Hf.12'den AYNEN taşınanlar: `src/api/istemci.ts`, `src/context/
OturumContext.tsx`, `src/hooks/useOturum.ts`, `src/context/SepetContext.
tsx`, `src/hooks/useSepet.ts`, `src/hooks/useGeriSayim.ts`, `src/hooks/
useVeri.ts`, `src/bilesenler/Koltuk.tsx`, `src/bilesenler/SepetOzeti.tsx`,
`src/bilesenler/Duzen.tsx`, `src/bilesenler/KorumaliRota.tsx`, `src/
sayfalar/EtkinliklerSayfasi.tsx`, `src/sayfalar/BiletlerimSayfasi.tsx`,
`src/sayfalar/GirisSayfasi.tsx`, `src/sayfalar/YoneticiPaneli.tsx`, `src/
App.tsx`, `src/api/auth.ts`, `src/api/koltuklar.ts`, `src/api/biletler.ts`,
`src/api/etkinlikler.ts`, `src/main.tsx`, `tsconfig*.json`, `vite.config.
ts`.

| Dosya | İçerik | Etiketler |
|---|---|---|
| `src/tipler.ts` | GÜNCELLENDİ: `KoltukMesaji` discriminated union eklendi (Python `app/ws/mesajlar.py` modelleriyle camelCase BİREBİR) | mevcut etiketler (aynen) + `koltuk_mesaji_tipi` (yeni) |
| `src/api/ws.ts` | **YENİ**: `wsUrl(yol)` — `TABAN_URL`'i `http`→`ws`, `https`→`wss` çevirir | `ws_url_uretimi` |
| `src/hooks/useWebSocket.ts` | **YENİ**: `useWebSocket(etkinlikId, token)` — bağlanır, `onopen`'da kimlik mesajı gönderir, `onmessage`'da `sonMesaj`'ı günceller, `onclose`'da üstel geri çekilmeyle yeniden bağlanır, cleanup'ta kapatır | `baglanti_durumu_tipi`, `use_websocket_hook` |
| `src/bilesenler/BaglantiDurumu.tsx` | **YENİ**: `durum` prop'unu küçük, renkli bir gösterge olarak render eder | `baglanti_durumu_bilesen` |
| `src/bilesenler/KoltukPlani.tsx` | GÜNCELLENDİ: `canliMesaj: KoltukMesaji \| null` prop'u eklendi; yerel koltuk listesi `koltuk_guncellendi` mesajlarıyla senkronlanır; başkasının aldığı, sepetteki bir koltuk sepetten çıkarılır + uyarı gösterilir | `koltuk_plani_props` (yeniden adlandırıldı, bkz. sunucu README "Briften sapmalar"), `koltuk_plani_canli_birlesim` (yeni), `koltuk_plani_render` (güncellendi) |
| `src/sayfalar/EtkinlikDetaySayfasi.tsx` | GÜNCELLENDİ: `useWebSocket(etkinlikId, token)` çağrılır; `BaglantiDurumu` render edilir; `KoltukPlani`'ye `canliMesaj={sonMesaj}` geçirilir | `etkinlik_detay_veri` (aynen), `etkinlik_detay_canli_baglanti` (yeni), `etkinlik_detay_koltuk_secim` (aynen), `etkinlik_detay_render` (güncellendi) |

Tüm etiket adları `brifler/hafta13-brif.md`'deki tabloyla BİREBİR aynıdır;
hiçbir etiket iç içe değildir. Ek npm paketi EKLENMEDİ — tarayıcının
yerleşik `WebSocket` API'si yeterlidir.

## Kurulum

```bash
cd kod_ornekleri/hafta13/istemci
npm ci
```

## Çalıştırma (iki terminal, sunucuyla BİRLİKTE)

**Terminal 1 — sunucu** (`kod_ornekleri/hafta13/sunucu/`):

```bash
source .venv/bin/activate
python -m app.tohum
uvicorn app.main:app --reload
# ya da HTTPS ile: uvicorn app.main:app --ssl-keyfile anahtar.pem --ssl-certfile sertifika.pem
```

**Terminal 2 — istemci:**

```bash
cd kod_ornekleri/hafta13/istemci
npm run dev
```

Tarayıcıda `http://localhost:5173` açılır. Bir etkinlik detay sayfasında
`BaglantiDurumu` göstergesi "Canlı" görünmelidir (giriş yapılmışsa).

## Beklenen çıktılar (özet)

- İki tarayıcı sekmesinde AYNI etkinliğin detay sayfası açıkken, birinde
  bir koltuk satın alındığında DİĞER sekmede sayfa YENİLENMEDEN o koltuk
  `dolu` renginde görünür.
- Eğer o koltuk diğer sekmede DE seçiliyse, sepetten OTOMATİK çıkarılır ve
  kısa bir uyarı gösterilir.
- `npx tsc -b` ve `npm run build` HATASIZ geçer.

## Doğrulama kanıtı (bu ortamda, 2026-09-07)

```
$ npm ci
added 29 packages

$ npx tsc -b
(çıktı yok — hatasız)

$ npm run build
> tsc -b && vite build
vite v8.2.2 building client environment for production...
✓ 107 modules transformed.
dist/index.html                   0.47 kB
dist/assets/index-*.css            5.53 kB
dist/assets/index-*.js           246.41 kB
✓ built in 347ms
```

Sunucu tarafındaki gerçek uçtan uca WebSocket akışı (kimlik → PATCH koltuk
→ yayın mesajı) `kod_ornekleri/hafta13/sunucu/README.md`'de belgelenmiştir
(gerçek bir `uvicorn` süreci + Python `websockets` istemcisiyle); istemci
burada statik kapı (`tsc`/`build`) ile doğrulanmıştır — brif bu haftanın
istemci kapsamı için ayrı bir uçtan uca tarayıcı otomasyonu İSTEMEZ.

### Doğrulanan sürümler (bu ortamda, 2026-09-07)

| Paket | Brifte sabitlenen | Bu ortamda kurulan |
|---|---|---|
| `react` / `react-dom` | `^19.2.8` | değişmedi |
| `react-router` | `^8.3.1` | değişmedi |
| Node.js | `24 LTS` | bu ortamda `v26.0.0` (uyumlu) |
| TypeScript | `^7.0.2` | değişmedi |
| Vite | `^8.2.2` | değişmedi |

## Notlar

- `node_modules/`, `dist/` commit'lenmez.
- Token BİLEREK bir modül-düzeyi (global) değişkende TUTULMAZ (Hf.10'dan
  beri DEĞİŞMEDİ); `useWebSocket` de token'ı yalnızca parametre olarak alır.
- WebSocket kimlik mesajı bağlantı KURULDUKTAN sonra gönderilir; token
  `?token=` sorgu parametresi olarak URL'e HİÇ YAZILMAZ.
- `useWebSocket`'in cleanup'ı Strict Mode'un geliştirme modundaki çift
  mount/cleanup çalıştırmasına KARŞI güvenlidir (her mount kendi soketini
  açar, cleanup her zaman O soketi kapatır).
