#!/bin/bash
# Sunucuda bir kez calisir: paketleri kurar, siteyi denetler, yayinlamayi baglar.
set -eu
cd "$(dirname "$0")/.."
source yayin/ortam.sh
pip install -q --disable-pip-version-check -r requirements.txt
python yayin/denetle.py

cat > .git/hooks/post-receive <<'SON'
#!/bin/bash
while read -r eski yeni dal; do
    [ "$dal" = "refs/heads/main" ] && bash "$(git rev-parse --absolute-git-dir)/../yayin/sunucu-guncelle.sh" "$eski"
done
exit 0
SON
chmod +x .git/hooks/post-receive
mkdir -p tmp && touch tmp/restart.txt
echo
echo "TAMAM: Site sunucuda hazir."
