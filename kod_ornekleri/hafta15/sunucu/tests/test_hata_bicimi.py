"""Dört hata kaynağının (doğrulama/alan kuralı/beklenmeyen/HTTP) TEK bir
`{"hata": {"kod", "mesaj", "detay", "istekId"}}` zarfına indirgendiğini VE
istek kimliğinin cevap gövdesiyle `X-Request-Id` başlığında BİREBİR AYNI
olduğunu doğrular (bkz. ders notu Ünite 3).
"""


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


# BEGIN test_404_hata_zarfi
def test_404_hata_zarfi(client):
    cevap = client.get("/etkinlikler/999999")
    assert cevap.status_code == 404
    hata = cevap.json()["hata"]
    assert hata["kod"] == "etkinlik_bulunamadi"
    assert "bulunamadı" in hata["mesaj"]
    assert hata["istekId"]
# END test_404_hata_zarfi


# BEGIN test_422_hata_zarfi
def test_422_hata_zarfi(client, yonetici_token):
    cevap = client.post(
        "/etkinlikler",
        json={
            "baslik": "Konser",
            "tarih": "2026-11-14",
            "mekan": "Salon A",
            "kapasite": -3,
            "biletFiyati": 250,
        },
        headers=_yetkili_baslik(yonetici_token),
    )
    assert cevap.status_code == 422
    hata = cevap.json()["hata"]
    assert hata["kod"] == "dogrulama_hatasi"
    assert hata["detay"] is not None
    assert hata["detay"][0]["loc"] == ["body", "kapasite"]
# END test_422_hata_zarfi


# BEGIN test_409_hata_zarfi
def test_409_hata_zarfi(client, yonetici_token, musteri_token):
    _, koltuk = _etkinlik_ve_koltuk_olustur(client, yonetici_token)
    ilk = client.post(
        "/biletler",
        json={"koltukId": koltuk["id"]},
        headers=_yetkili_baslik(musteri_token),
    )
    assert ilk.status_code == 201

    ikinci = client.post(
        "/biletler",
        json={"koltukId": koltuk["id"]},
        headers=_yetkili_baslik(yonetici_token),
    )
    assert ikinci.status_code == 409
    assert ikinci.json()["hata"]["kod"] == "koltuk_dolu"
# END test_409_hata_zarfi


# BEGIN test_istek_id_tutarliligi
def test_istek_id_cevap_ve_header_ayni(client):
    cevap = client.get("/etkinlikler/999999")
    assert cevap.status_code == 404
    assert cevap.json()["hata"]["istekId"] == cevap.headers["X-Request-Id"]
# END test_istek_id_tutarliligi
