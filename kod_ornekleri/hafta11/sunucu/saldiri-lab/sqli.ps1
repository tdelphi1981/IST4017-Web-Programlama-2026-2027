# sqli.ps1 - (PowerShell surumu)
# Klasik SQL enjeksiyonu + sertlestirme denemeleri (ORM'in
# select().where() API'si + siralama beyaz listesi + sayfalama ust
# siniri); bkz. brifler/hafta11-brif.md Unite 4.
#
# DIKKAT (ETIK/HUKUK NOTU): bu betik YALNIZCA ogrencinin KENDI yerel Bilet
# Sistemi'ne karsi, egitim amacli, savunmayi OGRETMEK icin tasarlanmistir;
# baskasina ait, izinsiz bir sisteme karsi bu tekniklerin denenmesi
# HUKUKA AYKIRIDIR.
#
# Calistirma (Windows): powershell -ExecutionPolicy Bypass -File .\saldiri-lab\sqli.ps1
# Calistirma (pwsh)   : pwsh ./saldiri-lab/sqli.ps1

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

# BEGIN sqli_mekan_payload_denemesi
Write-Host "(1) mekan alanina bir SQLi payload'u:"
# bash surumundeki curl -G --data-urlencode karsiligi: payload
# [uri]::EscapeDataString ile URL-kodlanip sorgu dizgisine eklenir.
$Payload = "Salon' OR '1'='1"
& $Curl -sS -i "$BaseUrl/etkinlikler?mekan=$([uri]::EscapeDataString($Payload))"
# Bos (ya da yalnizca GERCEKTEN bu ada esit mekan) bir liste DONER; TUM
# tablo SIZMAZ; ORM'in parametreli where() ifadesi payload'i TEK bir
# DEGER olarak ele alir, sorgunun YAPISINA HIC karisamaz.
# END sqli_mekan_payload_denemesi

# BEGIN sqli_siralama_beyaz_liste_denemesi
Write-Host "(2) beyaz liste disi bir siralama denemesi:"
& $Curl -sS -i "$BaseUrl/etkinlikler?sirala=parola"
# 422 doner; 'parola', Literal['tarih', 'baslik'] beyaz listesinde YOKTUR.
# END sqli_siralama_beyaz_liste_denemesi

# BEGIN sqli_boyut_siniri_denemesi
Write-Host "(3) asiri bir sayfalama boyutu denemesi:"
& $Curl -sS -i "$BaseUrl/etkinlikler?boyut=999999"
# 422 doner; boyut, le=100 UST SINIRINI asiyor.
# END sqli_boyut_siniri_denemesi
