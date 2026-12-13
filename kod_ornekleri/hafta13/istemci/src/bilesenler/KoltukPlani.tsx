import { useEffect, useState } from 'react';
import type { Koltuk as KoltukTipi, KoltukMesaji } from '../tipler.ts';
import { Koltuk } from './Koltuk.tsx';
import { useSepet } from '../hooks/useSepet.ts';

// BEGIN koltuk_plani_props
interface KoltukPlaniProps {
  koltuklar: KoltukTipi[];
  canliMesaj: KoltukMesaji | null;
}
// END koltuk_plani_props

// BEGIN koltuk_plani_canli_birlesim
// EtkinlikDetaySayfasi'nın useVeri<Etkinlik> ile çektiği İLK koltuk listesi
// burada bir YEREL useState kopyasına taşınır; koltuklar prop'u
// DEĞİŞTİĞİNDE (ör. üst bileşenin 409 geri alma güncellemesi) bu kopya
// YENİDEN senkronlanır. useWebSocket'ten gelen HER koltuk_guncellendi
// mesajında ise YALNIZCA o TEK koltuğun durumu güncellenir; sayfa
// YENİDEN ÇEKİLMEZ. Güncellenen koltuk kullanıcının kendi SepetContext
// sepetindeyse, koltuk BAŞKASI tarafından alınmış demektir: sepetten
// çıkarılır ve kısa bir uyarı döndürülür.
// BEGIN koltuk_plani_senkron
function useCanliKoltukListesi(
  koltuklar: KoltukTipi[],
  canliMesaj: KoltukMesaji | null,
) {
  const [yerelKoltuklar, setYerelKoltuklar] = useState<KoltukTipi[]>(koltuklar);
  const [uyari, setUyari] = useState<string | null>(null);
  const { secilenKoltuklar, koltukSec } = useSepet();

  useEffect(() => {
    setYerelKoltuklar(koltuklar);
  }, [koltuklar]);
  // END koltuk_plani_senkron

  // BEGIN koltuk_plani_mesaj_uygula
  useEffect(() => {
    if (!canliMesaj || canliMesaj.tip !== 'koltuk_guncellendi') return;

    setYerelKoltuklar((onceki) =>
      onceki.map((k) =>
        k.id === canliMesaj.koltukId ? { ...k, durum: canliMesaj.durum } : k,
      ),
    );

    const baskasininAldigi = secilenKoltuklar.find(
      (k) => k.id === canliMesaj.koltukId,
    );
    if (canliMesaj.durum === 'dolu' && baskasininAldigi) {
      koltukSec(baskasininAldigi); // tekrar çağırmak sepetten ÇIKARIR (toggle)
      setUyari(
        'Az önce seçtiğiniz bir koltuk başka bir kullanıcı tarafından alındı, sepetinizden çıkarıldı.',
      );
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [canliMesaj]);
  // END koltuk_plani_mesaj_uygula

  return { yerelKoltuklar, uyari };
}
// END koltuk_plani_canli_birlesim

// BEGIN koltuk_plani_render
// Boş dizi için üçlü operatörle mesaj; aksi halde map+key ile Koltuk
// ızgarası üretilir. "Başkası aldı" uyarısı varsa ızgaranın üstünde
// kısaca gösterilir.
export function KoltukPlani({ koltuklar, canliMesaj }: KoltukPlaniProps) {
  const { yerelKoltuklar, uyari } = useCanliKoltukListesi(koltuklar, canliMesaj);

  return (
    <div>
      {uyari && <p className="koltuk-uyari">{uyari}</p>}
      {yerelKoltuklar.length === 0 ? (
        <p>Bu etkinlik için koltuk tanımlı değil.</p>
      ) : (
        <div className="koltuk-plani">
          {yerelKoltuklar.map((koltuk) => (
            <Koltuk key={koltuk.id} koltuk={koltuk} />
          ))}
        </div>
      )}
    </div>
  );
}
// END koltuk_plani_render
