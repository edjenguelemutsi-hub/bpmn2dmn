# Banc SAP-SAM : synthèse (un exemplaire par modèle au contenu identique)

Fichiers CSV traités : 103 ; modèles BPMN 2.0 : 321704 ; lus : 319651 ; non lus : 2053.

## Modèles non lus

| motif | modèles |
|---|---|
| Aucun processus BPMN non vide dans le fichier. | 2051 |
| modèle vide | 1 |
| XML mal formé : not well-formed (invalid token): line 1, column 794 | 1 |

Exceptions pendant la transformation : 0.


## Robustesse

| variante | modèles | invariants 8/8 | DMN relu conforme | DRD sans circuit | déterminisme | aller-retour (testés / exacts) | durée moyenne (ms) | médiane | 99e centile | max |
|---|---|---|---|---|---|---|---|---|---|---|
| reference | 319651 | 319651 | 319651 | 319651 | 319651 | 35339 / 35339 | 4.98 | 2.37 | 41.32 | 941.5 |
| definition-etendue | 319651 | 319651 | 319651 | 319651 | 319651 | 91417 / 91417 | 9.09 | 4.42 | 54.26 | 1540.0 |
| definition-etendue+indice-semantique | 319651 | 319651 | 319651 | 319651 | 319651 | 170193 / 170193 | 38.65 | 22.45 | 233.73 | 5712.2 |

## Résultats par variante

| variante | modeles | activites | activites_utilisateur | activites_regle_metier | activites_generiques | da_candidats | da_retenus | da_position_seule | da_lexical_seul | da_deux_indices | decisions | ef_exigences | points_expert | activites_generiques_corroborees | modèles sans décision | points par décision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reference | 319651 | 3273261 | 128839 | 10008 | 2781523 | 271887 | 62594 | 35450 | 17544 | 9600 | 62594 | 16731 | 860953 | 620499 | 284312 | 13.75 |
| definition-etendue | 319651 | 3273261 | 128839 | 10008 | 2781523 | 271887 | 170621 | 35450 | 17544 | 9600 | 170621 | 49448 | 798782 | 0 | 228234 | 4.68 |
| definition-etendue+indice-semantique | 319651 | 3273261 | 128839 | 10008 | 2781523 | 271887 | 340599 | 35450 | 17544 | 9600 | 340599 | 84941 | 699509 | 0 | 149458 | 2.05 |

## Tâches de règle métier dotées d'une table remplie par le modélisateur

| variante | tâches | retenues comme décision |
|---|---|---|
| reference | 46 | 40 |
| definition-etendue | 46 | 40 |
| definition-etendue+indice-semantique | 46 | 40 |

## Par langue des libellés (variante de référence, puis définition étendue)


### reference

| langue | modèles | activités | candidats DA | décisions | points expert | modèles sans décision | points par décision |
|---|---|---|---|---|---|---|---|
| EN | 136378 | 1443866 | 111154 | 34136 | 459406 | 118590 | 13.46 |
| DE | 65112 | 742057 | 73378 | 13507 | 166048 | 56940 | 12.29 |
| autre | 41879 | 255584 | 21627 | 3128 | 55055 | 39544 | 17.60 |
| PT | 23819 | 283414 | 17795 | 2904 | 57509 | 22127 | 19.80 |
| IT | 17636 | 233614 | 10724 | 1620 | 46166 | 16614 | 28.50 |
| ES | 14261 | 150448 | 16905 | 3249 | 35854 | 12359 | 11.04 |
| FR | 10572 | 98074 | 13409 | 2712 | 26792 | 8967 | 9.88 |
| ? | 6420 | 29578 | 2567 | 403 | 5604 | 6103 | 13.91 |
| NL | 3574 | 36626 | 4328 | 935 | 8519 | 3068 | 9.11 |

### definition-etendue

| langue | modèles | activités | candidats DA | décisions | points expert | modèles sans décision | points par décision |
|---|---|---|---|---|---|---|---|
| EN | 136378 | 1443866 | 111154 | 137930 | 399297 | 65336 | 2.89 |
| DE | 65112 | 742057 | 73378 | 13884 | 165918 | 56669 | 11.95 |
| autre | 41879 | 255584 | 21627 | 3714 | 54637 | 39087 | 14.71 |
| PT | 23819 | 283414 | 17795 | 3186 | 57326 | 21934 | 17.99 |
| IT | 17636 | 233614 | 10724 | 2242 | 45972 | 16136 | 20.50 |
| ES | 14261 | 150448 | 16905 | 3383 | 35801 | 12269 | 10.58 |
| FR | 10572 | 98074 | 13409 | 4794 | 25778 | 7711 | 5.38 |
| ? | 6420 | 29578 | 2567 | 403 | 5604 | 6103 | 13.91 |
| NL | 3574 | 36626 | 4328 | 1085 | 8449 | 2989 | 7.79 |

### definition-etendue+indice-semantique

| langue | modèles | activités | candidats DA | décisions | points expert | modèles sans décision | points par décision |
|---|---|---|---|---|---|---|---|
| EN | 136378 | 1443866 | 111154 | 186212 | 366301 | 50195 | 1.97 |
| DE | 65112 | 742057 | 73378 | 70171 | 134148 | 28420 | 1.91 |
| autre | 41879 | 255584 | 21627 | 18475 | 44856 | 29267 | 2.43 |
| PT | 23819 | 283414 | 17795 | 19470 | 48319 | 14056 | 2.48 |
| IT | 17636 | 233614 | 10724 | 19136 | 38000 | 7889 | 1.99 |
| ES | 14261 | 150448 | 16905 | 13330 | 31955 | 6815 | 2.40 |
| FR | 10572 | 98074 | 13409 | 9145 | 23379 | 5369 | 2.56 |
| ? | 6420 | 29578 | 2567 | 1399 | 5170 | 5595 | 3.70 |
| NL | 3574 | 36626 | 4328 | 3261 | 7381 | 1852 | 2.26 |
