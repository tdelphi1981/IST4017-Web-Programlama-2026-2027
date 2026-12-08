# istekler.ps1 - Hf.1 biciminde bir curl turu (PowerShell surumu)
# Bu betik sunucu CALISIRKEN kullanilir.
#
# Calistirma (Windows): powershell -ExecutionPolicy Bypass -File .\istekler.ps1
# Calistirma (pwsh)   : pwsh ./istekler.ps1
#
# PowerShell notlari:
# - "curl" adi Windows PowerShell 5.1'de Invoke-WebRequest'in takma adidir;
#   gercek program bu yuzden "curl.exe" olarak bulunup $Curl ile cagrilir
#   (Windows 10 1803+ ile hazir gelir).
# - Windows PowerShell 5.1, yerel programlara verilen arguman icindeki cift
#   tirnaklari siler; JSON govdesi bu yuzden arguman olarak DEGIL, boru
#   (|) ile curl'un standart girdisinden verilir: -d '@-'.
# - Govdedeki Turkce harfler JSON'un \uXXXX kacislariyla yazilir
#   (\u00dc = U-umlaut, \u00fc = u-umlaut, \u015f = s-cedilla,
#   \u0131 = noktasiz i); sunucu bunlari dogru Unicode harflere cevirir.

# BEGIN sunucu_calistirma_notu
# Once ayri bir terminalde sunucuyu baslatin:
#   uvicorn app.main:app --reload
# Sunucu http://127.0.0.1:8000 adresinde dinlemeye basladiktan SONRA bu
# betigi calistirin: powershell -ExecutionPolicy Bypass -File .\istekler.ps1
# END sunucu_calistirma_notu

# Windows'ta curl.exe, macOS/Linux'ta (pwsh) curl programi kullanilir.
$Curl = Get-Command curl.exe -CommandType Application -ErrorAction SilentlyContinue |
    Select-Object -First 1
if (-not $Curl) {
    $Curl = Get-Command curl -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
}
if (-not $Curl) {
    Write-Host "HATA: 'curl.exe' bulunamadi (Windows 10 1803+ ile hazir gelir)." -ForegroundColor Red
    exit 1
}
# Cevaplardaki Turkce harflerin (UTF-8) konsolda dogru gorunmesi icin.
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }

$BaseUrl = "http://127.0.0.1:8000"

# BEGIN etkinlik_olustur_curl
'{"baslik": "Konser", "tarih": "2026-11-14", "mekan": "KT\u00dc K\u00fclt\u00fcr Merkezi", "kapasite": 100, "biletFiyati": 250}' |
    & $Curl -sS -i -X POST "$BaseUrl/etkinlikler" `
    -H "Content-Type: application/json" `
    -d '@-'
# END etkinlik_olustur_curl

# BEGIN etkinlik_listele_curl
& $Curl -sS -i "$BaseUrl/etkinlikler"
# END etkinlik_listele_curl

# BEGIN etkinlik_sayfalama_curl
# Sayfalama: en fazla 2 kayit doner (sayfa=1, boyut=2).
& $Curl -sS -i "$BaseUrl/etkinlikler?sayfa=1&boyut=2"
# END etkinlik_sayfalama_curl

# BEGIN koltuk_olustur_curl
'{"sira": 1, "koltukNo": 5}' |
    & $Curl -sS -i -X POST "$BaseUrl/etkinlikler/1/koltuklar" `
    -H "Content-Type: application/json" `
    -d '@-'
# END koltuk_olustur_curl

# BEGIN bilet_olustur_curl
'{"koltukId": 1, "kullaniciAdi": "Ay\u015fe Y\u0131lmaz"}' |
    & $Curl -sS -i -X POST "$BaseUrl/biletler" `
    -H "Content-Type: application/json" `
    -d '@-'
# END bilet_olustur_curl

# BEGIN bilet_carpisma_409_curl
# Ayni koltuk icin IKINCI bir bilet denemesi - 409 Conflict bekleyin.
'{"koltukId": 1, "kullaniciAdi": "Mehmet Demir"}' |
    & $Curl -sS -i -X POST "$BaseUrl/biletler" `
    -H "Content-Type: application/json" `
    -d '@-'
# END bilet_carpisma_409_curl

# BEGIN etkinlik_sil_curl
& $Curl -sS -i -X DELETE "$BaseUrl/etkinlikler/1"
# END etkinlik_sil_curl
