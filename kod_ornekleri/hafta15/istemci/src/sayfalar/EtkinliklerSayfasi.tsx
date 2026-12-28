import { useState } from 'react';
import { useVeri } from '@/ortak/hooks/useVeri.ts';
import { Yukleniyor } from '@/ortak/bilesenler/Yukleniyor.tsx';
import { HataMesaji } from '@/ortak/bilesenler/HataMesaji.tsx';
import type { Sayfa } from '@/ortak/tipler.ts';
import {
  etkinlikleriGetir,
  EtkinlikListesi,
  type Etkinlik,
} from '@/ozellikler/etkinlikler';

// BEGIN etkinlikler_sayfasi
// '/' rotası - useVeri<Sayfa<Etkinlik>> ile Hf.6'nın GET /etkinlikler'ini
// çeker; Hf.15'ten itibaren cevap ÇIPLAK bir dizi DEĞİL, bir sayfalama
// zarfıdır (`ogeler`/`toplam`/`sayfa`/`boyut`/`sonrakiSayfa`) - bu sayfa
// `.ogeler`'i OKUR VE `sonrakiSayfa` ile basit bir "daha fazla yükle"
// düğmesi sunar. Boş liste durumu EtkinlikListesi'nin KENDİ İÇİNDE
// (Hf.4'ten aynen) ele alınır ("Henüz etkinlik yok.").
export function EtkinliklerSayfasi() {
  const [boyut, setBoyut] = useState(20);

  const durum = useVeri<Sayfa<Etkinlik>>(
    (signal) => etkinlikleriGetir(undefined, boyut, signal),
    [boyut],
  );

  if (durum.tur === 'yukleniyor') {
    return <Yukleniyor />;
  }
  if (durum.tur === 'hata') {
    return <HataMesaji mesaj={durum.mesaj} />;
  }

  return (
    <section className="bolum">
      <h2>Etkinlikler</h2>
      <EtkinlikListesi etkinlikler={durum.veri.ogeler} />
      {durum.veri.sonrakiSayfa && (
        <button type="button" onClick={() => setBoyut((onceki) => onceki + 20)}>
          Daha fazla yükle
        </button>
      )}
    </section>
  );
}
// END etkinlikler_sayfasi
