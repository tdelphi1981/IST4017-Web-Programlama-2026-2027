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

// BEGIN bilet_olustur_girdisi_tipi
// POST /biletler gövdesi - sunucunun BiletOlustur modeliyle (yalnızca
// koltukId) birebir örtüşür; kullaniciAdi KALKMIŞTIR, kim aldığı token'dan
// çıkarılır.
export interface BiletOlusturGirdisi {
  koltukId: number;
}
// END bilet_olustur_girdisi_tipi
