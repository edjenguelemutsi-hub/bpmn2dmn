# Registre des expérimentations

Ce dossier est alimenté automatiquement : chaque extraction d'un DRD à
partir d'un modèle BPMN y ajoute **une ligne**, que l'extraction soit lancée
par la ligne de commande (`python cli.py transformer …`, `python cli.py
valider …`), par l'application web (bouton « Extraire DRD », y compris après
arbitrage) ou par le catalogue de patrons. La table est le résumé de toutes
les expérimentations ; les analyses et projections se font à partir d'elle.

## Fichiers

| Fichier | Contenu |
|---|---|
| `registre.csv` | La table, une ligne par expérimentation (séparateur « ; », UTF-8, point décimal). C'est la source de vérité. |
| `registre.xlsx` | Le même contenu en classeur Excel, régénéré à chaque ligne : feuille « Expérimentations » (en-tête figé, filtre automatique), feuille « Synthèse » (nombre, moyenne, minimum, maximum, somme de chaque grandeur), feuille « Dictionnaire » (définition de chaque colonne), feuille « Campagnes » si des campagnes massives ont été consignées. |
| `campagnes.csv` | Une ligne par campagne massive (`python cli.py campagne N`) : nombre de modèles, décisions, exigences, points experts, divergences, durée. Le fichier n'existe qu'à partir de la première campagne consignée. |
| `dictionnaire-colonnes.md` | La définition de chaque colonne, groupe par groupe. |
| `sorties/` | Pour chaque expérience `EXP-nnnnnn_<code>` : le modèle BPMN soumis, le DRD produit (`.drd.dmn`) et le rapport détaillé (`.rapport.json`). Chaque ligne du registre reste ainsi vérifiable. |
| `journaux/` | Les journaux de deux campagnes massives : `campagne-10-millions-2026-09-04.log` (10 000 000 modèles générés, 9 processus, 15 147 s, aucune divergence ; journal du 4 septembre 2026, antérieur à la version 1.2) et `campagne-30000.log` (30 000 modèles, graines 2 000 000 à 2 029 999). Les versions 1.2.1 et 1.3.0 ont chacune rejoué 10 000 modèles, graines 1 à 10 000, sans divergence (`campagnes.csv`). |
| `evaluation-indices-kappa-2026-11-16.md` | La mesure des variantes du prédicat kappa sur le corpus de validation, version 1.3.0 (`python -X utf8 outils/evaluer-indices.py`). |

## Versions des lignes du registre

Les lignes étiquetées 1.1.0 (du 8 septembre au 6 octobre 2026) viennent
d'une version intermédiaire non publiée, entre la 1.0.0 et la 1.2.0 ; la
ligne EXP-000160 (13 novembre 2026, application web) est de la version
1.2.0 ; les vingt lignes « validation corpus » du 15 novembre 2026
(EXP-000161 à EXP-000180) sont celles de la version 1.2.1, les vingt
suivantes (EXP-000181 à EXP-000200), du 16 novembre 2026, celles de la
version 1.3.0. Hors numéro, horodatage, version et durées, ces deux séries
sont identiques.

Les lignes EXP-000201 et EXP-000202 (version 1.3.0) rejouent la validation de
`corpus/fimex.bpmn` et de `jeux-test-camunda/07-bourse-etudes.bpmn`, dont le
libellé du bassin s'écrit « e-GUCE - module e-GOV (MINCOMMERCE) » et
« Université - Service des bourses ». Les fichiers ayant changé, les codes des
modèles changent ; ce libellé n'est pas lu par la transformation, et les
grandeurs sont celles des lignes EXP-000186 et EXP-000197, durées mises à part. Les
rapports conservés des lignes antérieures gardent leur texte d'origine : la
question posée pour un candidat sans indice y est écrite avec l'ancienne
ponctuation. Les rapports conservés jusqu'à la ligne EXP-000201 gardent aussi l'ancien motif d'une annotation proposée comme
modèle de connaissance métier, « (règle exécutable) », que l'outil écrit
désormais « (elle énonce une règle, dont la logique reste à écrire) » : le
nœud est posé sans logique. Il n'y a pas d'autre différence.

Depuis la version 1.3.0, `evenements-conditionnels`, `donnees-processus` et
`noms-suggeres` font partie de l'algorithme raffiné et ne sont plus des
extensions. Les lignes antérieures dont la colonne `variante` les nomme
gardent leur libellé d'origine ; pour rejouer une telle ligne, ces trois
noms sont à retirer de la liste passée à `--extensions`.

## Le code de référence du modèle

Chaque modèle reçoit un code `nom-empreinte` : le nom du fichier abrégé
(lettres, chiffres, tirets) suivi des huit premiers caractères de
l'empreinte SHA-256 de son contenu. Un même fichier soumis dix fois garde le
même code (dix lignes, un modèle) ; un fichier modifié reçoit un nouveau
code. La colonne `arbitrages` distingue la première extraction (0) des
réapplications avec verdicts de l'expert.

## Les grandeurs

104 colonnes, en onze groupes : identification ; composition du
modèle source (activités par type, passerelles, événements, données,
annotations, flux, couloirs) ; détection des décisions (|DA|, |DA*|, indices
de corroboration par position et par lexique, candidats non corroborés,
activités hors définition) ; DRD extrait (décisions, données d'entrée,
sources de connaissance, BKM, exigences IR/KR/AR) ; patrons appliqués
(P2 objets et data stores, P3 événements, P4 dépendances, P5 rôles, P6
annotations selon leur verdict) ; périmètre d'automatisation (points soumis
à l'expert par catégorie, éléments écartés, questions par décision, part des
règles fermées et ouvertes) ; vérification (acyclicité, invariants, relecture
du DMN, aller-retour) ; mesure contre la référence experte quand un fichier
`.gold` accompagne le modèle (précision, rappel) ; structure du DRD (densité,
profondeur, degrés entrants, décisions de tête, composantes connexes) ;
durées ; logique de décision (tables et règles, avec l'extension
« logique »). Le détail est dans `dictionnaire-colonnes.md`.

## Commandes

```
python cli.py registre                 # synthèse
python cli.py registre --dernieres 10  # les dix dernières lignes
python cli.py registre --excel         # régénérer le classeur
python cli.py transformer modele.bpmn --sans-registre   # ne pas consigner
python cli.py servir --registre D:\mes-experimentations  # autre dossier
```

Variables d'environnement : `BPMN2DMN_REGISTRE=<dossier>` déplace le
registre, `BPMN2DMN_SANS_REGISTRE=1` le suspend.

Le classeur `registre.xlsx` peut rester ouvert dans Excel pendant les
extractions : s'il est verrouillé, une copie datée est déposée à côté et le
fichier CSV, lui, est toujours à jour.

## Colonnes ajoutées par la version 1.2

Six colonnes, en fin de table : `da_semantique` et `da_semantique_seul`
(candidats à indice sémantique, candidats proposés par ce seul indice ;
remplies avec l'extension « indice-semantique »), `tables_decision`,
`regles`, `regles_feel` et `tables_executables` (remplies avec l'extension
« logique »). Un registre écrit sans ces colonnes est migré en place à la
première écriture : l'en-tête est complété, les lignes existantes gardent
leur numéro et leurs valeurs, les colonnes nouvelles restent vides pour
elles ; aucune ligne n'est perdue et aucun fichier n'est renommé.

Depuis la version 1.2.1, l'indice de position (colonnes `da_position_seule`,
`da_deux_indices`, `hors_definition`) ne compte que les activités
immédiatement suivies d'une passerelle exclusive ou inclusive de branchement
(au moins deux flux sortants).
