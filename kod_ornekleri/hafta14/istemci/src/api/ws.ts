// TABAN_URL'i (istemci.ts'ten) bir WebSocket adresine çeviren tek fonksiyon.

import { TABAN_URL } from './istemci.ts';

// BEGIN ws_url_uretimi
// TABAN_URL iki bicimde gelebilir: MUTLAK ("http://..."/"https://...",
// yerel gelistirmede "npm run dev" kullanilirken) ya da GORECELI ("/api",
// uretimde ".env.production"'dan gelir). Mutlak bicimde "http" -> "ws",
// "https" -> "wss" cevrilir (Hf.13'teki gibi); goreceli bicimde TABAN_URL
// yalnizca HTTP istekleri (nginx'in /api/ konumu) icindir, WebSocket ise
// nginx'in AYRI /ws/ konumundan gecer; bu yuzden goreceli durumda
// TABAN_URL'i EKLEMEDEN, dogrudan tarayicinin kendi protokolu/host'u
// kullanilir.
export function wsUrl(yol: string): string {
  if (/^https?:\/\//.test(TABAN_URL)) {
    const wsTabanUrl = TABAN_URL.replace(/^http/, 'ws');
    return `${wsTabanUrl}${yol}`;
  }
  const protokol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${protokol}//${window.location.host}${yol}`;
}
// END ws_url_uretimi
