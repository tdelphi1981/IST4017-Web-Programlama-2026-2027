// BEGIN tip_kullanici
export interface Kullanici {
  id: number;
  kullaniciAdi: string;
  eposta: string;
  rol: 'musteri' | 'yonetici';
}
// END tip_kullanici

// BEGIN tip_token_cevabi
export interface TokenCevabi {
  accessToken: string;
  tokenType: string;
}
// END tip_token_cevabi

// BEGIN tip_kullanici_kayit_girdisi
export interface KullaniciKayitGirdisi {
  kullaniciAdi: string;
  eposta: string;
  sifre: string;
}
// END tip_kullanici_kayit_girdisi
