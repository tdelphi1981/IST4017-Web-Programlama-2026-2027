// Genel amaçlı, tiplenmiş fetch sarmalayıcıları — HER varlık modülü
// (etkinlikler.ts, koltuklar.ts, biletler.ts) bu dosyadaki fonksiyonların
// ÜZERİNE kurulur, kendi başına fetch/response.ok/response.json() adımlarını
// TEKRARLAMAZ.

// BEGIN api_taban_url
// Hf.6 sunucusunun adresi tek bir sabitte tutulur; HER fetch çağrısı bu
// sabiti kullanır. (İpucu: gerçek projelerde bu adres bir .env dosyasından
// okunur — ortam değişkeni ile yapılandırma Hf.12'nin konusudur.)
export const TABAN_URL = 'http://127.0.0.1:8000';
// END api_taban_url

// BEGIN api_hata_sinifi
// BEGIN api_hata_sinifi_govde
// response.ok false olduğunda apiGet/apiPost bu sınıftan bir örnek fırlatır;
// çağıran kod `e instanceof ApiHatasi && e.status === 409` gibi durum
// koduna göre ayrım yapabilir.
export class ApiHatasi extends Error {
  status: number;
  detail: unknown;

  constructor(status: number, detail: unknown, mesaj?: string) {
    super(mesaj ?? `API hatası: ${status}`);
    this.name = 'ApiHatasi';
    this.status = status;
    this.detail = detail;
  }
}
// END api_hata_sinifi_govde

// Hf.12: apiGet/apiPost/apiPatch/apiDelete'in ORTAK hata-işleme noktası —
// sunucu `429 Too Many Requests` döndüğünde (hız sınırı aşımı, bkz.
// sunucu app/hiz_siniri.py) `Retry-After` başlığı okunup saniyeye
// çevrilir ve kullanıcıya ANLAMLI bir mesajla bir `ApiHatasi` fırlatılır;
// bu, TEK bir noktada, TEK bir davranışla sınırlı bir değişikliktir —
// GirisSayfasi.tsx (ya da başka hiçbir bileşen) DOKUNULMAZ, çünkü bu
// bileşen Hf.7'den beri `ApiHatasi.mesaj`'ı zaten genel bir biçimde
// ekrana basıyordu.
// BEGIN cevabi_isle_fonksiyonu
async function cevabiIsle<T>(response: Response): Promise<T> {
  if (!response.ok) {
    // response.ok false olsa da bu bir AĞ hatası DEĞİLDİR — sunucu bir
    // cevap ÜRETMİŞTİR (401/403/404/409/422 vb.); gövdeyi hata detayı olarak okur.
    const detail = await response.json().catch(() => null);
    if (response.status === 429) {
      const bekleSaniye = response.headers.get('Retry-After');
      const mesaj = bekleSaniye
        ? `Çok fazla deneme yaptınız, ${bekleSaniye} saniye sonra tekrar deneyin`
        : 'Çok fazla deneme yaptınız, biraz sonra tekrar deneyin';
      throw new ApiHatasi(response.status, detail, mesaj);
    }
    throw new ApiHatasi(response.status, detail);
  }
  if (response.status === 204) {
    // 204 No Content: gövde YOKTUR, response.json() çağırmak hata verir.
    return undefined as T;
  }
  return (await response.json()) as T;
}
// END cevabi_isle_fonksiyonu
// END api_hata_sinifi

interface IstekSecenekleri {
  signal?: AbortSignal;
  // Hf.10: verilirse Authorization: Bearer başlığı EKLENİR. Token BİLEREK
  // bir modül-düzeyi (global) değişkende TUTULMAZ — her çağıran kod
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
