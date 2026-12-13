import { useEffect, useRef, useState } from 'react';
import { wsUrl } from '../api/ws.ts';
import type { KoltukMesaji } from '../tipler.ts';

// BEGIN baglanti_durumu_tipi
export type BaglantiDurumu = 'baglaniyor' | 'bagli' | 'koptu';
// END baglanti_durumu_tipi

const AZAMI_GECIKME_MS = 30_000;

// BEGIN use_websocket_hook
// Hf.5'in SepetContext/özel hook kalıbının (useEffect cleanup deseninin)
// YENİ bir örneği: bağlan, kimliğini bildir, mesaj dinle, temizlemede
// kapat. `onopen`'da kimlik mesajı gönderilir (token URL'e HİÇ YAZILMAZ);
// `onmessage`'da gelen JSON `sonMesaj` state'ine yazılır; bir bağlantı
// koptuğunda basit bir üstel geri çekilmeyle (1sn, 2sn, 4sn, 8sn... azami
// 30sn'de sabitlenir) yeniden bağlanılır; sunucu geçici olarak
// ulaşılamazsa istemci saniyede onlarca deneme ile sunucuyu bombalamaz.
// `kapatildiRef` bileşen kaldırıldığında (unmount) BEKLEYEN bir yeniden
// bağlanma zamanlayıcısı varsa iptal eder; aksi hâlde kaldırılmış bir
// bileşen için gereksiz bir bağlantı denemesi oluşurdu (Strict Mode'daki
// çift mount/cleanup çalıştırması bu yüzden GÜVENLİDİR).
// BEGIN use_websocket_kurulum
export function useWebSocket(etkinlikId: number, token: string | null) {
  const [durum, setDurum] = useState<BaglantiDurumu>('baglaniyor');
  const [sonMesaj, setSonMesaj] = useState<KoltukMesaji | null>(null);
  const soketRef = useRef<WebSocket | null>(null);
  const zamanlayiciRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const denemeSayisiRef = useRef(0);
  const kapatildiRef = useRef(false);

  useEffect(() => {
    // Token yoksa (giriş yapılmamış) kimlik doğrulaması hiç
    // BAŞARILAMAYACAĞI için bağlantı hiç denenmez.
    if (!token) {
      setDurum('koptu');
      return;
    }

    kapatildiRef.current = false;

    function baglan() {
      setDurum('baglaniyor');
      const soket = new WebSocket(wsUrl(`/ws/etkinlikler/${etkinlikId}`));
      soketRef.current = soket;
      // END use_websocket_kurulum

      // BEGIN use_websocket_mesaj
      soket.onopen = () => {
        denemeSayisiRef.current = 0;
        setDurum('bagli');
        soket.send(JSON.stringify({ tip: 'kimlik', token }));
      };

      soket.onmessage = (olay) => {
        setSonMesaj(JSON.parse(olay.data as string) as KoltukMesaji);
      };
      // END use_websocket_mesaj

      // BEGIN use_websocket_yeniden_baglanma
      soket.onclose = () => {
        setDurum('koptu');
        if (kapatildiRef.current) return;
        const gecikme = Math.min(
          1000 * 2 ** denemeSayisiRef.current,
          AZAMI_GECIKME_MS,
        );
        denemeSayisiRef.current += 1;
        zamanlayiciRef.current = setTimeout(baglan, gecikme);
      };
    }

    baglan();

    return () => {
      kapatildiRef.current = true;
      if (zamanlayiciRef.current) clearTimeout(zamanlayiciRef.current);
      soketRef.current?.close();
    };
  }, [etkinlikId, token]);
  // END use_websocket_yeniden_baglanma

  return { durum, sonMesaj };
}
// END use_websocket_hook
