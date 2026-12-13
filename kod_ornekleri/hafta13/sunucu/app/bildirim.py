"""Sahte bildirim gönderici: gerçek bir e-posta sağlayıcısı YOKTUR
(ders-profili.md `yasaklar`).

Bir ağ gecikmesini `asyncio.sleep` ile SİMÜLE edip `bildirimler/` klasörüne
bir metin dosyası yazar; bu, `BackgroundTasks`'ın "cevap ÖNCE döner, İŞ
SONRA çalışır" davranışını KANITLAMAK için yeterlidir.
"""

import asyncio
import os


# BEGIN sahte_bildirim_gonderici
async def bildirim_gonder(bilet_id: int, icerik: str, klasor: str) -> None:
    """`asyncio.sleep(2)` GERÇEK bir ağ beklemesini, `time.sleep`'ten
    FARKLI olarak, olay döngüsünü BLOKE ETMEDEN simüle eder; bu, "await
    BLOKE ETMEZ" konusunun arka plan görevleri bağlamında İKİNCİ bir somut
    örneğidir. Gecikmeden sonra `klasor` dizinine (yoksa oluşturularak)
    `bilet-{bilet_id}.txt` adında bir dosya yazar."""
    await asyncio.sleep(2)
    os.makedirs(klasor, exist_ok=True)
    dosya_yolu = os.path.join(klasor, f"bilet-{bilet_id}.txt")
    with open(dosya_yolu, "w", encoding="utf-8") as dosya:
        dosya.write(f"Bilet #{bilet_id} için bildirim gönderildi: {icerik}\n")
# END sahte_bildirim_gonderici
