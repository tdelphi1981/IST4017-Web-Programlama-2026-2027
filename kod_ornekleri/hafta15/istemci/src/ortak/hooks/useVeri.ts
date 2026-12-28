import { useEffect, useState } from 'react';
import { ApiHatasi } from '../api/istemci.ts';

// BEGIN veri_durumu_tipi
// Ortak bir 'tur' alanıyla ayırt edilen, her dalın FARKLI ek alanlar
// taşıdığı bir discriminated union: durum.tur === 'basarili' kontrolünden
// SONRA durum.veri'ye erişmek güvenlidir, 'yukleniyor' dalında durum.veri
// HİÇ YOKTUR - TypeScript bunu derleme zamanında denetler.
export type VeriDurumu<T> =
  | { tur: 'yukleniyor' }
  | { tur: 'hata'; mesaj: string }
  | { tur: 'basarili'; veri: T };
// END veri_durumu_tipi

// BEGIN veri_onbellegi
// Hf.15, Ünite 4: modül düzeyinde (bileşenler arası PAYLAŞILAN, bileşen
// unmount olsa bile YAŞAYAN) BASİT bir bellek önbelleği - TanStack Query
// gibi kütüphanelerin çözdüğü sorunun KÜÇÜK, el yapımı bir versiyonudur
// (ipucu: gerçek bir projede bu tür kütüphaneler tercih edilir, burada
// yeni paket EKLENMEZ). Anahtar çağıran kodun kendisinin verdiği bir
// dizedir (bkz. `anahtar` parametresi); değer hem veriyi HEM ne zaman
// alındığını taşır.
interface OnbellekGirdisi {
  veri: unknown;
  zaman: number;
}

const onbellek = new Map<string, OnbellekGirdisi>();
// END veri_onbellegi

// BEGIN use_veri_hook
// cagri, AbortController'ın signal'ini ALAN ve bir Promise<T> DÖNDÜREN bir
// fonksiyondur (ör. (signal) => etkinlikleriGetir(undefined, signal)).
// bagimliliklar değiştiğinde (ör. yeni bir :id) efekt YENİDEN çalışır;
// önceki istek controller.abort() ile İPTAL edilir - bu sayede yarış
// durumunda (eski cevap yeni cevaptan GEÇ gelirse) state artık ESKİ
// veriyle GÜNCELLENMEZ. `anahtar` VERİLİRSE VE önbellekteki kayıt HÂLÂ
// `staleTime` (ms, varsayılan 0 - her zaman TAZE iste) içindeyse YENİ bir
// `fetch` hiç ATILMAZ, önbellekteki veri DOĞRUDAN döner.
export function useVeri<T>(
  cagri: (signal: AbortSignal) => Promise<T>,
  bagimliliklar: unknown[],
  secenekler?: { anahtar?: string; staleTime?: number },
): VeriDurumu<T> {
  const anahtar = secenekler?.anahtar;
  const staleTime = secenekler?.staleTime ?? 0;

  const [durum, setDurum] = useState<VeriDurumu<T>>(() => {
    const onbellekteki = anahtar ? onbellek.get(anahtar) : undefined;
    if (onbellekteki && onbellekteki.zaman + staleTime > Date.now()) {
      return { tur: 'basarili', veri: onbellekteki.veri as T };
    }
    return { tur: 'yukleniyor' };
  });

  useEffect(() => {
    const onbellekteki = anahtar ? onbellek.get(anahtar) : undefined;
    if (onbellekteki && onbellekteki.zaman + staleTime > Date.now()) {
      // Önbellekteki veri hâlâ taze - yeni bir istek atmadan doğrudan kullan.
      setDurum({ tur: 'basarili', veri: onbellekteki.veri as T });
      return;
    }

    const controller = new AbortController();
    setDurum({ tur: 'yukleniyor' });

    // useEffect'in kendisi async OLAMAZ (bir Promise döndüremez); bu
    // yüzden efekt içinde AYRI bir async fonksiyon tanımlanıp HEMEN
    // çağrılır.
    async function veriyiGetir() {
      try {
        const veri = await cagri(controller.signal);
        if (anahtar) {
          onbellek.set(anahtar, { veri, zaman: Date.now() });
        }
        setDurum({ tur: 'basarili', veri });
      } catch (hata) {
        if (hata instanceof DOMException && hata.name === 'AbortError') {
          // İstek bilinçli olarak iptal edildi (yeni bağımlılık ya da
          // unmount) - state'i GÜNCELLEMEDEN sessizce çık.
          return;
        }
        const mesaj =
          hata instanceof ApiHatasi
            ? typeof hata.detail === 'string'
              ? hata.detail
              : hata.message
            : hata instanceof Error
              ? hata.message
              : 'Bilinmeyen bir hata oluştu.';
        setDurum({ tur: 'hata', mesaj });
      }
    }

    veriyiGetir();

    return () => controller.abort();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, bagimliliklar);

  return durum;
}
// END use_veri_hook
