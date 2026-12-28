"""Hf.11'in dört saldırı senaryosunu (IDOR, XSS, SQLi, sertleştirme)
otomatik testler olarak SABİTLER; sistem her değiştiğinde bu testler
YENİDEN çalışır, gelecekteki bir değişiklik bu açıkları yanlışlıkla
yeniden AÇAMAZ. Manuel karşılıkları `saldiri-lab/*.sh` betikleridir."""


def _yetkili_baslik(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _etkinlik_ve_koltuk_olustur(client, yonetici_token):
    etkinlik = client.post(
        "/etkinlikler",
        json={
            "baslik": "Konser",
            "tarih": "2026-11-14",
            "mekan": "Salon A",
            "kapasite": 100,
            "biletFiyati": 250,
        },
        headers=_yetkili_baslik(yonetici_token),
    ).json()
    koltuk = client.post(
        f"/etkinlikler/{etkinlik['id']}/koltuklar",
        json={"sira": 1, "koltukNo": 5},
        headers=_yetkili_baslik(yonetici_token),
    ).json()
    return etkinlik, koltuk


# BEGIN test_idor_403
def test_idor_baskasinin_bileti_403(client, yonetici_token, musteri_token):
    """musteri1 bir bilet satın alır; ayrı bir saldırgan hesabı bu biletin
    id'siyle `GET /biletler/{id}` dener. Sahiplik kontrolü olmasaydı bu
    istek `200` ve bilet detayıyla dönerdi (klasik IDOR); kapatıldıktan
    sonra `403` alır ve gövdede bilet detayı YER ALMAZ."""
    _, koltuk = _etkinlik_ve_koltuk_olustur(client, yonetici_token)
    bilet = client.post(
        "/biletler",
        json={"koltukId": koltuk["id"]},
        headers=_yetkili_baslik(musteri_token),
    ).json()

    client.post(
        "/auth/kayit",
        json={
            "kullaniciAdi": "saldirgan",
            "eposta": "saldirgan@ktu.edu.tr",
            "sifre": "saldirgan-sifre",
        },
    )
    saldirgan_token = client.post(
        "/auth/token",
        data={"username": "saldirgan", "password": "saldirgan-sifre"},
    ).json()["access_token"]

    cevap = client.get(
        f"/biletler/{bilet['id']}", headers=_yetkili_baslik(saldirgan_token)
    )
    assert cevap.status_code == 403
    assert "kullaniciId" not in cevap.json()
# END test_idor_403


# BEGIN test_xss_payload_duz_doner
def test_xss_payload_duz_saklanir_ve_doner(client, yonetici_token):
    """Sunucu bir XSS payload'unu DEĞİŞTİRMEDEN saklar/döndürür; bu
    KASITLIDIR: XSS savunması render katmanındadır (React'in JSX `{}`
    kaçışlaması), API katmanında DEĞİLDİR."""
    payload = "<img src=x onerror=alert(1)>"
    client.post(
        "/etkinlikler",
        json={
            "baslik": payload,
            "tarih": "2026-11-14",
            "mekan": "Salon A",
            "kapasite": 50,
            "biletFiyati": 100,
        },
        headers=_yetkili_baslik(yonetici_token),
    )

    cevap = client.get("/etkinlikler")
    assert cevap.status_code == 200
    basliklar = [e["baslik"] for e in cevap.json()["ogeler"]]
    assert payload in basliklar
# END test_xss_payload_duz_doner


# BEGIN test_sqli_veri_sizdirmaz
def test_sqli_payload_veri_sizdirmaz(client, yonetici_token):
    """ORM'in parametreli `where()` ifadesi sayesinde bir SQLi payload'u
    sorgunun YAPISINI DEĞİŞTİREMEZ; TÜM tablo SIZMAZ, yalnızca GERÇEKTEN
    o mekan adına eşit satırlar (burada hiçbiri) döner."""
    for mekan in ("Salon A", "Salon B"):
        client.post(
            "/etkinlikler",
            json={
                "baslik": "Konser",
                "tarih": "2026-11-14",
                "mekan": mekan,
                "kapasite": 100,
                "biletFiyati": 250,
            },
            headers=_yetkili_baslik(yonetici_token),
        )

    cevap = client.get("/etkinlikler", params={"mekan": "Salon A' OR '1'='1"})
    assert cevap.status_code == 200
    assert cevap.json()["ogeler"] == []
# END test_sqli_veri_sizdirmaz


# BEGIN test_boyut_siniri_422
def test_boyut_siniri_asimi_422(client):
    cevap = client.get("/etkinlikler", params={"boyut": 1000})
    assert cevap.status_code == 422
# END test_boyut_siniri_422


# BEGIN test_siralama_beyaz_liste_422
def test_siralama_beyaz_liste_disi_422(client):
    cevap = client.get("/etkinlikler", params={"sirala": "parola"})
    assert cevap.status_code == 422
# END test_siralama_beyaz_liste_422
