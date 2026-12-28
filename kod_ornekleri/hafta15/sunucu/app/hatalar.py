"""Alan hatalari (domain exceptions).

Bir servis metodu bir is kuralini (ornegin "koltuk zaten dolu") ihlal eden
bir durumla karsilastiginda, dogrudan bir `HTTPException` degil, bu
moduldeki `AlanHatasi` alt siniflarindan birini firlatir. Servis katmani bu
sayede HTTP'den tamamen habersiz kalir; hatayi bir HTTP durum koduna
cevirme isi `app/hata_isleyici.py`'deki merkezi `alan_hatasi_isleyici`
fonksiyonuna aittir (bkz. ders notu Unite 1/3).
"""


# BEGIN alan_hatasi_taban_sinifi
class AlanHatasi(Exception):
    """Tum alan hatalarinin turedigi taban sinif.

    `durum_kodu`: bu hatanin HTTP'ye cevrilecegi durum kodu (servis kodu
    bunu kullanmaz, yalnizca merkezi hata isleyici okur); `kod`: makine
    okunabilir, sabit bir metin (ornek: "koltuk_dolu"); `mesaj`: kullaniciya
    gosterilebilir, insan tarafindan okunabilir bir cumle.
    """

    durum_kodu: int = 400
    kod: str = "alan_hatasi"

    def __init__(self, mesaj: str) -> None:
        super().__init__(mesaj)
        self.mesaj = mesaj
# END alan_hatasi_taban_sinifi


# BEGIN bulunamadi_hatalari
class EtkinlikBulunamadiHatasi(AlanHatasi):
    """Verilen kimlikte bir etkinlik bulunamadiginda firlatilir."""

    durum_kodu = 404
    kod = "etkinlik_bulunamadi"


class KoltukBulunamadiHatasi(AlanHatasi):
    """Verilen kimlikte bir koltuk bulunamadiginda firlatilir."""

    durum_kodu = 404
    kod = "koltuk_bulunamadi"


class BiletBulunamadiHatasi(AlanHatasi):
    """Verilen kimlikte bir bilet bulunamadiginda firlatilir."""

    durum_kodu = 404
    kod = "bilet_bulunamadi"
# END bulunamadi_hatalari


# BEGIN catisma_hatalari
class KoltukDoluHatasi(AlanHatasi):
    """Zaten dolu bir koltuk icin ikinci bir rezervasyon denendiginde firlatilir."""

    durum_kodu = 409
    kod = "koltuk_dolu"


class EtkinlikSilinemezHatasi(AlanHatasi):
    """Satilmis (aktif) bileti olan bir etkinlik silinmeye calisildiginda firlatilir."""

    durum_kodu = 409
    kod = "etkinlik_silinemez"


class KullaniciAdiCakismasiHatasi(AlanHatasi):
    """Kayit sirasinda zaten alinmis bir kullanici adi kullanildiginda firlatilir."""

    durum_kodu = 409
    kod = "kullanici_adi_cakismasi"
# END catisma_hatalari


# BEGIN yetkisiz_islem_hatasi
class YetkisizIslemHatasi(AlanHatasi):
    """Bir is kuralinin (rol degil, sahiplik) ihlal edildigi durumlarda
    firlatilir - ornek: kendine ait olmayan bir bileti iptal etmeye
    calismak. Kimlik dogrulanmamis/rol yetersiz durumlari (401/403) HALA
    `HTTPException` olarak kalir (bkz. "Kapsam ve hedefler" karari);
    bu sinif yalnizca is kuraline dayali sahiplik ihlalleri icindir.
    """

    durum_kodu = 403
    kod = "yetkisiz_islem"
# END yetkisiz_islem_hatasi
