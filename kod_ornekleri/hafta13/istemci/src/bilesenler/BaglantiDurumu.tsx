import type { BaglantiDurumu as BaglantiDurumuTipi } from '../hooks/useWebSocket.ts';

interface BaglantiDurumuProps {
  durum: BaglantiDurumuTipi;
}

const METIN: Record<BaglantiDurumuTipi, string> = {
  baglaniyor: 'Bağlanıyor…',
  bagli: 'Canlı',
  koptu: 'Bağlantı koptu, yeniden deneniyor…',
};

// BEGIN baglanti_durumu_bilesen
// useWebSocket'in durum'unu küçük, renkli bir gösterge (nokta + kısa
// metin) olarak render eder; kullanıcıya "canlı güncellemelerin çalışıp
// çalışmadığı" hakkında geri bildirim verir.
export function BaglantiDurumu({ durum }: BaglantiDurumuProps) {
  return (
    <p className={`baglanti-durumu baglanti-durumu--${durum}`}>
      <span className="baglanti-durumu__nokta" aria-hidden="true" />
      {METIN[durum]}
    </p>
  );
}
// END baglanti_durumu_bilesen
