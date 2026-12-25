# Modèles de l'indice sémantique

| Fichier | Rôle |
|---|---|
| `exemples-indice-semantique.txt` | les 392 libellés d'apprentissage écrits à la main (150 décisions « D », 242 non-décisions « N » ; français, anglais, allemand, espagnol), aucun repris des candidats du corpus de validation (106 depuis la version 1.2.1) |
| `classifieur-semantique.json` | la régression logistique apprise (384 poids, biais, seuil 0,5), avec les empreintes des fichiers du modèle, la mesure en validation croisée et la liste des exemples ; produit par `python -X utf8 outils/entrainer-indice-semantique.py` |
| `minilm-multilingue.sha256` | les empreintes SHA-256 attendues des fichiers du modèle de langue |
| `minilm-multilingue/` | les fichiers du modèle (non versionnés dans le dépôt public ; quand ils sont présents, fournis sous leur licence d'origine ; environ 135 Mo, dont 118 Mo pour le modèle ONNX) : `model_quantized.onnx`, `tokenizer.json` et leurs réglages, téléchargés par `python -X utf8 outils/telecharger-modele.py` depuis le dépôt Hugging Face `Xenova/paraphrase-multilingual-MiniLM-L12-v2` (export ONNX du modèle `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, licence Apache 2.0) |

Validation croisée (cinq plis) du classifieur : précision 0,903, rappel
0,927, exactitude 0,934 ; les 26 erreurs hors pli sont listées dans le
fichier JSON (`validation_croisee.erreurs`). Le seuil 0,5 est celui qui
maximise le F1 hors pli. L'apprentissage est déterministe (graine 0) :
deux exécutions du script donnent le même fichier.

Chaque libellé est plongé isolément par le modèle de langue, à
l'apprentissage comme à l'exécution : son score ne dépend que de lui, et
non des libellés traités avec lui.
