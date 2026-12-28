"""Kimlik servisi - kayit ve giris is kurallarini uygular.

`giris_yap` BASARISIZ oldugunda bilerek bir `AlanHatasi` DEGIL, dogrudan
`HTTPException(401)` firlatir (bkz. "Kapsam ve hedefler" karari): kimlik
dogrulama HTTP'nin kendisine ozgu bir kavramdir ("sen kimsin" sorusu), bir
"alan kurali" degildir - `app/bagimliliklar.py`'deki `get_current_user`'in
ayni gerekcesiyle tutarli.
"""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.depo.kullanici_depo import KullaniciDeposu
from app.gunluk import logger
from app.guvenlik import sifre_dogrula, sifre_ozetle, token_uret
from app.hatalar import KullaniciAdiCakismasiHatasi
from app.modeller import Kullanici, KullaniciKayit


# BEGIN kimlik_servisi_sinifi
class KimlikServisi:
    """Kayit/giris is kurallarini uygular; bir `KullaniciDeposu` VE (commit/
    rollback icin) bir `db: Session` alir."""

    def __init__(self, kullanici_depo: KullaniciDeposu, db: Session) -> None:
        self.kullanici_depo = kullanici_depo
        self.db = db
# END kimlik_servisi_sinifi

    # BEGIN kimlik_servisi_kayit
    def kayit_ol(self, veri: KullaniciKayit) -> Kullanici:
        """Sifreyi `bcrypt` ile ozetleyip yeni bir kullanici satiri ekler;
        kullanici adi ZATEN VARSA veritabaninin `UNIQUE` kisiti bir
        `IntegrityError` firlatir, bu da `KullaniciAdiCakismasiHatasi`'ye
        cevrilir (Hf.8 Unite 4'un `IntegrityError` -> `409` deseninin
        tekrarudir, yalniz artik bir `AlanHatasi` firlatilir)."""
        sifre_ozeti = sifre_ozetle(veri.sifre)
        try:
            kullanici = self.kullanici_depo.ekle(veri, sifre_ozeti)
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise KullaniciAdiCakismasiHatasi(
                "Bu kullanıcı adı zaten kayıtlı"
            ) from None
        return kullanici
    # END kimlik_servisi_kayit

    # BEGIN kimlik_servisi_giris
    def giris_yap(self, kullanici_adi: str, sifre: str) -> str:
        kimlik_dogrulama_hatasi = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kullanıcı adı ya da şifre hatalı",
            headers={"WWW-Authenticate": "Bearer"},
        )
        kullanici_db = self.kullanici_depo.kullanici_adiyla_getir(kullanici_adi)
        if kullanici_db is None or not sifre_dogrula(
            sifre, kullanici_db.sifre_ozeti
        ):
            logger.warning(
                "basarisiz giris denemesi",
                extra={"event": "guvenlik_olayi", "tur": "basarisiz_giris"},
            )
            raise kimlik_dogrulama_hatasi
        return token_uret(kullanici_db)
    # END kimlik_servisi_giris
