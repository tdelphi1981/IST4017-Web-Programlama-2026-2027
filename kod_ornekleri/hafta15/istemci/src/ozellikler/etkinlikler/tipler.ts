// BEGIN tip_etkinlik
export interface Etkinlik {
  id: number;
  baslik: string;
  tarih: string; // ISO 8601 tarih dizesi, ör. "2026-11-14"
  mekan: string;
  kapasite: number;
  biletFiyati: number; // TL cinsinden birim koltuk fiyatı
  // Hf.15, Ünite 4: sunucu tarafında bir toplama sorgusuyla hesaplanır
  // (N+1'in çözümü) - hem liste hem tekil uç noktada bulunur.
  koltukSayisi: number;
}
// END tip_etkinlik
