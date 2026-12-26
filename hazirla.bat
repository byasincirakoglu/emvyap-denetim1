@echo off
rem Projeyi C:\emvyapi klasorune kurar ve yayina hazir hale getirir.
setlocal
set HEDEF=C:\emvyapi

if not exist "%~dp0app.py" (
  echo HATA: Once zip dosyasina sag tiklayip "Tumunu ayikla" deyin,
  echo sonra ayiklanan klasordeki hazirla.bat dosyasini calistirin.
  goto son
)
where python >nul 2>nul || goto pythonyok

echo 1/4 Dosyalar %HEDEF% klasorune kopyalaniyor.
if /i "%~dp0"=="%HEDEF%\" goto veri
robocopy "%~dp0." "%HEDEF%" /e /xd instance .venv __pycache__ .git /njh /njs /ndl /nfl /np >nul
if errorlevel 8 goto kopyahata

:veri
echo 2/4 Eski urunler, fotograflar ve ayarlar araniyor.
if exist "%HEDEF%\instance\emv.db" goto veritamam
set ESKI=
for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "Get-ChildItem -Path $env:USERPROFILE\OneDrive\Desktop\emvyapi*,$env:USERPROFILE\Desktop\emvyapi*,$env:USERPROFILE\Downloads\emvyapi* -Filter emv.db -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.Directory.Name -eq 'instance' } | Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty DirectoryName"`) do set "ESKI=%%i"
if not defined ESKI goto veriyok
echo Bulundu: %ESKI%
robocopy "%ESKI%" "%HEDEF%\instance" /e /njh /njs /ndl /nfl /np >nul
if errorlevel 8 goto kopyahata
goto paket
:veritamam
echo Kayitlar zaten yerinde.
goto paket
:veriyok
echo Eski kayit bulunamadi, hazir urunlerle baslanacak.

:paket
cd /d "%HEDEF%"
echo 3/4 Gerekli paketler kuruluyor.
python -m pip install -q --disable-pip-version-check -r requirements.txt || goto pakethata

echo 4/4 Panel sifresi ve posta ayari denetleniyor.
if exist instance\yonetici_sifresi.txt goto sifretamam
:sifre
echo.
echo Yonetim paneli icin bir sifre belirleyin.
python -m flask sifre
if not exist instance\yonetici_sifresi.txt goto sifre
goto posta
:sifretamam
echo Panel sifreniz zaten var, degismedi.

:posta
if exist instance\posta.json goto postatamam
echo.
choice /c EH /m "Form postasi ayarlansin mi (Google uygulama sifresi gerekir)"
if errorlevel 2 goto bitti
python -m flask posta
goto bitti
:postatamam
echo Posta ayariniz zaten var, degismedi.

:bitti
echo.
echo TAMAM: Proje %HEDEF% klasorunde hazir. Bundan sonra hep bu klasoru kullanin.
start "" "%HEDEF%"
goto son

:pythonyok
echo HATA: Python bulunamadi.
goto son
:kopyahata
echo HATA: Dosyalar kopyalanamadi. Siteyi calistiran pencere aciksa kapatip yeniden deneyin.
goto son
:pakethata
echo HATA: Paketler kurulamadi. Internet baglantinizi kontrol edin.
:son
echo.
pause
