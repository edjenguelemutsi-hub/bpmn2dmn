# Banc SAP-SAM : synthèse

Fichiers CSV traités : 103 ; modèles BPMN 2.0 : 618807 ; lus : 602650 ; non lus : 16157.

## Modèles non lus

| motif | modèles |
|---|---|
| modèle vide | 13301 |
| Aucun processus BPMN non vide dans le fichier. | 2855 |
| XML mal formé : not well-formed (invalid token): line 1, column 794 | 1 |

Exceptions pendant la transformation : 0.


## Robustesse

| variante | modèles | invariants 8/8 | DMN relu conforme | DRD sans circuit | déterminisme | aller-retour (testés / exacts) | durée moyenne (ms) | médiane | 99e centile | max |
|---|---|---|---|---|---|---|---|---|---|---|
| reference | 602650 | 602650 | 602650 | 602650 | 602650 | 130222 / 130222 | 4.25 | 2.08 | 38.70 | 941.5 |
| definition-etendue | 602650 | 602650 | 602650 | 602650 | 602650 | 263602 / 263602 | 7.62 | 3.75 | 49.81 | 1540.0 |
| definition-etendue+indice-semantique | 602650 | 602650 | 602650 | 602650 | 602650 | 375235 / 375235 | 26.50 | 8.50 | 194.90 | 6584.8 |

## Résultats par variante

| variante | modeles | activites | activites_utilisateur | activites_regle_metier | activites_generiques | da_candidats | da_retenus | da_position_seule | da_lexical_seul | da_deux_indices | decisions | ef_exigences | points_expert | activites_generiques_corroborees | modèles sans décision | points par décision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reference | 602650 | 5153716 | 159646 | 97882 | 4202900 | 506236 | 165641 | 97672 | 23089 | 44880 | 165641 | 64578 | 1448564 | 982104 | 472428 | 8.75 |
| definition-etendue | 602650 | 5153716 | 159646 | 97882 | 4202900 | 506236 | 364298 | 97672 | 23089 | 44880 | 364298 | 103137 | 1371043 | 0 | 339048 | 3.76 |
| definition-etendue+indice-semantique | 602650 | 5153716 | 159646 | 97882 | 4202900 | 506236 | 615493 | 97672 | 23089 | 44880 | 615493 | 144182 | 1223548 | 0 | 227415 | 1.99 |

## Tâches de règle métier dotées d'une table remplie par le modélisateur

| variante | tâches | retenues comme décision |
|---|---|---|
| reference | 42869 | 42863 |
| definition-etendue | 42869 | 42863 |
| definition-etendue+indice-semantique | 42869 | 42863 |

## Par langue des libellés (variante de référence, puis définition étendue)


### reference

| langue | modèles | activités | candidats DA | décisions | points expert | modèles sans décision | points par décision |
|---|---|---|---|---|---|---|---|
| EN | 328584 | 2687903 | 267875 | 108961 | 884611 | 241537 | 8.12 |
| DE | 130060 | 1179723 | 131870 | 38837 | 282083 | 98052 | 7.26 |
| autre | 50876 | 298073 | 26428 | 3824 | 64990 | 48005 | 17.00 |
| PT | 31870 | 356588 | 23722 | 3522 | 73361 | 29751 | 20.83 |
| IT | 20155 | 272238 | 12459 | 1871 | 53961 | 18954 | 28.84 |
| ES | 15859 | 167333 | 20413 | 4118 | 41365 | 13582 | 10.04 |
| FR | 11915 | 113316 | 15850 | 3065 | 31915 | 10102 | 10.41 |
| ? | 9153 | 35897 | 2891 | 432 | 6570 | 8815 | 15.21 |
| NL | 4178 | 42645 | 4728 | 1011 | 9708 | 3630 | 9.60 |

### definition-etendue

| langue | modèles | activités | candidats DA | décisions | points expert | modèles sans décision | points par décision |
|---|---|---|---|---|---|---|---|
| EN | 328584 | 2687903 | 267875 | 302555 | 809532 | 111488 | 2.68 |
| DE | 130060 | 1179723 | 131870 | 39300 | 281932 | 97724 | 7.17 |
| autre | 50876 | 298073 | 26428 | 4510 | 64502 | 47457 | 14.30 |
| PT | 31870 | 356588 | 23722 | 3865 | 73121 | 29524 | 18.92 |
| IT | 20155 | 272238 | 12459 | 2743 | 53708 | 18312 | 19.58 |
| ES | 15859 | 167333 | 20413 | 4263 | 41306 | 13485 | 9.69 |
| FR | 11915 | 113316 | 15850 | 5446 | 30742 | 8705 | 5.64 |
| ? | 9153 | 35897 | 2891 | 432 | 6570 | 8815 | 15.21 |
| NL | 4178 | 42645 | 4728 | 1184 | 9630 | 3538 | 8.13 |

### definition-etendue+indice-semantique

| langue | modèles | activités | candidats DA | décisions | points expert | modèles sans décision | points par décision |
|---|---|---|---|---|---|---|---|
| EN | 328584 | 2687903 | 267875 | 393408 | 737471 | 93205 | 1.87 |
| DE | 130060 | 1179723 | 131870 | 126590 | 245027 | 43662 | 1.94 |
| autre | 50876 | 298073 | 26428 | 20667 | 53806 | 36689 | 2.60 |
| PT | 31870 | 356588 | 23722 | 21851 | 63054 | 20800 | 2.89 |
| IT | 20155 | 272238 | 12459 | 22007 | 44526 | 9163 | 2.02 |
| ES | 15859 | 167333 | 20413 | 15326 | 37029 | 7555 | 2.42 |
| FR | 11915 | 113316 | 15850 | 10326 | 28123 | 6007 | 2.72 |
| ? | 9153 | 35897 | 2891 | 1544 | 6071 | 8233 | 3.93 |
| NL | 4178 | 42645 | 4728 | 3774 | 8441 | 2101 | 2.24 |
