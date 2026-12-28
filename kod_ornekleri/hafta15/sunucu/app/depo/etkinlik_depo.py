"""Etkinlik kayitlari icin depo - Hf.8-14'un tek `Depo` sinifindan bolunur.

`EtkinlikDeposu` yalnizca sorgu/ekleme/guncelleme/silme metotlari sunar;
hicbir metot `db.commit()` cagirmaz (transaction siniri
`app/servisler/etkinlik_servisi.py`'dedir, bkz. ders notu Unite 1).
"""

from typing import Literal

from sqlalchemy import func, select
from sqlalchemy.orm import InstrumentedAttribute, Session

from app.modeller import Etkinlik, EtkinlikOlustur
from app.orm_modeller import EtkinlikDB, KoltukDB


# BEGIN depo_siralama_beyaz_listesi
# `?sirala=` sorgu parametresinin ulasabilecegi TEK yol bu sozluktur; bir
# kullanici girdisi hicbir zaman dogrudan `order_by()`'a bir ham string
# olarak gecirilmez; yalnizca bu onceden tanimli sutun nesnelerinden biri
# secilebilir (bkz. ders notu Unite 4).
SIRALAMA_ALANLARI: dict[str, InstrumentedAttribute] = {
    "tarih": EtkinlikDB.tarih,
    "baslik": EtkinlikDB.baslik,
}
# END depo_siralama_beyaz_listesi


def _etkinlik_olustur(etkinlik_db: EtkinlikDB, koltuk_sayisi: int) -> Etkinlik:
    """Bir `EtkinlikDB` satirini, ayrica hesaplanmis koltuk sayisiyla
    birlikte, disari donen bir `Etkinlik` nesnesine cevirir."""
    return Etkinlik(
        id=etkinlik_db.id,
        baslik=etkinlik_db.baslik,
        tarih=etkinlik_db.tarih,
        mekan=etkinlik_db.mekan,
        kapasite=etkinlik_db.kapasite,
        bilet_fiyati=etkinlik_db.bilet_fiyati,
        koltuk_sayisi=koltuk_sayisi,
    )


# BEGIN etkinlik_depo_sinifi
class EtkinlikDeposu:
    """Etkinlik kayitlarini bir SQLAlchemy `Session`'i uzerinden yonetir."""

    def __init__(self, db: Session) -> None:
        self.db = db
# END etkinlik_depo_sinifi

    def _koltuk_sayisi(self, etkinlik_id: int) -> int:
        stmt = select(func.count(KoltukDB.id)).where(
            KoltukDB.etkinlik_id == etkinlik_id
        )
        return self.db.execute(stmt).scalar_one()

    # BEGIN etkinlik_depo_listele_sayfali
    def listele_sayfali(
        self,
        sayfa: int = 1,
        boyut: int = 20,
        mekan: str | None = None,
        sirala: Literal["tarih", "baslik"] = "tarih",
    ) -> tuple[list[Etkinlik], int]:
        """Sayfali etkinlik listesini VE toplam eslesen kayit sayisini,
        etkinlik basina koltuk sayisiyla birlikte doner.

        N+1'in cozumu burada yasar: `func.count(KoltukDB.id)` + `group_by`
        ile HER etkinligin koltuk sayisi, Python tarafinda tek bir `len()`
        bile calismadan, veritabaninin kendisine SAYDIRILIR - tek sorguda
        TUM sayfa icin. Toplam sayi icin AYRI, ikinci bir toplama sorgusu
        gerekir (sayfalama disi TUM eslesen kayitlarin sayisi); TOPLAM sorgu
        sayisi etkinlik sayisindan BAGIMSIZ, sabit: 2 (bkz. tests/test_n1.py).

        ipucu: tum koltuklarin (her koltugun sira/no/durum bilgisi)
        GEREKTIGI bir senaryoda `selectinload(EtkinlikDB.koltuklar)`
        (Hf.8) dogru secim olurdu; burada yalnizca bir SAYI gerektigi icin
        toplama sorgusu hem az veri tasir hem Python tarafinda ek bir
        dongu gerektirmez.
        """
        # BEGIN etkinlik_depo_listele_sayfali_sorgular
        satir_stmt = (
            select(EtkinlikDB, func.count(KoltukDB.id))
            .outerjoin(KoltukDB, KoltukDB.etkinlik_id == EtkinlikDB.id)
            .group_by(EtkinlikDB.id)
            .order_by(SIRALAMA_ALANLARI[sirala])
        )
        toplam_stmt = select(func.count(EtkinlikDB.id))
        if mekan is not None:
            satir_stmt = satir_stmt.where(EtkinlikDB.mekan == mekan)
            toplam_stmt = toplam_stmt.where(EtkinlikDB.mekan == mekan)
        satir_stmt = satir_stmt.limit(boyut).offset((sayfa - 1) * boyut)
        # END etkinlik_depo_listele_sayfali_sorgular

        # BEGIN etkinlik_depo_listele_sayfali_calistir
        satirlar = self.db.execute(satir_stmt).all()
        etkinlikler = [_etkinlik_olustur(e, sayi) for e, sayi in satirlar]
        toplam = self.db.execute(toplam_stmt).scalar_one()
        return etkinlikler, toplam
        # END etkinlik_depo_listele_sayfali_calistir
    # END etkinlik_depo_listele_sayfali

    # BEGIN etkinlik_depo_crud
    def getir(self, etkinlik_id: int) -> Etkinlik | None:
        """Tekil kayitta N+1 riski yoktur - tek bir etkinlik icin zaten
        tek sorgu calisir; ayni toplama deseni burada da kullanilir."""
        stmt = (
            select(EtkinlikDB, func.count(KoltukDB.id))
            .outerjoin(KoltukDB, KoltukDB.etkinlik_id == EtkinlikDB.id)
            .where(EtkinlikDB.id == etkinlik_id)
            .group_by(EtkinlikDB.id)
        )
        satir = self.db.execute(stmt).first()
        if satir is None:
            return None
        etkinlik_db, koltuk_sayisi = satir
        return _etkinlik_olustur(etkinlik_db, koltuk_sayisi)

    def ekle(self, veri: EtkinlikOlustur) -> Etkinlik:
        etkinlik_db = EtkinlikDB(**veri.model_dump())
        self.db.add(etkinlik_db)
        self.db.flush()
        self.db.refresh(etkinlik_db)
        return _etkinlik_olustur(etkinlik_db, 0)

    def guncelle(self, etkinlik_id: int, veri: EtkinlikOlustur) -> Etkinlik | None:
        etkinlik_db = self.db.get(EtkinlikDB, etkinlik_id)
        if etkinlik_db is None:
            return None
        for alan, deger in veri.model_dump().items():
            setattr(etkinlik_db, alan, deger)
        self.db.flush()
        self.db.refresh(etkinlik_db)
        return _etkinlik_olustur(etkinlik_db, self._koltuk_sayisi(etkinlik_id))

    def sil(self, etkinlik_id: int) -> str:
        """Etkinligi SILER (cascade) ya da neden silinemedigini bildirir.

        Donus: `"silindi"` | `"bulunamadi"` | `"aktif_bilet_var"`. Bagli
        koltuklardan HERHANGI BIRININ aktif (`durum='olusturuldu'`) bir
        bileti varsa silme REDDEDILIR; yoksa `relationship`'teki
        `cascade="all, delete-orphan"` sayesinde bagli TUM koltuklar (ve
        varsa iptal edilmis biletleri) OTOMATIK olarak kademeli silinir.
        """
        etkinlik_db = self.db.get(EtkinlikDB, etkinlik_id)
        if etkinlik_db is None:
            return "bulunamadi"

        aktif_bilet_var = any(
            bilet.durum == "olusturuldu"
            for koltuk in etkinlik_db.koltuklar
            for bilet in koltuk.biletler
        )
        if aktif_bilet_var:
            return "aktif_bilet_var"

        self.db.delete(etkinlik_db)
        self.db.flush()
        return "silindi"
    # END etkinlik_depo_crud
