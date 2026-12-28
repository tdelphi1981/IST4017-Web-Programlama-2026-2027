// Barrel - bu özelliğin dışa açık YÜZEYİ: yalnızca dışarıya AÇILMASI
// gereken isimler burada yeniden dışa aktarılır; diğer kod
// `@/ozellikler/etkinlikler` barrel'ından ithal eder, `EtkinlikKarti.tsx`
// gibi iç dosyaların TAM yolunu bilmek ZORUNDA DEĞİLDİR.

// BEGIN etkinlikler_barrel
export { EtkinlikKarti } from './EtkinlikKarti.tsx';
export { EtkinlikListesi } from './EtkinlikListesi.tsx';
export { etkinlikleriGetir, etkinlikGetir } from './api.ts';
export type { Etkinlik } from './tipler.ts';
// END etkinlikler_barrel
