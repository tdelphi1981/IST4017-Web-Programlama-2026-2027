// BEGIN tip_koltuk
export type KoltukDurumu = 'bos' | 'secili' | 'dolu';

export interface Koltuk {
  readonly id: number;
  readonly etkinlikId: number;
  sira: number;
  koltukNo: number;
  durum: KoltukDurumu;
}
// END tip_koltuk

// BEGIN koltuk_mesaji_tipi
// Sunucudan İSTEMCİYE gelen mesajlar: app/ws/mesajlar.py'deki
// KoltukGuncellendiMesaji/HataMesaji modelleriyle camelCase örtüşen
// discriminated union. (KimlikMesaji TERS yönde, istemciden sunucuya gider;
// useWebSocket.ts onopen'da gönderilir ve bu birleşimin parçası DEĞİLDİR.)
// `tip` alanı hangi varyantın söz konusu olduğunu belirler; TypeScript bir
// switch/if içinde `mesaj.tip` KONTROL EDİLDİĞİNDE geri kalan alanları
// (koltukId, durum, mesaj) OTOMATİK daraltır. Hf.15: `hata` varyantına
// `kod` alanı eklendi - sunucudaki HataMesaji.kod ile isimlendirme
// tutarlılığı (bkz. ders notu Ünite 3).
export type KoltukMesaji =
  | { tip: 'koltuk_guncellendi'; koltukId: number; durum: KoltukDurumu }
  | { tip: 'hata'; kod: string; mesaj: string };
// END koltuk_mesaji_tipi
