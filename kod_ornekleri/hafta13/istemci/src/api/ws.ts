// TABAN_URL'i (istemci.ts'ten) bir WebSocket adresine çeviren tek fonksiyon.

import { TABAN_URL } from './istemci.ts';

// BEGIN ws_url_uretimi
// `http://` -> `ws://`, `https://` -> `wss://` çevirir; TABAN_URL zaten
// `https://` üzerinden çalışıyorsa (Hf.12'nin TLS temeli sayesinde) bu
// fonksiyon OTOMATİK olarak `wss://` üretir, EK bir yapılandırma gerekmez.
export function wsUrl(yol: string): string {
  const wsTabanUrl = TABAN_URL.replace(/^http/, 'ws');
  return `${wsTabanUrl}${yol}`;
}
// END ws_url_uretimi
