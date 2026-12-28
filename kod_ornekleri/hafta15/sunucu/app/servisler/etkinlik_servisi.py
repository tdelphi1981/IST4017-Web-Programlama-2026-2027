"""Etkinlik servisi - is kurallarini uygular, transaction sinirini belirler.

HTTP'den, `Request`/`Response` nesnelerinden tamamen habersizdir - bir alan
kurali ihlal edildiginde dogrudan `HTTPException` degil, `app/hatalar.py`
icindeki bir `AlanHatasi` alt sinifi firlatir (bkz. ders notu Unite 1).
Yetki kontrolu ("kim yapabilir") burada DEGIL, router'daki
`Depends(get_current_admin)` icinde kalir; bu servis yalnizca "ne olabilir"
sorusuyla ilgilenir.
"""

from typing import Literal

from sqlalchemy.orm import Session

from app.depo.etkinlik_depo import EtkinlikDeposu
from app.hatalar import EtkinlikBulunamadiHatasi, EtkinlikSilinemezHatasi
from app.modeller import Etkinlik, EtkinlikOlustur, EtkinlikSayfasi


# BEGIN etkinlik_servisi_sinifi
class EtkinlikServisi:
    """Etkinlik is kurallarini uygular; bir `EtkinlikDeposu` VE (commit/
    rollback icin) bir `db: Session` alir."""

    def __init__(self, depo: EtkinlikDeposu, db: Session) -> None:
        self.depo = depo
        self.db = db
# END etkinlik_servisi_sinifi

    # BEGIN etkinlik_servisi_listele
    def listele(
        self,
        sayfa: int = 1,
        boyut: int = 20,
        mekan: str | None = None,
        sirala: Literal["tarih", "baslik"] = "tarih",
    ) -> EtkinlikSayfasi:
        """Sayfalama sozlesmesini TAMAMLAYAN zarfi (bkz. `app/modeller.py`
        `EtkinlikSayfasi`) uretir - depo katmani zaten toplam sayiyi VE
        koltuk sayilarini tek bir toplama sorgu cifti ile getirdigi icin
        bu metot yalnizca "bir sonraki sayfa var mi" hesabini ekler."""
        etkinlikler, toplam = self.depo.listele_sayfali(
            sayfa=sayfa, boyut=boyut, mekan=mekan, sirala=sirala
        )
        return EtkinlikSayfasi(
            ogeler=etkinlikler,
            toplam=toplam,
            sayfa=sayfa,
            boyut=boyut,
            sonraki_sayfa=sayfa * boyut < toplam,
        )
    # END etkinlik_servisi_listele

    def getir(self, etkinlik_id: int) -> Etkinlik:
        etkinlik = self.depo.getir(etkinlik_id)
        if etkinlik is None:
            raise EtkinlikBulunamadiHatasi("Etkinlik bulunamadı")
        return etkinlik

    def olustur(self, veri: EtkinlikOlustur) -> Etkinlik:
        etkinlik = self.depo.ekle(veri)
        self.db.commit()
        return etkinlik

    def guncelle(self, etkinlik_id: int, veri: EtkinlikOlustur) -> Etkinlik:
        etkinlik = self.depo.guncelle(etkinlik_id, veri)
        if etkinlik is None:
            raise EtkinlikBulunamadiHatasi("Etkinlik bulunamadı")
        self.db.commit()
        return etkinlik

    # BEGIN etkinlik_servisi_sil
    def sil(self, etkinlik_id: int) -> None:
        """Satilmis (aktif) bileti olan bir etkinlik silinemez - depo
        bunu bir string koduyla bildirir, servis bu kodu bir alan hatasina
        cevirir (depo hicbir istisna firlatmaz, yalnizca durum bildirir)."""
        sonuc = self.depo.sil(etkinlik_id)
        if sonuc == "bulunamadi":
            raise EtkinlikBulunamadiHatasi("Etkinlik bulunamadı")
        if sonuc == "aktif_bilet_var":
            raise EtkinlikSilinemezHatasi(
                "Bu etkinliğin satılmış biletleri var, önce iptal edilmelidir"
            )
        self.db.commit()
    # END etkinlik_servisi_sil
