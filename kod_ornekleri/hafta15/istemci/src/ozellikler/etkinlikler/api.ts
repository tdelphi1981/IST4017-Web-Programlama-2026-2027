// Hf.6'nın app/rotalar/etkinlikler.py rotalarına karşılık gelen ön yüz
// fonksiyonları.

import { apiGet } from '@/ortak/api/istemci.ts';
import type { Sayfa } from '@/ortak/tipler.ts';
import type { Etkinlik } from './tipler.ts';

// BEGIN etkinlikler_api
// GET /etkinlikler -> Sayfa<Etkinlik> (Hf.15: sayfalama zarfı, ÖNCEDEN
// çıplak bir dizi dönerdi); mekan verilirse sunucu tarafında filtrelenir,
// boyut verilirse (ör. "daha fazla yükle" düğmesi) sayfa boyutu büyütülür.
export function etkinlikleriGetir(
  mekan?: string,
  boyut?: number,
  signal?: AbortSignal,
): Promise<Sayfa<Etkinlik>> {
  const parametreler = new URLSearchParams();
  if (mekan) parametreler.set('mekan', mekan);
  if (boyut) parametreler.set('boyut', String(boyut));
  const sorgu = parametreler.toString() ? `?${parametreler.toString()}` : '';
  return apiGet<Sayfa<Etkinlik>>(`/etkinlikler${sorgu}`, { signal });
}

// GET /etkinlikler/{id} -> Etkinlik; bulunamazsa apiGet bir ApiHatasi (404) fırlatır.
export function etkinlikGetir(id: number, signal?: AbortSignal): Promise<Etkinlik> {
  return apiGet<Etkinlik>(`/etkinlikler/${id}`, { signal });
}
// END etkinlikler_api
