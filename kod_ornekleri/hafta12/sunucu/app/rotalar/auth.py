"""Kayıt/giriş rotaları — kimlik doğrulamanın (authentication) giriş kapısı."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.guvenlik import sifre_dogrula, sifre_ozetle, token_uret
from app.gunluk import logger
from app.hiz_siniri import hiz_sinirlayici
from app.modeller import Kullanici, KullaniciKayit, Token
from app.orm_modeller import KullaniciDB
from app.veritabani import get_db

# BEGIN auth_router
router = APIRouter(prefix="/auth", tags=["auth"])
# END auth_router


# BEGIN auth_kayit
@router.post("/kayit", response_model=Kullanici, status_code=201)
def auth_kayit(veri: KullaniciKayit, db: Session = Depends(get_db)) -> Kullanici:
    """Şifreyi `bcrypt` ile özetleyip yeni bir `KullaniciDB` satırı ekler.

    `kullanici_adi` ZATEN VARSA veritabanının `UNIQUE` kısıtı bir
    `IntegrityError` fırlatır — bu Hf.8 Ünite 4'ün `IntegrityError` → `409`
    çevirme deseninin TEKRARIDIR.
    """
    kullanici_db = KullaniciDB(
        kullanici_adi=veri.kullanici_adi,
        eposta=veri.eposta,
        sifre_ozeti=sifre_ozetle(veri.sifre),
        rol="musteri",
        olusturma_zamani=datetime.now().isoformat(),
    )
    db.add(kullanici_db)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu kullanıcı adı zaten kayıtlı",
        ) from None
    db.refresh(kullanici_db)
    return Kullanici.model_validate(kullanici_db, from_attributes=True)
# END auth_kayit


# BEGIN token_al
@router.post("/token", response_model=Token, dependencies=[Depends(hiz_sinirlayici)])
def auth_token(
    form_verisi: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token:
    """`OAuth2PasswordRequestForm`'dan `username`/`password` okur (OAuth2
    standardının alan adları — bizim `kullaniciAdi` alan adımız DEĞİL,
    form-encoded gövde JSON DEĞİL).

    `Depends(hiz_sinirlayici)` bu rotayı kaba kuvvet denemelerine karşı
    sabit pencereli bir sayaçla SINIRLAR (Ünite 3); başarısız bir giriş
    denemesi AYRICA bir denetim izi (audit trail) satırı olarak günlüğe
    yazılır — şifrenin KENDİSİ ASLA loglanmaz, yalnızca kullanıcı adı BİLE
    değil (Ünite 4).
    """
    kimlik_dogrulama_hatasi = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Kullanıcı adı ya da şifre hatalı",
        headers={"WWW-Authenticate": "Bearer"},
    )
    stmt = select(KullaniciDB).where(KullaniciDB.kullanici_adi == form_verisi.username)
    kullanici = db.execute(stmt).scalar_one_or_none()
    # BEGIN token_al_basarisiz_giris
    if kullanici is None or not sifre_dogrula(
        form_verisi.password, kullanici.sifre_ozeti
    ):
        logger.warning(
            "basarisiz giris denemesi",
            extra={"event": "guvenlik_olayi", "tur": "basarisiz_giris"},
        )
        raise kimlik_dogrulama_hatasi
    # END token_al_basarisiz_giris

    return Token(access_token=token_uret(kullanici))
# END token_al
