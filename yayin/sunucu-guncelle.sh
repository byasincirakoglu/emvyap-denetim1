#!/bin/bash
# Sunucuda, her gonderimden sonra calisir. Yeni kod bozuksa eskisine doner.
set -u
eski="$1"
cd "$(dirname "$0")/.." || exit 1
unset GIT_DIR GIT_WORK_TREE GIT_QUARANTINE_PATH
source yayin/ortam.sh

if pip install -q --disable-pip-version-check -r requirements.txt && python yayin/denetle.py; then
    mkdir -p tmp && touch tmp/restart.txt
    echo "TAMAM: Degisiklik yayinda."
else
    git reset -q --hard "$eski"
    echo "HATA: Yeni kod calismadi, site ESKI haliyle yayinda kaldi."
    echo "Yukaridaki hatayi duzeltip yeniden yayinlayin."
fi
