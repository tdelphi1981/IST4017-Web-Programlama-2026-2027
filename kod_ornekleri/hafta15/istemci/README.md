# Hafta 15 — Kod Örnekleri / İstemci (Özellik Tabanlı Klasörleme)

Bu klasör Hf.14'ün (Hf.13'ten aynen gelen) `istemci/` klasörünün ÜZERİNE
**özellik tabanlı olarak yeniden düzenlenerek** büyür. JSX/mantığın
TAMAMI Hf.14'ten aynen korunur — değişen KONUM ve import yollarıdır; TEK
davranış istisnaları: `useVeri.ts` (bellek önbelleği), `App.tsx`
(`HataSiniri` + `@` alias), `src/ortak/api/istemci.ts` (hata zarfı
ayrıştırma + 401 olayı), `EtkinliklerSayfasi.tsx` (sayfalama zarfını okur
+ "daha fazla yükle").

`Dockerfile`/`.dockerignore`/`.env.production`/`package.json` Hf.14'ten
**AYNEN** taşınır.

## Klasör yapısı

```
src/
├── ortak/                    GERÇEKTEN paylaşılan kod
│   ├── api/{istemci.ts,ws.ts}
│   ├── bilesenler/{Yukleniyor,HataMesaji,HataSiniri}.tsx
│   ├── hooks/useVeri.ts
│   ├── tipler.ts             Sayfa<T>, HataGovdesi, Liste<T>
│   └── Duzen.tsx
├── ozellikler/
│   ├── etkinlikler/          {api,tipler,EtkinlikKarti,EtkinlikListesi,index}
│   ├── koltuklar/            {api,tipler,Koltuk,KoltukPlani,GeriSayim,useGeriSayim,BaglantiDurumu,useWebSocket,index}
│   ├── biletler/             {SepetContext,useSepet,SepetOzeti,BiletFormu,api,tipler,index}
│   └── oturum/                {OturumContext,useOturum,KorumaliRota,api,tipler,index}
├── sayfalar/                 KOMPOZİSYON kökü — konum değişmez
├── App.tsx
└── main.tsx
```

Her özellik klasörü bir `index.ts` **barrel** taşır — dışa açık YÜZEYİ
(bileşen/hook/tip) tek noktadan yeniden dışa aktarır; diğer kod
`ozellikler/koltuklar/KoltukPlani.tsx` gibi derin bir yol yerine
`@/ozellikler/koltuklar` (barrel) ithal eder.

## `@` takma adı

`vite.config.ts` (`resolve.alias`) VE `tsconfig.app.json` (`paths`) —
İKİSİ de eklenmelidir (biri eksikse `tsc` hata verir ya da derleme zamanı
modül bulunamaz hatası verir).

**GÜNCELLEME (üretim sırasında, brif sapması):**
1. Brif `paths`'in `tsconfig.json`'da olmasını söylüyor; proje TS project
   references kullanır (`tsconfig.json` yalnızca `references` içerir,
   `compilerOptions` YOKTUR) — `paths` fiilen derlemeyi yapan
   `tsconfig.app.json`'a eklenmiştir (kökteki `tsconfig.json`'a eklense
   HİÇBİR etkisi olmazdı).
2. Bu ortamdaki TypeScript **7.0.2**, `baseUrl` seçeneğini **KALDIRMIŞTIR**
   (`TS5102`) — `paths` artık `"./src/*"` gibi PROJEYE GÖRE (relative)
   yazılır, ayrı bir `baseUrl` alanı yoktur/gerekmez.
3. `vite.config.ts`'de `path.resolve(__dirname, 'src')` YERİNE
   `fileURLToPath(new URL('./src', import.meta.url))` kullanılmıştır —
   proje `"type": "module"` olduğu için `__dirname` doğrudan mevcut
   değildir.

## Doğrulama

```
$ npm ci
added 29 packages
$ npx tsc -b
(çıktı yok — hatasız)
$ npm run build
✓ 112 modules transformed.
dist/index.html                   0.47 kB
dist/assets/index-*.css            5.53 kB
dist/assets/index-*.js           247.94 kB
✓ built in 367ms
```

(`node_modules/`, `dist/` doğrulama sonrası silinmiştir.)
