"""Uygulama ayarları — `.env` dosyasından tip doğrulamalı okuma.

`pydantic-settings` Pydantic 2.x'te çekirdek paketten AYRILAN
`BaseSettings`'i sağlar; Hf.6'nın `BaseModel` alışkanlığının DOĞAL
devamıdır. `SECRET_KEY` gibi gizli bir değeri kaynak KODA GÖMMEK yerine
`.env` dosyasından okumak, bu dosyanın `git`'e ASLA COMMIT EDİLMEMESİYLE
(`.gitignore`) BİRLİKTE temel bir gizli bilgi hijyeni sağlar. Bu hafta
(Hf.12) bu sınıf GENİŞLER: sunucu kodu artık SABİT bir CORS listesi, TLS
sertifika yolu ya da hız/gövde sınırı sayısı TAŞIMAZ — her ortama göre
DEĞİŞEBİLECEK HER değer `.env`'den okunur.
"""

from functools import lru_cache
from typing import Annotated

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


# BEGIN ayarlar_sinifi
class Ayarlar(BaseSettings):
    """`.env` dosyasından (yoksa ortam değişkenlerinden) okunan ayarlar."""

    # BEGIN ayarlar_sinifi_alanlar
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # CORS_ORIGINS=http://localhost:5173 gibi virgülle ayrılmış TEK bir
    # metin olarak okunur (JSON dizisi yazmaya gerek yoktur); NoDecode,
    # pydantic-settings'in bu alanı JSON olarak ÇÖZMEYE ÇALIŞMASINI
    # engeller, aşağıdaki doğrulayıcı ham metni kendisi böler.
    cors_origins: Annotated[list[str], NoDecode] = ["http://localhost:5173"]
    ssl_keyfile: str | None = None
    ssl_certfile: str | None = None
    govde_boyutu_limiti_bayt: int = 1_000_000
    hiz_siniri_max_deneme: int = 5
    hiz_siniri_pencere_saniye: int = 60
    bildirim_klasoru: str = "bildirimler"
    # Hf.14: yerel geliştirmede WORKDIR'e bagli bir dosya (bilet.db);
    # compose'da bir dizin hedefli adlandirilmis hacme (/uygulama/veri/
    # bilet.db) tasinir - kod tek satir bile degismeden calisir, yalniz
    # bu deger .env/ortam degiskeninden farkli gelir.
    veritabani_yolu: str = "bilet.db"
    # END ayarlar_sinifi_alanlar

    @field_validator("cors_origins", mode="before")
    @classmethod
    def cors_origins_virgulle_ayir(cls, deger: str | list[str]) -> list[str]:
        if isinstance(deger, str):
            return [parca.strip() for parca in deger.split(",") if parca.strip()]
        return deger
# END ayarlar_sinifi


# BEGIN get_ayarlar_fonksiyonu
@lru_cache
def get_ayarlar() -> Ayarlar:
    """`Ayarlar`ı BİR KEZ oluşturup önbellekte tutar (her çağrıda `.env`
    dosyasını yeniden OKUMAZ)."""
    return Ayarlar()
# END get_ayarlar_fonksiyonu
