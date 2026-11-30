"""SQL enjeksiyonuna KARŞI DAYANIKLI, ORM DIŞI bir giriş doğrulama örneği.

`zayif.py` ile AYNI senaryo; TEK fark: sorgu `?` yer tutucularıyla
(parametreli) oluşturulup çalıştırılır, kullanıcı girdisi sorgu metnine
HİÇBİR ZAMAN karışmaz.
"""

import sqlite3


def _veritabani_hazirla() -> sqlite3.Connection:
    """Bellekte geçici bir `kullanicilar` tablosu kurar, TEK bir örnek
    kullanıcı ekler."""
    baglanti = sqlite3.connect(":memory:")
    baglanti.execute("CREATE TABLE kullanicilar (kullanici_adi TEXT, sifre TEXT)")
    baglanti.execute("INSERT INTO kullanicilar VALUES ('aysenur', 'gizli-sifre-1')")
    baglanti.commit()
    return baglanti


# BEGIN guvenli_sorgu_olustur
def guvenli_sorgu_olustur() -> str:
    """SQL sorgusunu `?` YER TUTUCULARIYLA (parametreli) oluşturur;
    kullanıcı girdisi HİÇBİR ZAMAN sorgu metnine karışmaz, HER ZAMAN AYRI
    bir veri olarak bağlanır."""
    return "SELECT * FROM kullanicilar WHERE kullanici_adi = ? AND sifre = ?"
# END guvenli_sorgu_olustur


# BEGIN guvenli_girisi_dogrula
def guvenli_girisi_dogrula(kullanici_adi: str, sifre: str) -> bool:
    """Yukarıdaki parametreli sorguyu ÇALIŞTIRIP en az bir satır dönüp
    dönmediğine göre giriş başarısını belirler."""
    baglanti = _veritabani_hazirla()
    try:
        sorgu = guvenli_sorgu_olustur()
        imlec = baglanti.execute(sorgu, (kullanici_adi, sifre))
        return imlec.fetchone() is not None
    finally:
        baglanti.close()
# END guvenli_girisi_dogrula


# BEGIN guvenli_calistir
if __name__ == "__main__":
    payload = "' OR '1'='1' --"
    basarili = guvenli_girisi_dogrula(payload, "her-hangi-bir-sey")
    print("GİRİŞ BAŞARILI" if basarili else "GİRİŞ BAŞARISIZ")
# END guvenli_calistir
