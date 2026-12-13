"""FastAPI WebSocket uç noktası: etkinlik başına canlı koltuk yayını.

`@app.websocket(...)` normal `@app.get`/`@app.post`'tan FARKLI bir
dekoratördür; parametre olarak bir `Request` DEĞİL, bir `WebSocket` nesnesi
alır. Kimlik doğrulaması bağlantı `accept()` edildikten SONRA, uygulama
katmanında bir `{"tip": "kimlik", "token": "..."}` mesajıyla yapılır; token
`?token=` sorgu parametresi olarak GÖNDERİLMEZ (bkz. ders notu Ünite 2:
sorgu parametreleri hem tarayıcı geçmişinde hem `IstekGunlukMiddleware`'in
`yol` alanında düz metin olarak GÖRÜNÜR).
"""

import jwt
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from app.guvenlik import token_dogrula
from app.ws.mesajlar import KimlikMesaji
from app.ws.yonetici import yonetici

# BEGIN websocket_router
ws_router = APIRouter()
# END websocket_router


# BEGIN websocket_kimlik_dogrulama
async def _kimlik_dogrulamasini_bekle(websocket: WebSocket) -> bool:
    """Bağlantı `accept()` edildikten hemen sonra çağrılır: İLK mesajı
    bekler (`await websocket.receive_json()`, mesaj gelene kadar coroutine
    askıda kalır, sunucu bu arada BAŞKA işleri işleyebilir); bu mesaj
    `{"tip": "kimlik", "token": "..."}` biçiminde OLMALI VE token
    `token_dogrula` ile GEÇERLİ olmalıdır.

    Token geçersizse ya da ilk mesaj bu biçimde DEĞİLSE bağlantı özel bir
    kapanış koduyla (`4401`, HTTP `401`'in WebSocket karşılığı gibi
    düşünülebilir; WebSocket protokolü `4000-4999` aralığını uygulamaya
    özgü kodlar için ayırır) kapatılır ve `False` döner; çağıran kod bu
    durumda bağlantıyı `BaglantiYoneticisi`'ne HİÇ EKLEMEZ.
    """
    try:
        ilk_mesaj = await websocket.receive_json()
        kimlik = KimlikMesaji.model_validate(ilk_mesaj)
        token_dogrula(kimlik.token)
    except WebSocketDisconnect:
        return False
    except (ValidationError, jwt.InvalidTokenError, KeyError, ValueError):
        await websocket.close(code=4401)
        return False
    return True
# END websocket_kimlik_dogrulama


# BEGIN websocket_endpoint
@ws_router.websocket("/ws/etkinlikler/{etkinlik_id}")
async def etkinlik_websocket(websocket: WebSocket, etkinlik_id: int) -> None:
    """Bir etkinliğin koltuk güncellemelerini CANLI izlemek için açılan
    WebSocket bağlantısı.

    `await websocket.accept()` HTTP Upgrade el sıkışmasını tamamlayıp
    bağlantıyı AÇAR; kimlik doğrulaması BAŞARILIYSA bağlantı
    `yonetici.baglan(...)` ile kaydedilir ve sunucu `receive_json()`
    döngüsüne GİRER; bu döngü HERHANGİ bir BAŞKA app-mesajı BEKLEMEZ,
    yalnızca `WebSocketDisconnect` YAKALAMAK için AÇIK tutulur (istemci bu
    hafta sunucuya kimlik dışında BAŞKA bir mesaj GÖNDERMEZ).
    """
    await websocket.accept()
    if not await _kimlik_dogrulamasini_bekle(websocket):
        return

    yonetici.baglan(etkinlik_id, websocket)
    try:
        while True:
            await websocket.receive_json()
    except WebSocketDisconnect:
        yonetici.ayril(etkinlik_id, websocket)
# END websocket_endpoint
