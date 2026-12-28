"""Etkinlik/Koltuk/Bilet için Pydantic modelleri.

Tüm modeller ortak bir KamelModel taban sınıfından türer: Python
tarafında alan adları snake_case yazılır (PEP 8), ama JSON'a
serileştirilirken/JSON'dan okunurken camelCase takma adlar (alias)
kullanılır - Hf.3'ün TS arayüzleriyle birebir aynı JSON sözleşmesi.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

# BEGIN model_taban_sinifi
class KamelModel(BaseModel):
    """snake_case Python alanlarını camelCase JSON'a bağlayan taban sınıf."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
# END model_taban_sinifi


# BEGIN kullanici_modelleri
class KullaniciKayit(KamelModel):
    """`POST /auth/kayit` gövdesi - şifre burada YALNIZCA bu istekte GEÇİCİ
    olarak var olur, hiçbir yerde düz metin SAKLANMAZ.

    `sifre` alanının üst sınırı (72) KEYFİ DEĞİLDİR: `bcrypt` girdinin
    yalnızca ilk 72 baytını dikkate alır (bkz. `app/guvenlik.py`
    `sifre_ozetle` dikkat notu); bu sınırın Pydantic düzeyinde de
    ZORLANMASI, sessizce kesilen bir şifreyle kullanıcıyı YANILTMAZ.
    """

    kullanici_adi: str = Field(min_length=3, max_length=50)
    eposta: str = Field(min_length=1)
    sifre: str = Field(min_length=8, max_length=72)


class Kullanici(KamelModel):
    """Sunucunun döndürdüğü kullanıcı nesnesi - `sifreOzeti` alanı ASLA
    yer ALMAZ, sunucu bu alanı hiçbir cevapta döndürmez."""

    id: int
    kullanici_adi: str
    eposta: str
    rol: Literal["musteri", "yonetici"]
    olusturma_zamani: str
# END kullanici_modelleri


# BEGIN token_modeli
class Token(BaseModel):
    """`POST /auth/token` cevabı - `KamelModel`'DEN TÜREMEZ: OAuth2/RFC 6749
    standardının ve `/docs`'un Authorize butonunun BEKLEDİĞİ `access_token`/
    `token_type` alan adlarını (snake_case) AYNEN kullanır; projenin
    camelCase kararının (Hf.6) bilinçli, TEK istisnasıdır."""

    access_token: str
    token_type: str = "bearer"
# END token_modeli


# BEGIN etkinlik_modelleri
class EtkinlikOlustur(KamelModel):
    """İstemcinin gönderdiği, henüz id'si olmayan etkinlik verisi.

    `baslik` alanına bir üst sınır (200) KOYMAK bir GİRDİ hijyeni
    önlemidir (saldırı yüzeyini küçültür); bu, XSS'e karşı TEK BAŞINA
    YETERLİ bir savunma DEĞİLDİR (kısa bir payload da zararlı olabilir);
    asıl XSS savunması React'in çıktı kaçışlamasıdır (bkz. ders notu
    Ünite 2).
    """

    baslik: str = Field(min_length=1, max_length=200)
    tarih: str
    mekan: str = Field(min_length=1)
    kapasite: int = Field(gt=0)
    bilet_fiyati: float = Field(gt=0)


class Etkinlik(EtkinlikOlustur):
    """Sunucunun döndürdüğü, kimliği atanmış tam etkinlik nesnesi.

    `koltuk_sayisi` (Hf.15, Ünite 4'ün N+1 çözümünün sonucu): depo
    katmanında bir toplama sorgusuyla hesaplanır, `orm_modeller.py`'deki
    `EtkinlikDB`'de yeni bir sütun DEĞİLDİR - hem liste hem tekil uç
    noktada görünür.
    """

    id: int
    koltuk_sayisi: int
# END etkinlik_modelleri


# BEGIN etkinlik_sayfasi_modeli
class EtkinlikSayfasi(KamelModel):
    """`GET /etkinlikler` cevabının sayfalama zarfı (Hf.8'den beri yarım
    kalan sayfalama sözleşmesini tamamlar, bkz. ders notu Ünite 4).

    `sonraki_sayfa`, istemcinin `sayfa * boyut < toplam` hesabını kendisi
    tekrarlamasına gerek kalmadan "bir sonraki sayfa var mı" sorusuna
    doğrudan cevap verir.
    """

    ogeler: list[Etkinlik]
    toplam: int
    sayfa: int
    boyut: int
    sonraki_sayfa: bool
# END etkinlik_sayfasi_modeli


# BEGIN koltuk_modelleri
KoltukDurumu = Literal["bos", "secili", "dolu"]


class KoltukOlustur(KamelModel):
    """İstemcinin gönderdiği, henüz id'si/durumu olmayan koltuk verisi."""

    sira: int = Field(gt=0)
    koltuk_no: int = Field(gt=0)


class Koltuk(KoltukOlustur):
    """Sunucunun döndürdüğü, kimliği ve durumu atanmış tam koltuk nesnesi."""

    id: int
    etkinlik_id: int
    durum: KoltukDurumu = "bos"


class KoltukGuncelle(KamelModel):
    """PATCH /koltuklar/{id} gövdesi - yalnızca durum alanı değişir."""

    durum: KoltukDurumu
# END koltuk_modelleri


# BEGIN bilet_modelleri
BiletDurumu = Literal["olusturuldu", "iptal"]


class BiletOlustur(KamelModel):
    """İstemcinin gönderdiği, henüz id'si/zaman damgası olmayan bilet
    verisi - `kullaniciAdi` alanı YOKTUR, kimin adına bilet açılacağı
    oturumdaki kullanıcıdan (token) gelir."""

    koltuk_id: int


class Bilet(BiletOlustur):
    """Sunucunun döndürdüğü, kimliği ve satın alma zamanı atanmış tam bilet."""

    id: int
    kullanici_id: int
    satin_alma_zamani: str
    durum: BiletDurumu = "olusturuldu"
# END bilet_modelleri
