"""Kullanici kayitlari icin depo - Hf.8-14'un tek `Depo` sinifindan bolunur.

Not: kimlik dogrulama (token cozme/uretme) HALA `app/guvenlik.py`'nin saf
fonksiyonlariyla yapilir, bu katman degismez; bu depo yalnizca `kullanicilar`
tablosuna erisimi tasir (bkz. `app/bagimliliklar.py` `get_current_user`).
"""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeller import Kullanici, KullaniciKayit
from app.orm_modeller import KullaniciDB


# BEGIN kullanici_depo_sinifi
class KullaniciDeposu:
    """Kullanici kayitlarini bir SQLAlchemy `Session`'i uzerinden yonetir."""

    def __init__(self, db: Session) -> None:
        self.db = db
# END kullanici_depo_sinifi

    # BEGIN kullanici_depo_metotlari
    def kullanici_adiyla_getir(self, kullanici_adi: str) -> KullaniciDB | None:
        """Giris (token) akisinda sifre ozetiyle karsilastirma yapabilmek
        icin ham `KullaniciDB` ORM nesnesini doner (Pydantic'e cevirmez)."""
        stmt = select(KullaniciDB).where(KullaniciDB.kullanici_adi == kullanici_adi)
        return self.db.execute(stmt).scalar_one_or_none()

    def ekle(self, veri: KullaniciKayit, sifre_ozeti: str) -> Kullanici:
        kullanici_db = KullaniciDB(
            kullanici_adi=veri.kullanici_adi,
            eposta=veri.eposta,
            sifre_ozeti=sifre_ozeti,
            rol="musteri",
            olusturma_zamani=datetime.now().isoformat(),
        )
        self.db.add(kullanici_db)
        self.db.flush()
        self.db.refresh(kullanici_db)
        return Kullanici.model_validate(kullanici_db, from_attributes=True)
    # END kullanici_depo_metotlari
