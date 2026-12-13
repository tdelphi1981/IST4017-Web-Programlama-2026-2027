// BEGIN tip_etkinlik
export interface Etkinlik {
  id: number;
  baslik: string;
  tarih: string; // ISO 8601 tarih dizesi, ör. "2026-11-14"
  mekan: string;
  kapasite: number;
  biletFiyati: number; // TL cinsinden birim koltuk fiyatı
}
// END tip_etkinlik

// BEGIN tip_kullanici
export interface Kullanici {
  id: number;
  kullaniciAdi: string;
  eposta: string;
  rol: 'musteri' | 'yonetici';
}
// END tip_kullanici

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

// BEGIN tip_bilet
export type BiletDurumu = 'olusturuldu' | 'iptal';

export interface Bilet {
  readonly id: number;
  readonly koltukId: number;
  readonly kullaniciId: number; // Hf.10: gerçek bir Kullanici'ye bağlanır
  satinAlmaZamani: string; // ISO 8601 zaman damgası
  durum: BiletDurumu;
}
// END tip_bilet

// BEGIN koltuk_mesaji_tipi
// Sunucudan İSTEMCİYE gelen mesajlar: app/ws/mesajlar.py'deki
// KoltukGuncellendiMesaji/HataMesaji modelleriyle camelCase örtüşen
// discriminated union. (KimlikMesaji TERS yönde, istemciden sunucuya gider;
// useWebSocket.ts onopen'da gönderilir ve bu birleşimin parçası DEĞİLDİR.)
// `tip` alanı hangi varyantın söz konusu olduğunu belirler; TypeScript bir
// switch/if içinde `mesaj.tip` KONTROL EDİLDİĞİNDE geri kalan alanları
// (koltukId, durum, mesaj) OTOMATİK daraltır.
export type KoltukMesaji =
  | { tip: 'koltuk_guncellendi'; koltukId: number; durum: KoltukDurumu }
  | { tip: 'hata'; mesaj: string };
// END koltuk_mesaji_tipi

// BEGIN tip_liste_generic
// YG I'in kendi Liste<T> şablon sınıfıyla doğrudan kıyas: bu arayüz de
// hangi tip için çalışacağını KULLANIM ANINDA (Liste<Etkinlik>,
// Liste<Koltuk> gibi) belirleyen bir kalıptır.
export interface Liste<T> {
  elemanlar: T[];
  ekle(eleman: T): void;
  bul(id: number): T | undefined;
}
// END tip_liste_generic
