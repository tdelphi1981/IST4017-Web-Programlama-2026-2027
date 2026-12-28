"""Koltuk kayitlari icin depo - Hf.8-14'un tek `Depo` sinifindan bolunur."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeller import Koltuk, KoltukDurumu, KoltukOlustur
from app.orm_modeller import KoltukDB


# BEGIN koltuk_depo_sinifi
class KoltukDeposu:
    """Koltuk kayitlarini bir SQLAlchemy `Session`'i uzerinden yonetir."""

    def __init__(self, db: Session) -> None:
        self.db = db
# END koltuk_depo_sinifi

    # BEGIN koltuk_depo_metotlari
    # BEGIN koltuk_depo_getir_listele
    def getir(self, koltuk_id: int) -> Koltuk | None:
        koltuk_db = self.db.get(KoltukDB, koltuk_id)
        if koltuk_db is None:
            return None
        return Koltuk.model_validate(koltuk_db, from_attributes=True)

    def listele(
        self, etkinlik_id: int, durum: KoltukDurumu | None = None
    ) -> list[Koltuk]:
        stmt = select(KoltukDB).where(KoltukDB.etkinlik_id == etkinlik_id)
        if durum is not None:
            stmt = stmt.where(KoltukDB.durum == durum)
        koltuklar_db = self.db.execute(stmt).scalars().all()
        return [Koltuk.model_validate(k, from_attributes=True) for k in koltuklar_db]
    # END koltuk_depo_getir_listele

    # BEGIN koltuk_depo_ekle
    def ekle(self, etkinlik_id: int, veri: KoltukOlustur) -> Koltuk:
        koltuk_db = KoltukDB(
            etkinlik_id=etkinlik_id, durum="bos", **veri.model_dump()
        )
        self.db.add(koltuk_db)
        self.db.flush()
        self.db.refresh(koltuk_db)
        return Koltuk.model_validate(koltuk_db, from_attributes=True)
    # END koltuk_depo_ekle

    # BEGIN koltuk_depo_guncelle_sil
    def durum_guncelle(self, koltuk_id: int, durum: KoltukDurumu) -> Koltuk | None:
        koltuk_db = self.db.get(KoltukDB, koltuk_id)
        if koltuk_db is None:
            return None
        koltuk_db.durum = durum
        self.db.flush()
        self.db.refresh(koltuk_db)
        return Koltuk.model_validate(koltuk_db, from_attributes=True)

    def sil(self, koltuk_id: int) -> bool:
        koltuk_db = self.db.get(KoltukDB, koltuk_id)
        if koltuk_db is None:
            return False
        self.db.delete(koltuk_db)
        self.db.flush()
        return True
    # END koltuk_depo_guncelle_sil
    # END koltuk_depo_metotlari
