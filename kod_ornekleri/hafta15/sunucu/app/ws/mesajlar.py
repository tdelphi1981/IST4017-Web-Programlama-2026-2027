"""WebSocket mesaj protokolü: tiplenmiş, `tip` alanı ayırt edici (discriminator)
JSON mesajlar.

Hepsi `app/modeller.py`'deki `KamelModel` taban sınıfından türer (Hf.6'nın
camelCase kararı DEĞİŞMEDEN sürer); bu sayede JSON'a serileştirildiklerinde
istemcinin `src/tipler.ts`'teki `KoltukMesaji` union tipiyle BİREBİR
örtüşürler.
"""

from typing import Literal

from app.modeller import KamelModel, KoltukDurumu


# BEGIN kimlik_mesaji_modeli
class KimlikMesaji(KamelModel):
    """İstemcinin bağlantı KURULDUKTAN sonra gönderdiği İLK mesaj: token
    URL'e HİÇ YAZILMAZ, yalnızca bu uygulama-katmanı mesajıyla taşınır."""

    tip: Literal["kimlik"]
    token: str
# END kimlik_mesaji_modeli


# BEGIN koltuk_guncellendi_mesaji_modeli
class KoltukGuncellendiMesaji(KamelModel):
    """Bir koltuğun durumu değiştiğinde o etkinliği izleyen TÜM bağlantılara
    yayınlanan mesaj."""

    tip: Literal["koltuk_guncellendi"]
    koltuk_id: int
    durum: KoltukDurumu
# END koltuk_guncellendi_mesaji_modeli


# BEGIN hata_mesaji_modeli
class HataMesaji(KamelModel):
    """Kimlik doğrulaması BAŞARISIZ olduğunda istemciye gönderilebilecek kısa
    açıklama mesajı. Bu ders sunucuda bunu GÖNDERMEZ (geçersiz token'da
    bağlantı doğrudan `4401` koduyla kapatılır); model, istemciyle paylaşılan
    protokol sözleşmesinin bir parçası olarak tanımlı ve yedektir.

    `kod` (Hf.15, Ünite 3): HTTP hata zarfının `hata.kod` alanıyla AYNI
    sözlük anahtarını kullanır (ör. `"gecersiz_kimlik"`) - bu, istemcinin
    (istese) TEK bir "hata göster" fonksiyonuyla HEM HTTP HEM WS
    hatalarını işleyebilmesini sağlayacak biçimde isimlendirme
    tutarlılığı kurar; bu ders bunu BİRLEŞTİRMEZ, yalnız isimlendirme
    hizalanır.
    """

    tip: Literal["hata"]
    kod: str
    mesaj: str
# END hata_mesaji_modeli
