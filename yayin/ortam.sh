# Setup Python App ekraninin actigi sanal ortami bulur ve icine girer.
ortam="$(ls -d "$HOME"/virtualenv/emvyapi/*/ 2>/dev/null | sort -V | tail -1)"
if [ -z "$ortam" ]; then
    echo "HATA: Python uygulamasi bulunamadi."
    echo "cPanel > Setup Python App ekraninda Application root: emvyapi ile uygulama acin."
    exit 1
fi
set +u
source "${ortam}bin/activate"
set -u
