# Banc SAP-SAM : le transformateur sur les SAP Signavio Academic Models

Ce dossier documente le chiffre « 319 651 modèles » cité dans l'article et
dans le mémoire. Il contient les scripts, le journal et les synthèses du
banc. Il ne contient aucun modèle : la licence de la collection en réserve
l'usage à la recherche non commerciale et n'autorise pas la redistribution.

## Ce qui a été fait

- Collection : SAP Signavio Academic Models, version 0.5.1,
  https://doi.org/10.5281/zenodo.7012043 (archive `sap_sam_2022.zip`,
  103 fichiers CSV).
- Outil : bpmn2dmn version 1.3.1, inchangée. Le banc n'a pas été rejoué
  avec les versions 1.3.2 et 1.3.3.
- Date : 7 décembre 2026, de 16 h 14 à 18 h 19 (`journal.txt`).
- Les modèles sont au format JSON de Signavio. `outils/signavio_bpmn.py`
  les convertit en BPMN 2.0 XML en mémoire, selon les correspondances de
  l'export BPMN 2.0 de Signavio (liste en tête du script). Ce convertisseur
  est le nôtre : un écart de conversion est donc possible.
- Seuls les modèles du jeu de formes BPMN 2.0 sont traités.
- Protocole : celui de `outils/banc-ouvert.py` (lecture, trois variantes,
  huit invariants, relecture du DMN, absence de circuit, déterminisme,
  aller-retour, durées).

## Les chiffres

| | tous les exemplaires (`synthese.md`) | un exemplaire par contenu (`synthese-distincts.md`) |
|---|---|---|
| modèles BPMN 2.0 | 618 807 | 321 704 |
| lus | 602 650 | 319 651 |
| non lus (vides, sans processus, 1 XML mal formé) | 16 157 | 2 053 |
| exceptions pendant la transformation | 0 | 0 |
| invariants 8/8, DMN relu conforme, DRD sans circuit, déterminisme | tous les modèles lus | tous les modèles lus |

La collection contient beaucoup de copies : un même exemple fourni par
Signavio y figure plusieurs dizaines de milliers de fois. Le chiffre à
citer est donc celui des modèles distincts, 319 651 lus sur 321 704. Deux
modèles sont tenus pour identiques quand ils ont la même liste triée de
formes (type et libellé) et de flux (`outils/signatures_sapsam.py`).

Ce banc mesure la robustesse, pas la justesse : la collection n'a pas de
référence experte.

## Rejouer

    python -I outils/banc_sapsam.py sap_sam_2022.zip CHEMIN_APPLICATION SORTIE --processus N
    python -I outils/signatures_sapsam.py sap_sam_2022.zip SORTIE --processus N
    python -I outils/synthese_sapsam.py SORTIE
    python -I outils/synthese_sapsam.py SORTIE --distincts

Les résultats par modèle (`SORTIE/resultats/`, `SORTIE/signatures/`,
environ 540 Mo) ne sont pas joints ; ils sont reproduits par ces commandes.
