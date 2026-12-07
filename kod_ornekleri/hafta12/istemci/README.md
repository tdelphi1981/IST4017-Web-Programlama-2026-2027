# Hafta 12 — Kod Örnekleri / İstemci (Üretim Güvenliği)

Bu klasör Hf.11'in `istemci/` klasörünün ÜSTÜNE büyür ve **yalnızca bir
dosyada** değişir: `src/api/istemci.ts`. Gerekçe (brif "İstemci — yalnızca
`src/api/istemci.ts` GÜNCELLENİR" bölümü): CSP uyumu için ön yüze hiçbir
değişiklik gerekmez (Vite'ın üretim build'i zaten harici, hash'li
script'ler üretir, inline script yazmaz — bkz. Hf.12 Ünite 2); bu haftanın
TEK istemci değişikliği, ortak `apiGet`/`apiPost`/`apiPatch`/`apiDelete`
hata-işleme noktasına (`cevabiIsle`) bir `429 Too Many Requests` dalı
eklenmesidir: cevap `429` ise `Retry-After` başlığı okunur, bir `ApiHatasi`
"Çok fazla deneme yaptınız, N saniye sonra tekrar deneyin" mesajıyla
fırlatılır. `GirisSayfasi.tsx` (ya da başka hiçbir bileşen) DEĞİŞMEZ —
bu bileşen Hf.7'den beri `ApiHatasi.mesaj`'ı zaten genel bir biçimde
ekrana basıyordu; yeni mesaj otomatik olarak görünür hâle gelir.

## Dosya / etiket tablosu

Hf.11'den (kendisi Hf.10'un AYNEN kopyasıdır) AYNEN taşınanlar: `src/api/
istemci.ts` HARİÇ tüm diğer dosyalar — `tsconfig*.json`, `vite.config.ts`,
`src/main.tsx`, `src/tipler.ts`, `src/context/*`, `src/hooks/*`, `src/
bilesenler/*`, `src/sayfalar/*`, `src/api/auth.ts`, `src/api/koltuklar.ts`,
`src/api/biletler.ts`, `src/api/etkinlikler.ts`, `src/App.tsx`, `src/
style.css`.

| Dosya | İçerik | Etiketler |
|---|---|---|
| `src/api/istemci.ts` | GÜNCELLENDİ: ortak hata-işleme noktası (`cevabiIsle`, `api_hata_sinifi` etiketinin İÇİNE taşındı) artık `429` durumunda `Retry-After`'ı okuyup anlamlı bir mesajla `ApiHatasi` fırlatır | `api_taban_url` (aynen), `api_hata_sinifi` (güncellendi — `ApiHatasi` sınıfı + `cevabiIsle`), `api_get`/`api_post`/`api_patch`/`api_delete` (aynen — TEK karakter değişmedi, DRY: 429 dalı paylaşılan `cevabiIsle`'da) |

Tüm etiket adları `brifler/hafta12-brif.md`'deki tabloyla BİREBİR aynıdır;
hiçbir etiket iç içe değildir. Ek npm paketi EKLENMEDİ.

## Kurulum

```bash
cd kod_ornekleri/hafta12/istemci
npm ci
```

## Çalıştırma (iki terminal, sunucuyla BİRLİKTE)

**Terminal 1 — sunucu** (`kod_ornekleri/hafta12/sunucu/`):

```bash
source .venv/bin/activate
python -m app.tohum
uvicorn app.main:app --reload
# ya da HTTPS ile: uvicorn app.main:app --ssl-keyfile anahtar.pem --ssl-certfile sertifika.pem
```

**Terminal 2 — istemci:**

```bash
cd kod_ornekleri/hafta12/istemci
npm run dev
```

Tarayıcıda `http://localhost:5173` açılır.

## Beklenen çıktılar (özet)

- `/giris`'te art arda 6 kez YANLIŞ bir şifreyle deneme yapıldığında,
  sunucu 6. denemede `429` döndürür; giriş formunda "Çok fazla deneme
  yaptınız, N saniye sonra tekrar deneyin" mesajı GÖRÜNÜR.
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
✓ 104 modules transformed.
dist/index.html                   0.47 kB
dist/assets/index-*.css            4.92 kB
dist/assets/index-*.js           244.70 kB
✓ built in 329ms
```

Sunucu tarafındaki gerçek `curl` akışı (`429`/`Retry-After` dahil)
`kod_ornekleri/hafta12/sunucu/README.md`'de belgelenmiştir; istemci burada
statik kapı (`tsc`/`build`) ile doğrulanmıştır — brif bu haftanın istemci
kapsamı için ayrı bir uçtan uca tarayıcı otomasyonu İSTEMEZ.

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
  beri DEĞİŞMEDİ).
