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
#   (\u00dc = U-umlaut, \u00fc = u-umlaut); sunucu bunlari dogru Unicode
#   harflere cevirir.
# - bash surumundeki "python3 -c json.load(...)" yerine token, JSON cevabi
#   dogrudan nesneye ceviren Invoke-RestMethod ile alinir.

# BEGIN sunucu_calistirma_notu
# Once ayri bir terminalde sunucuyu baslatin:
#   uvicorn app.main:app --reload
# Sunucu http://127.0.0.1:8000 adresinde dinlemeye basladiktan SONRA
# ornek verileri yukleyin (yonetici/musteri1 hesaplari DAHIL):
#   python -m app.tohum
# ve bu betigi calistirin: powershell -ExecutionPolicy Bypass -File .\istekler.ps1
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

# BEGIN auth_kayit_curl
# Yeni bir hesap acar (201) - ikinci kez CALISTIRILIRSA 409 Conflict alirsiniz.
'{"kullaniciAdi": "aysenur", "eposta": "aysenur@ktu.edu.tr", "sifre": "gizli-sifre-1"}' |
    & $Curl -sS -i -X POST "$BaseUrl/auth/kayit" `
    -H "Content-Type: application/json" `
    -d '@-'
# END auth_kayit_curl

# BEGIN auth_token_curl
# OAuth2 standardi geregi FORM-ENCODED (application/x-www-form-urlencoded),
# JSON DEGIL - username/password OAuth2'nin SABIT alan adlaridir.
# Invoke-RestMethod'a -Body olarak verilen bir hashtable, POST isteginde
# OTOMATIK olarak form-encoded gonderilir. Donen access_token'i bir sonraki
# adimda kullanmak uzere bir degiskende saklayin.
$Token = ""
try {
    $TokenCevap = Invoke-RestMethod -Method Post -Uri "$BaseUrl/auth/token" `
        -ContentType "application/x-www-form-urlencoded" `
        -Body @{ username = "yonetici"; password = "yonetici123" } -ErrorAction Stop
    $Token = $TokenCevap.access_token
} catch {
    Write-Host "HATA: token alinamadi ($($_.Exception.Message)). Sunucu calisiyor ve 'python -m app.tohum' yapildi mi?" -ForegroundColor Red
}
Write-Host "Alinan token: $Token"
# END auth_token_curl

# BEGIN etkinlik_olustur_curl
# Etkinlik/koltuk YAZMA rotalari artik yonetici token'i GEREKTIRIR.
'{"baslik": "Konser", "tarih": "2026-11-14", "mekan": "KT\u00dc K\u00fclt\u00fcr Merkezi", "kapasite": 100, "biletFiyati": 250}' |
    & $Curl -sS -i -X POST "$BaseUrl/etkinlikler" `
    -H "Content-Type: application/json" `
    -H "Authorization: Bearer $Token" `
    -d '@-'
# END etkinlik_olustur_curl

# BEGIN etkinlik_listele_curl
# Okuma rotalari herkese ACIK kalir - token GEREKMEZ.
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
    -H "Authorization: Bearer $Token" `
    -d '@-'
# END koltuk_olustur_curl

# BEGIN korumali_istek_curl
# Tokensiz bir yazma denemesi 401 (kimliksiz) DONER - bir sonraki adimla kiyaslayin.
'{"koltukId": 1}' |
    & $Curl -sS -i -X POST "$BaseUrl/biletler" `
    -H "Content-Type: application/json" `
    -d '@-'
# END korumali_istek_curl

# BEGIN bilet_olustur_curl
# Bilet olusturma artik oturumdaki kullaniciya BAGLANIR - govdede kullaniciAdi
# YOKTUR, kim aldigi token'dan CIKARILIR.
'{"koltukId": 1}' |
    & $Curl -sS -i -X POST "$BaseUrl/biletler" `
    -H "Content-Type: application/json" `
    -H "Authorization: Bearer $Token" `
    -d '@-'
# END bilet_olustur_curl

# BEGIN bilet_carpisma_409_curl
# Ayni koltuk icin IKINCI bir bilet denemesi - 409 Conflict bekleyin.
'{"koltukId": 1}' |
    & $Curl -sS -i -X POST "$BaseUrl/biletler" `
    -H "Content-Type: application/json" `
    -H "Authorization: Bearer $Token" `
    -d '@-'
# END bilet_carpisma_409_curl

# BEGIN etkinlik_sil_curl
& $Curl -sS -i -X DELETE "$BaseUrl/etkinlikler/1" -H "Authorization: Bearer $Token"
# END etkinlik_sil_curl
