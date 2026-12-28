"""Bilet servisi - koltuk rezervasyonu is kuralini uygular, transaction
sinirini belirler, olay yayinlar.
"""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.depo.bilet_depo import BiletDeposu
from app.depo.koltuk_depo import KoltukDeposu
from app.hatalar import (
    BiletBulunamadiHatasi,
    KoltukBulunamadiHatasi,
    KoltukDoluHatasi,
    YetkisizIslemHatasi,
)
from app.modeller import Bilet
from app.orm_modeller import KullaniciDB
from app.ws.mesajlar import KoltukGuncellendiMesaji
from app.ws.yonetici import BaglantiYoneticisi


# BEGIN bilet_servisi_sinifi
class BiletServisi:
    """Bilet is kurallarini uygular; iki depo (`bilet_depo`, `koltuk_depo`),
    (commit/rollback icin) bir `db: Session` VE (olay yayini icin) WS
    baglanti yoneticisini alir."""

    def __init__(
        self,
        bilet_depo: BiletDeposu,
        koltuk_depo: KoltukDeposu,
        db: Session,
        yonetici: BaglantiYoneticisi,
    ) -> None:
        self.bilet_depo = bilet_depo
        self.koltuk_depo = koltuk_depo
        self.db = db
        self.yonetici = yonetici
# END bilet_servisi_sinifi

    def getir(self, bilet_id: int) -> Bilet:
        bilet = self.bilet_depo.getir(bilet_id)
        if bilet is None:
            raise BiletBulunamadiHatasi("Bilet bulunamadı")
        return bilet

    def listele(self) -> list[Bilet]:
        """TUM biletleri doner (yalnizca yonetici, bkz. `GET /biletler`)."""
        return self.bilet_depo.listele()

    def kullaniciya_gore_listele(self, kullanici_id: int) -> list[Bilet]:
        """Giris yapmis kullanicinin YALNIZ KENDI biletlerini doner (bkz.
        `GET /biletlerim`)."""
        return self.bilet_depo.kullaniciya_gore_listele(kullanici_id)

    # BEGIN bilet_servisi_olustur
    async def bilet_olustur(self, koltuk_id: int, kullanici_id: int) -> Bilet:
        """(a) koltuk_depo.getir - YOKSA `KoltukBulunamadiHatasi`; (b)
        koltuk.durum == 'dolu' ise `KoltukDoluHatasi`; (c) koltuk_depo.
        durum_guncelle(...) + bilet_depo.ekle(...); (d) `db.commit()`
        (basarisizsa `IntegrityError` yakalanir, `KoltukDoluHatasi`'ye
        cevrilir - kismi UNIQUE indeksin ikinci savunma katmani aynen
        korunur); (e) `await yonetici.yayinla(...)`; (f) olusturulan
        `Bilet`'i doner. Router bu donus degerini alip `background_tasks.
        add_task(bildirim_gonder, ...)` cagirir.
        """
        # BEGIN bilet_servisi_dogrula_commit
        koltuk = self.koltuk_depo.getir(koltuk_id)
        if koltuk is None:
            raise KoltukBulunamadiHatasi("Koltuk bulunamadı")
        if koltuk.durum == "dolu":
            raise KoltukDoluHatasi("Bu koltuk zaten satılmış")

        try:
            self.koltuk_depo.durum_guncelle(koltuk_id, "dolu")
            bilet = self.bilet_depo.ekle(koltuk_id, kullanici_id)
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise KoltukDoluHatasi("Bu koltuk zaten satılmış") from None
        # END bilet_servisi_dogrula_commit

        # BEGIN bilet_servisi_yayinla_don
        await self.yonetici.yayinla(
            koltuk.etkinlik_id,
            KoltukGuncellendiMesaji(
                tip="koltuk_guncellendi", koltuk_id=koltuk.id, durum="dolu"
            ).model_dump(by_alias=True),
        )
        return bilet
        # END bilet_servisi_yayinla_don
    # END bilet_servisi_olustur

    # BEGIN bilet_servisi_iptal_et
    def iptal_et(self, bilet_id: int, giris_yapan: KullaniciDB) -> None:
        """Sahiplik kontrolu: bilet BULUNUR, `kullanici_id` giris yapan
        kullaniciyla ESLESMIYORSA `YetkisizIslemHatasi` ("bu bilet SENIN
        degil") - rol farki gozetmeksizin (admin override YOK, Hf.6-14'ten
        degismeyen kural) herkese ayni kural uygulanir."""
        bilet = self.bilet_depo.getir(bilet_id)
        if bilet is None:
            raise BiletBulunamadiHatasi("Bilet bulunamadı")
        if bilet.kullanici_id != giris_yapan.id:
            raise YetkisizIslemHatasi("Bu bilet size ait değil")
        self.bilet_depo.iptal_et(bilet_id)
        self.koltuk_depo.durum_guncelle(bilet.koltuk_id, "bos")
        self.db.commit()
    # END bilet_servisi_iptal_et
