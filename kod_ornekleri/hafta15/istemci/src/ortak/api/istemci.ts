// Genel amaçlı, tiplenmiş fetch sarmalayıcıları - HER özellik klasörünün
// api.ts'i bu dosyadaki fonksiyonların ÜZERİNE kurulur, kendi başına
// fetch/response.ok/response.json() adımlarını TEKRARLAMAZ.

import type { HataGovdesi } from '../tipler.ts';

// BEGIN api_taban_url
// VITE_API_URL, "npm run build" (production modu) calistigi anda okunup
// uretilen JavaScript'in ICINE gomulur (Unite 1, build zamanli
// yapilandirma); ".env.production" dosyasi bu degeri "/api" olarak tasir
// (nginx'in /api/ konumu, bkz. istemci/nginx.conf). Yerel "npm run dev"
// bu dosyayi OKUMAZ, bu yuzden geri donus (??) degeri Hf.7'den beri
// kullanilan dogrudan sunucu adresini verir.
export const TABAN_URL = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000';
// END api_taban_url

// BEGIN api_hata_sinifi
// response.ok false olduğunda apiGet/apiPost bu sınıftan bir örnek fırlatır;
// çağıran kod `e instanceof ApiHatasi && e.status === 409` gibi durum
// koduna göre ayrım yapabilir. Hf.15: sunucu ARTIK dört hata kaynağını da
// (doğrulama/alan kuralı/yetki/beklenmeyen) TEK bir `{hata: {kod, mesaj,
// detay, istekId}}` zarfına indirger (bkz. ders notu Ünite 3) - bu sınıf
// `.kod`/`.istekId` alanlarını KAZANIR, `.detail` (ham hata nesnesi)
// geriye dönük olarak KORUNUR.
// BEGIN api_hata_sinifi_alanlar
export class ApiHatasi extends Error {
  status: number;
  kod: string | null;
  detail: unknown;
  istekId: string | null;
// END api_hata_sinifi_alanlar

  // BEGIN api_hata_sinifi_constructor
  constructor(
    status: number,
    kod: string | null,
    detail: unknown,
    istekId: string | null,
    mesaj?: string,
  ) {
    super(mesaj ?? `API hatası: ${status}`);
    this.name = 'ApiHatasi';
    this.status = status;
    this.kod = kod;
    this.detail = detail;
    this.istekId = istekId;
  }
  // END api_hata_sinifi_constructor
}

// Hf.12: apiGet/apiPost/apiPatch/apiDelete'in ORTAK hata-işleme noktası -
// sunucu `429 Too Many Requests` döndüğünde (hız sınırı aşımı, bkz.
// sunucu app/hiz_siniri.py) `Retry-After` başlığı okunup saniyeye
// çevrilir ve kullanıcıya ANLAMLI bir mesajla bir `ApiHatasi` fırlatılır.
// Hf.15: `401`'de (kimlik doğrulanamadı/token süresi doldu) bir
// `oturum-sonlandi` olayı fırlatılır - HİÇBİR sayfa bileşeni bunu kendisi
// ele almaz, `OturumProvider` (bkz. `src/ozellikler/oturum/OturumContext.
// tsx`) bu olayı TEK bir yerde dinleyip oturumu temizler.
async function cevabiIsle<T>(response: Response): Promise<T> {
  if (!response.ok) {
    // BEGIN cevabi_isle_hata_govdesi
    // response.ok false olsa da bu bir AĞ hatası DEĞİLDİR - sunucu bir
    // cevap ÜRETMİŞTİR (401/403/404/409/422 vb.); gövdeyi TEK hata
    // zarfının `hata` alanı olarak okur.
    const govde = (await response.json().catch(() => null)) as HataGovdesi | null;
    const hataAlani = govde?.hata ?? null;
    const istekId = response.headers.get('X-Request-Id') ?? hataAlani?.istekId ?? null;

    if (response.status === 401) {
      window.dispatchEvent(new Event('oturum-sonlandi'));
    }

    if (response.status === 429) {
      const bekleSaniye = response.headers.get('Retry-After');
      const mesaj = bekleSaniye
        ? `Çok fazla deneme yaptınız, ${bekleSaniye} saniye sonra tekrar deneyin`
        : (hataAlani?.mesaj ?? 'Çok fazla deneme yaptınız, biraz sonra tekrar deneyin');
      throw new ApiHatasi(response.status, hataAlani?.kod ?? null, hataAlani, istekId, mesaj);
    }
    // END cevabi_isle_hata_govdesi
    // BEGIN cevabi_isle_govde_don
    throw new ApiHatasi(
      response.status,
      hataAlani?.kod ?? null,
      hataAlani,
      istekId,
      hataAlani?.mesaj,
    );
  }
  if (response.status === 204) {
    // 204 No Content: gövde YOKTUR, response.json() çağırmak hata verir.
    return undefined as T;
  }
  return (await response.json()) as T;
}
// END cevabi_isle_govde_don
// END api_hata_sinifi

interface IstekSecenekleri {
  signal?: AbortSignal;
  // Hf.10: verilirse Authorization: Bearer başlığı EKLENİR. Token BİLEREK
  // bir modül-düzeyi (global) değişkende TUTULMAZ - her çağıran kod
  // useOturum()'dan okuduğu token'ı AÇIKÇA geçirir (hangi isteğin KİMİN
  // kimliğiyle gittiği izlenebilir kalır).
  token?: string | null;
}

function yetkiBasligi(token?: string | null): Record<string, string> {
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// BEGIN api_get
export async function apiGet<T>(
  yol: string,
  { signal, token }: IstekSecenekleri = {},
): Promise<T> {
  const response = await fetch(`${TABAN_URL}${yol}`, {
    signal,
    headers: yetkiBasligi(token),
  });
  return cevabiIsle<T>(response);
}
// END api_get

// BEGIN api_post
export async function apiPost<TIn, TOut>(
  yol: string,
  govde: TIn,
  { signal, token }: IstekSecenekleri = {},
): Promise<TOut> {
  const response = await fetch(`${TABAN_URL}${yol}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...yetkiBasligi(token) },
    body: JSON.stringify(govde),
    signal,
  });
  return cevabiIsle<TOut>(response);
}
// END api_post

// BEGIN api_patch
export async function apiPatch<TIn, TOut>(
  yol: string,
  govde: TIn,
  { signal, token }: IstekSecenekleri = {},
): Promise<TOut> {
  const response = await fetch(`${TABAN_URL}${yol}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json', ...yetkiBasligi(token) },
    body: JSON.stringify(govde),
    signal,
  });
  return cevabiIsle<TOut>(response);
}
// END api_patch

// BEGIN api_delete
export async function apiDelete(
  yol: string,
  { signal, token }: IstekSecenekleri = {},
): Promise<void> {
  const response = await fetch(`${TABAN_URL}${yol}`, {
    method: 'DELETE',
    signal,
    headers: yetkiBasligi(token),
  });
  await cevabiIsle<void>(response);
}
// END api_delete
