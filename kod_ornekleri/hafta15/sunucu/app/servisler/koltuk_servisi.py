"""Koltuk servisi - is kurallarini uygular, transaction sinirini belirler,
olay yayinlar.

Bir etkinligin var olup olmadigini kontrol etmek `KoltukServisi`'nin degil,
`EtkinlikServisi`'nin sorumlulugudur - `app/rotalar/koltuklar.py` koltuk
olusturma/listeleme rotalarinda ONCE `etkinlik_servisi.getir(...)`'i (yoksa
`EtkinlikBulunamadiHatasi` firlatir), SONRA bu servisi cagirir; bu, "her
servis yalnizca KENDI varliginin is kurallarini bilir" ayriminin dogal
sonucudur.
"""

from sqlalchemy.orm import Session

from app.depo.koltuk_depo import KoltukDeposu
from app.hatalar import KoltukBulunamadiHatasi
from app.modeller import Koltuk, KoltukDurumu, KoltukOlustur
from app.ws.mesajlar import KoltukGuncellendiMesaji
from app.ws.yonetici import BaglantiYoneticisi


# BEGIN koltuk_servisi_sinifi
class KoltukServisi:
    """Koltuk is kurallarini uygular; bir `KoltukDeposu`, (commit/rollback
    icin) bir `db: Session` VE (olay yayini icin) WS baglanti yoneticisini
    alir."""

    def __init__(
        self, koltuk_depo: KoltukDeposu, db: Session, yonetici: BaglantiYoneticisi
    ) -> None:
        self.koltuk_depo = koltuk_depo
        self.db = db
        self.yonetici = yonetici
# END koltuk_servisi_sinifi

    def getir(self, koltuk_id: int) -> Koltuk:
        koltuk = self.koltuk_depo.getir(koltuk_id)
        if koltuk is None:
            raise KoltukBulunamadiHatasi("Koltuk bulunamadı")
        return koltuk

    def listele(self, etkinlik_id: int, durum: KoltukDurumu | None = None) -> list[Koltuk]:
        return self.koltuk_depo.listele(etkinlik_id, durum=durum)

    def ekle(self, etkinlik_id: int, veri: KoltukOlustur) -> Koltuk:
        koltuk = self.koltuk_depo.ekle(etkinlik_id, veri)
        self.db.commit()
        return koltuk

    def sil(self, koltuk_id: int) -> None:
        silindi = self.koltuk_depo.sil(koltuk_id)
        if not silindi:
            raise KoltukBulunamadiHatasi("Koltuk bulunamadı")
        self.db.commit()

    # BEGIN koltuk_servisi_durum_guncelle
    async def durum_guncelle(self, koltuk_id: int, yeni_durum: KoltukDurumu) -> Koltuk:
        """getir -> YOKSA `KoltukBulunamadiHatasi` -> guncelle -> `db.
        commit()` -> `await yonetici.yayinla(...)` (Hf.13'un "commit'ten
        SONRA yayinla" karari SIRALAMA olarak aynen korunur)."""
        koltuk = self.koltuk_depo.durum_guncelle(koltuk_id, yeni_durum)
        if koltuk is None:
            raise KoltukBulunamadiHatasi("Koltuk bulunamadı")
        self.db.commit()
        await self.yonetici.yayinla(
            koltuk.etkinlik_id,
            KoltukGuncellendiMesaji(
                tip="koltuk_guncellendi", koltuk_id=koltuk.id, durum=koltuk.durum
            ).model_dump(by_alias=True),
        )
        return koltuk
    # END koltuk_servisi_durum_guncelle
