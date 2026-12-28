// Barrel - bu özelliğin dışa açık YÜZEYİ. "Uygulama görevi" (bkz. ders
// notu Ünite 2) tam olarak bu dört ismi (KoltukPlani, BaglantiDurumu,
// useWebSocket, KoltukMesaji tipi) dışa aktarır - `EtkinlikDetaySayfasi.
// tsx`'in canlı koltuk özelliğinden İHTİYAÇ duyduğu TEK yüzey budur.

// BEGIN koltuklar_barrel
export { KoltukPlani } from './KoltukPlani.tsx';
export { BaglantiDurumu } from './BaglantiDurumu.tsx';
export { useWebSocket } from './useWebSocket.ts';
export type { KoltukMesaji } from './tipler.ts';
// END koltuklar_barrel

// Sayfa/panel kompozisyonunun (EtkinlikDetaySayfasi.tsx) İHTİYAÇ duyduğu
// KALAN yüzey: veri çekme fonksiyonları, geri sayım bileşeni VE alan tipleri.
export { koltuklariGetir, koltukGuncelle } from './api.ts';
export { GeriSayim } from './GeriSayim.tsx';
export type { Koltuk, KoltukDurumu } from './tipler.ts';
