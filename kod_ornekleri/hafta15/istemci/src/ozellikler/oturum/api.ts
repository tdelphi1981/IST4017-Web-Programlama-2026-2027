// Hf.10'un app/rotalar/auth.py rotalarına karşılık gelen ön yüz fonksiyonları.

import { apiPost, ApiHatasi, TABAN_URL } from '@/ortak/api/istemci.ts';
import type { HataGovdesi } from '@/ortak/tipler.ts';
import type { Kullanici, KullaniciKayitGirdisi, TokenCevabi } from './tipler.ts';

// BEGIN auth_giris_api
// POST /auth/token - OAuth2 standardı gereği gövde FORM-ENCODED'DIR (JSON
// DEĞİL), bu yüzden apiPost KULLANILMAZ; URLSearchParams gövdeyi
// application/x-www-form-urlencoded biçiminde ÜRETİR. Sunucu cevabı
// snake_case'dir (access_token/token_type - Token modeli KamelModel'den
// TÜREMEZ, bkz. brif Ünite 2), burada camelCase'e ELLE çevrilir. Hata
// gövdesi (401) ARTIK Ünite 3'ün TEK zarfını (`{hata: {...}}`) taşır; bu
// fonksiyon KENDİ hatasını el ile ayrıştırır (`cevabiIsle`'i paylaşmaz,
// çünkü gövde biçimi form-encoded'dır).
export async function girisYap(
  kullaniciAdi: string,
  sifre: string,
): Promise<TokenCevabi> {
  const govde = new URLSearchParams({ username: kullaniciAdi, password: sifre });
  const response = await fetch(`${TABAN_URL}/auth/token`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: govde,
  });
  if (!response.ok) {
    const hataGovdesi = (await response.json().catch(() => null)) as HataGovdesi | null;
    const hataAlani = hataGovdesi?.hata ?? null;
    const istekId = response.headers.get('X-Request-Id') ?? hataAlani?.istekId ?? null;
    throw new ApiHatasi(response.status, hataAlani?.kod ?? null, hataAlani, istekId, hataAlani?.mesaj);
  }
  const veri = (await response.json()) as { access_token: string; token_type: string };
  return { accessToken: veri.access_token, tokenType: veri.token_type };
}
// END auth_giris_api

// BEGIN auth_kayit_api
// POST /auth/kayit -> Kullanici (201); kullanıcı adı zaten VARSA sunucu 409
// döner, apiPost bunu bir ApiHatasi olarak fırlatır.
export function kayitOl(girdi: KullaniciKayitGirdisi): Promise<Kullanici> {
  return apiPost<KullaniciKayitGirdisi, Kullanici>('/auth/kayit', girdi);
}
// END auth_kayit_api
