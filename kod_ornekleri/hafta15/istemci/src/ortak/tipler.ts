// Yalnızca CİNS-BAĞIMSIZ, ortak şekilleri taşır - `Etkinlik`/`Bilet` gibi
// alan (domain) tipleri BURADA DEĞİL, ait olduğu özellik klasöründedir
// (bkz. ders notu Ünite 2).

// BEGIN sayfa_tipi
// Sunucudaki app/modeller.py'deki EtkinlikSayfasi(KamelModel) ile camelCase
// BİREBİR örtüşen, CİNS-bağımsız (generic) sayfalama zarfı - hangi T için
// çalışacağını KULLANIM ANINDA (Sayfa<Etkinlik> gibi) belirler.
export interface Sayfa<T> {
  ogeler: T[];
  toplam: number;
  sayfa: number;
  boyut: number;
  sonrakiSayfa: boolean;
}
// END sayfa_tipi

// BEGIN hata_govdesi_tipi
// Sunucudaki app/hata_isleyici.py'nin ÜRETTİĞİ TEK hata zarfının TS
// karşılığı - DÖRT hata kaynağının (doğrulama/alan kuralı/yetki/
// beklenmeyen) TAMAMI bu şekli taşır.
export interface HataGovdesi {
  hata: {
    kod: string;
    mesaj: string;
    detay: unknown;
    istekId: string;
  };
}
// END hata_govdesi_tipi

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
