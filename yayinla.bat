@echo off
rem Degisiklikleri yayina alir. Cift tiklamaniz yeterli.
cd /d "%~dp0"
git add -A
git diff --cached --quiet || git commit -q -m "Guncelleme %DATE% %TIME%"
git push -q sunucu main
if errorlevel 1 echo HATA: Gonderilemedi. Internet baglantinizi kontrol edin.
echo.
pause
