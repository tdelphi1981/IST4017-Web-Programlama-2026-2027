"""WebSocket uç noktası testleri: kimlik doğrulama VE yayın davranışı."""

import pytest
from starlette.websockets import WebSocketDisconnect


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


# BEGIN test_koltuk_guncelleme_yayinlanir
def test_koltuk_guncelleme_yayinlanir(client, yonetici_token, musteri_token):
    """SENKRON bir HTTP isteğinin (PATCH) başarısı, AYNI test içinde,
    ASENKRON bir WebSocket bağlantısında GÖZLEMLENEBİLİR; `TestClient`
    `websocket_connect` bunu TEK bir test SÜRECİNDE, gerçek bir sunucu
    ÇALIŞTIRMADAN doğrular."""
    etkinlik, koltuk = _etkinlik_ve_koltuk_olustur(client, yonetici_token)

    with client.websocket_connect(f"/ws/etkinlikler/{etkinlik['id']}") as ws:
        ws.send_json({"tip": "kimlik", "token": musteri_token})

        cevap = client.patch(
            f"/koltuklar/{koltuk['id']}",
            json={"durum": "dolu"},
            headers=_yetkili_baslik(musteri_token),
        )
        assert cevap.status_code == 200

        mesaj = ws.receive_json()

    assert mesaj == {
        "tip": "koltuk_guncellendi",
        "koltukId": koltuk["id"],
        "durum": "dolu",
    }
# END test_koltuk_guncelleme_yayinlanir


# BEGIN test_gecersiz_token_baglanti_red
def test_gecersiz_token_baglanti_red(client, yonetici_token):
    """Geçersiz bir token ile gönderilen kimlik mesajı bağlantıyı `4401`
    kapanış koduyla REDDEDER; bu bağlantı `BaglantiYoneticisi`'ne hiç
    eklenmediği için hiçbir yayın ALAMAZ."""
    etkinlik, _ = _etkinlik_ve_koltuk_olustur(client, yonetici_token)

    with client.websocket_connect(f"/ws/etkinlikler/{etkinlik['id']}") as ws:
        ws.send_json({"tip": "kimlik", "token": "gecersiz-bir-token"})
        with pytest.raises(WebSocketDisconnect) as hata:
            ws.receive_json()

    assert hata.value.code == 4401
# END test_gecersiz_token_baglanti_red
