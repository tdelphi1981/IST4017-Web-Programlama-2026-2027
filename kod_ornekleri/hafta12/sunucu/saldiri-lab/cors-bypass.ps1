# cors-bypass.ps1 - (PowerShell surumu)
# CORS'un bir TARAYICI politikasi olup bir SUNUCU savunmasi OLMADIGINI
# curl ile kanitlar; bkz. brifler/hafta11-brif.md Unite 3.
#
# DIKKAT (ETIK/HUKUK NOTU): bu betik YALNIZCA ogrencinin KENDI yerel Bilet
# Sistemi'ne karsi, egitim amacli, savunmayi OGRETMEK icin tasarlanmistir;
# baskasina ait, izinsiz bir sisteme karsi bu tekniklerin denenmesi
# HUKUKA AYKIRIDIR.
#
# Calistirma (Windows): powershell -ExecutionPolicy Bypass -File .\saldiri-lab\cors-bypass.ps1
# Calistirma (pwsh)   : pwsh ./saldiri-lab/cors-bypass.ps1

# Windows'ta curl.exe, macOS/Linux'ta (pwsh) curl programi kullanilir
# ("curl" adi Windows PowerShell 5.1'de Invoke-WebRequest'in takma adidir).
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

# BEGIN cors_izinsiz_origin_istegi
& $Curl -sS -i "$BaseUrl/etkinlikler" -H "Origin: http://kotu-site.com"
# END cors_izinsiz_origin_istegi

# BEGIN cors_cevap_analizi
# Yukaridaki cevap YINE 200 VE TAM veri ICERIR; access-control-allow-origin
# basligi ise ya EKSIKTIR ya da yalnizca izinli origin'e
# (http://localhost:5173) esittir; kotu-site.com'a ASLA esit DEGILDIR.
# SONUC: curl bir TARAYICI DEGILDIR, bu basligi HIC dikkate ALMAZ;
# engelleme SUNUCUDA DEGIL, TARAYICIDA gerceklesirdi (gercek bir tarayici
# ayni istegi fetch ile atsaydi, istek YINE sunucuya giderdi ama tarayici
# cevabi JavaScript koduna okutturmazdi).
# END cors_cevap_analizi
