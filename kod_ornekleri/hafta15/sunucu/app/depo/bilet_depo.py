"""Bilet kayitlari icin depo - Hf.8-14'un tek `Depo` sinifindan bolunur.

Hf.8-14'teki `bilet_ekle` metodu koltuk kontrolunu (is kurali), transaction
sinirini (`commit`) VE `IntegrityError` yakalamayi tek bir metotta
topluyordu; bu hafta bu depo yalnizca satir EKLER/OKUR - koltuk kontrolu,
transaction siniri ve `IntegrityError` yakalama `app/servisler/
bilet_servisi.py`'ye tasinir (bkz. ders notu Unite 1).
"""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeller import Bilet
from app.orm_modeller import BiletDB


# BEGIN bilet_depo_sinifi
class BiletDeposu:
    """Bilet kayitlarini bir SQLAlchemy `Session`'i uzerinden yonetir."""

    def __init__(self, db: Session) -> None:
        self.db = db
# END bilet_depo_sinifi

    # BEGIN bilet_depo_metotlari
    def getir(self, bilet_id: int) -> Bilet | None:
        bilet_db = self.db.get(BiletDB, bilet_id)
        if bilet_db is None:
            return None
        return Bilet.model_validate(bilet_db, from_attributes=True)

    def listele(self) -> list[Bilet]:
        """TUM biletleri doner (yalnizca yonetici, bkz. `GET /biletler`)."""
        biletler_db = self.db.execute(select(BiletDB)).scalars().all()
        return [Bilet.model_validate(b, from_attributes=True) for b in biletler_db]

    def kullaniciya_gore_listele(self, kullanici_id: int) -> list[Bilet]:
        """Yalnizca bir kullanicinin biletlerini doner (bkz. `GET /biletlerim`)."""
        stmt = select(BiletDB).where(BiletDB.kullanici_id == kullanici_id)
        biletler_db = self.db.execute(stmt).scalars().all()
        return [Bilet.model_validate(b, from_attributes=True) for b in biletler_db]

    def ekle(self, koltuk_id: int, kullanici_id: int) -> Bilet:
        """`kullanici_id` GIRDIDEN degil, cagiran servisin oturumdaki
        kullanicidan aldigi degerdir. Bu metot `db.flush()` cagirir - eger
        kismi `UNIQUE` indeks (`orm_aktif_koltuk_indeksi`) ihlal edilirse
        bir `IntegrityError` BURADA (flush sirasinda) firlar; bunu
        yakalayip `KoltukDoluHatasi`'ye cevirmek servisin isidir."""
        bilet_db = BiletDB(
            koltuk_id=koltuk_id,
            kullanici_id=kullanici_id,
            satin_alma_zamani=datetime.now().isoformat(),
            durum="olusturuldu",
        )
        self.db.add(bilet_db)
        self.db.flush()
        self.db.refresh(bilet_db)
        return Bilet.model_validate(bilet_db, from_attributes=True)

    def iptal_et(self, bilet_id: int) -> Bilet | None:
        """Bileti iptal eder (satiri SILMEZ, `durum='iptal'` yapar); ilgili
        koltugun bosaltilmasi servisin sorumlulugundadir (iki ayri
        varligin guncellenmesi, tek bir depo metodunun degil, transaction
        sinirini belirleyen servisin isidir)."""
        bilet_db = self.db.get(BiletDB, bilet_id)
        if bilet_db is None:
            return None
        bilet_db.durum = "iptal"
        self.db.flush()
        self.db.refresh(bilet_db)
        return Bilet.model_validate(bilet_db, from_attributes=True)
    # END bilet_depo_metotlari
