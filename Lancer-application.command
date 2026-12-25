#!/bin/sh
# Extraction de modèle DMN à partir de modèle BPMN : lanceur macOS.
# Double-cliquez : le Terminal s'ouvre, le serveur démarre et le navigateur
# s'ouvre. Fermez la fenêtre du Terminal pour arrêter l'application.
# Le travail est fait par lancer-application.sh, commun à macOS et Linux.
exec /bin/sh "$(dirname "$0")/lancer-application.sh" "$@"
