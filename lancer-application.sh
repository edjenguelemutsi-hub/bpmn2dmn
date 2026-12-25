#!/bin/sh
# Extraction de modèle DMN à partir de modèle BPMN : lanceur macOS et Linux.
# Le serveur démarre et le navigateur s'ouvre. Tout fonctionne hors ligne.
# Fermez la fenêtre du terminal (ou Ctrl+C) pour arrêter l'application.
#
# Linux : sh lancer-application.sh
# macOS : double-clic sur Lancer-application.command
# Accès depuis d'autres ordinateurs du réseau local : ajouter --reseau
#
# Python 3.10 ou plus récent est requis. Si les bibliothèques lxml et
# openpyxl manquent, elles sont installées une seule fois dans un
# environnement local (.venv), sans toucher au reste de la machine ; cette
# première installation demande une connexion Internet.

cd "$(dirname "$0")" || exit 1

terminer() {
    echo
    echo " $1"
    echo
    if [ -t 0 ]; then
        printf " Appuyez sur Entrée pour fermer. "
        read -r _
    fi
    exit 1
}

version_suffisante() {
    "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
        >/dev/null 2>&1
}

bibliotheques_presentes() {
    "$1" -c 'import lxml, openpyxl' >/dev/null 2>&1
}

PY=""
if [ -x .venv/bin/python ] && bibliotheques_presentes .venv/bin/python; then
    PY=.venv/bin/python
else
    for p in python3 python; do
        if command -v "$p" >/dev/null 2>&1 && version_suffisante "$p"; then
            PY="$p"
            break
        fi
    done
    [ -n "$PY" ] || terminer "Python 3.10 ou plus récent est introuvable. \
Installez-le (python.org, ou le gestionnaire de paquets de la distribution), \
puis relancez."

    if ! bibliotheques_presentes "$PY"; then
        echo
        echo " Première utilisation : installation des bibliothèques nécessaires"
        echo " dans le dossier .venv (connexion Internet requise une seule fois)."
        echo
        "$PY" -m venv .venv || terminer "Création de l'environnement impossible. \
Sous Debian ou Ubuntu : sudo apt install python3-venv, puis relancez."
        .venv/bin/python -m pip install --upgrade pip >/dev/null 2>&1
        .venv/bin/python -m pip install -r requirements.txt \
            || terminer "Installation des bibliothèques impossible. \
Vérifiez la connexion Internet, puis relancez."
        PY=.venv/bin/python
    fi
fi

"$PY" cli.py servir "$@" || terminer "L'application s'est arrêtée sur une erreur."
