# Effet des extensions sur le catalogue de patrons

Chaque diagramme est transformé avec **toutes** les extensions actives (cinq depuis la version 1.3.0) ; les variables de condition proposées (P7) sont acceptées par un arbitrage pour que l'effet apparaisse dans le DRD. Colonnes : référence (algorithme sans extension) puis avec extensions, D / I / KS / BKM / exigences / points soumis à l'expert ; puis les tables de décision produites (règles écrites en FEEL sur le total, tables exécutables). Sorties dans ce dossier (`.drd.dmn`, `.rapport.json`). Régénération : `python -X utf8 outils/resultats_extensions.py`.

| Id | Référence D/I/KS/BKM/E/expert | Avec extensions | Tables (règles FEEL / total, exécutables) | Changement |
|---|---|---|---|---|
| A01 | 1/1/0/0/1/0 | 1/1/0/0/1/0 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| A02 | 1/1/0/0/1/0 | 1/1/0/0/1/0 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| A03 | 1/0/0/0/0/1 | 1/0/0/0/0/1 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| A04 | 1/0/1/0/1/1 | 1/0/1/0/1/1 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| A05 | 1/0/0/1/1/1 | 1/0/0/1/1/1 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| A06 | 1/1/0/0/1/0 | 1/1/0/0/1/0 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| A07 | 1/1/0/0/1/0 | 1/1/0/0/1/0 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| A08 | 1/1/0/0/1/1 | 1/1/1/0/2/1 | 2 / 2, 1 | sources de 0 à 1 ; exigences de 1 à 2 ; 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| A09 | 1/1/0/0/1/1 | 1/1/1/0/2/1 | 2 / 2, 1 | sources de 0 à 1 ; exigences de 1 à 2 ; 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| A10 | 2/1/0/0/2/0 | 2/1/0/0/2/0 | 4 / 4, 2 | 2 table(s), 4/4 règle(s) FEEL, exécutable(s) : 2 |
| A11 | 2/2/1/0/4/3 | 2/2/2/0/5/3 | 4 / 4, 2 | sources de 1 à 2 ; exigences de 4 à 5 ; 2 table(s), 4/4 règle(s) FEEL, exécutable(s) : 2 |
| B01 | 1/1/0/0/1/0 | 1/1/0/0/1/0 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| B02 | 1/2/0/0/2/0 | 1/2/0/0/2/0 | - | aucun |
| B03 | 0/0/0/0/0/1 | 0/0/0/0/0/1 | - | 1 candidat(s) proposé(s) par l'indice sémantique |
| B04 | 1/1/0/0/1/0 | 1/1/0/0/1/0 | 0 / 2, 0 | 1 table(s), 0/2 règle(s) FEEL |
| B05 | 2/2/0/0/2/0 | 2/2/0/0/2/0 | 4 / 4, 2 | 2 table(s), 4/4 règle(s) FEEL, exécutable(s) : 2 |
| B06 | 2/2/0/0/2/2 | 2/2/0/0/2/2 | - | aucun |
| B07 | 2/0/0/0/1/1 | 2/0/0/0/1/1 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| B08 | 2/1/1/0/4/1 | 2/1/1/0/4/1 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| B09 | 1/1/0/0/1/0 | 1/1/0/0/1/0 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| B10 | 1/2/0/0/2/1 | 1/2/0/0/2/1 | - | aucun |
| B11 | 1/0/0/0/0/0 | 1/0/0/0/0/0 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| B12 | 1/1/0/0/1/0 | 1/1/0/0/1/0 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| B13 | 1/1/0/0/1/0 | 1/1/0/0/1/0 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| C01 | 0/0/0/0/0/1 | 1/1/0/0/1/0 | 2 / 2, 1 | décisions de 0 à 1 ; données d'entrée de 0 à 1 ; exigences de 0 à 1 ; points expert de 1 à 0 ; 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| C02 | 0/0/0/0/0/1 | 1/1/0/0/1/0 | 2 / 2, 1 | décisions de 0 à 1 ; données d'entrée de 0 à 1 ; exigences de 0 à 1 ; points expert de 1 à 0 ; 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| C03 | 0/0/0/0/0/1 | 1/0/0/0/0/0 | 2 / 2, 1 | décisions de 0 à 1 ; points expert de 1 à 0 ; 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| C04 | 0/0/0/0/0/1 | 1/2/0/0/2/0 | 3 / 3, 1 | décisions de 0 à 1 ; données d'entrée de 0 à 2 ; exigences de 0 à 2 ; points expert de 1 à 0 ; 1 table(s), 3/3 règle(s) FEEL, exécutable(s) : 1 ; noms suggérés de 0 à 1 |
| C05 | 0/0/0/0/0/1 | 0/0/0/0/0/1 | - | 1 candidat(s) proposé(s) par l'indice sémantique |
| C06 | 1/1/0/0/1/1 | 1/1/1/0/2/1 | 2 / 2, 1 | sources de 0 à 1 ; exigences de 1 à 2 ; 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| C07 | 1/0/0/0/0/0 | 1/0/0/0/0/0 | - | aucun |
| C08 | 1/0/0/0/0/1 | 1/0/0/0/0/1 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |
| C09 | 0/0/0/0/0/1 | 0/0/0/0/0/1 | - | 1 candidat(s) proposé(s) par l'indice sémantique |
| C10 | 1/1/0/0/1/0 | 1/1/0/0/1/0 | 2 / 2, 1 | 1 table(s), 2/2 règle(s) FEEL, exécutable(s) : 1 |

Total : 30 tables de décision, 61 règles dont 59 écrites en FEEL, 29 tables exécutables ; 4 patrons gagnent au moins une décision ; 4 noms suggérés, dont 3 par l'algorithme sans extension ; 3 candidats proposés par le seul indice sémantique.

