@echo off
rem Canli sitedeki urunleri, fotograflari ve mesajlari bu bilgisayara indirir.
cd /d "%~dp0"
for /f %%t in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd-HHmm"') do set ZAMAN=%%t
for /f "delims=" %%r in ('git config emv.sunucu') do set SUNUCU=%%r
mkdir "yedekler\%ZAMAN%"
scp -P 21098 -q -r %SUNUCU%:emvyapi/instance "yedekler\%ZAMAN%"
if errorlevel 1 (echo HATA: Yedek alinamadi.) else (echo TAMAM: yedekler\%ZAMAN% klasorune kaydedildi.)
echo.
pause
