# Banc d'essai ouvert : synthèse

Modèles : 3761 (3754 lus, 7 en échec de lecture) ; durée totale 139 s.
Variantes : référence et « definition-etendue » sur tous les modèles lus ; « definition-etendue + indice-semantique » : oui.

## Robustesse de la chaîne (variante de référence)

| contrôle | modèles concernés | conformes | taux |
|---|---|---|---|
| invariants 8/8 respectés | 3754 | 3754 | 100.0 % |
| DMN produit relu conforme | 3754 | 3754 | 100.0 % |
| DRD sans circuit | 3754 | 3754 | 100.0 % |
| aller-retour T(T⁻¹(M)) = M | 26 | 26 | 100.0 % |
| deux exécutions identiques | 3754 | 3754 | 100.0 % |

Durée moyenne d'une extraction complète : 3.84 ms (maximum 17.1 ms).

## Variante de référence

### Par collection

| collection | modèles | lus | activités | candidats DA | retenus DA* | position seule | lexique seul | deux | non corroborés | hors définition corroborées | décisions | exigences | points expert | questions par décision | modèles sans décision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bfr | 3732 | 3732 | 32456 | 114 | 16 | 16 | 0 | 0 | 98 | 4788 | 16 | 8 | 4891 | 305.69 | 3719 |
| miwg | 22 | 22 | 213 | 79 | 32 | 14 | 6 | 12 | 47 | 13 | 32 | 23 | 71 | 2.22 | 9 |

### bpmn-for-research, par langue du cours

| langue | modèles | lus | activités | candidats DA | retenus DA* | position seule | lexique seul | deux | non corroborés | hors définition corroborées | décisions | exigences | points expert | questions par décision | modèles sans décision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DE | 3530 | 3530 | 30616 | 113 | 16 | 16 | 0 | 0 | 97 | 4383 | 16 | 8 | 4485 | 280.31 | 3517 |
| EN | 202 | 202 | 1840 | 1 | 0 | 0 | 0 | 0 | 1 | 405 | 0 | 0 | 406 | - | 202 |

## Variante « definition-etendue »

Les activités de tout type sont candidates dès qu'un indice les corrobore ; retenues avec les deux indices, soumises à l'expert avec un seul. Les colonnes « position seule », « lexique seul » et « deux » comptent les décisions retenues selon les indices de la définition de référence ; « non corroborés » compte les candidats soumis à l'expert.

### Par collection

| collection | modèles | lus | activités | candidats DA | retenus DA* | position seule | lexique seul | deux | non corroborés | hors définition corroborées | décisions | exigences | points expert | questions par décision | modèles sans décision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bfr | 3732 | 3732 | 32456 | 114 | 136 | 16 | 0 | 0 | 4766 | 0 | 136 | 80 | 4805 | 35.33 | 3639 |
| miwg | 22 | 22 | 213 | 79 | 33 | 14 | 6 | 12 | 59 | 0 | 33 | 23 | 70 | 2.12 | 9 |

### bpmn-for-research, par langue du cours

| langue | modèles | lus | activités | candidats DA | retenus DA* | position seule | lexique seul | deux | non corroborés | hors définition corroborées | décisions | exigences | points expert | questions par décision | modèles sans décision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DE | 3530 | 3530 | 30616 | 113 | 32 | 16 | 0 | 0 | 4464 | 0 | 32 | 16 | 4472 | 139.75 | 3506 |
| EN | 202 | 202 | 1840 | 1 | 104 | 0 | 0 | 0 | 302 | 0 | 104 | 64 | 333 | 3.20 | 133 |

### bpmn-for-research, par exercice

| exercice | modèles | lus | activités | candidats DA | retenus DA* | position seule | lexique seul | deux | non corroborés | hors définition corroborées | décisions | exigences | points expert | questions par décision | modèles sans décision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 1209 | 1209 | 10694 | 51 | 33 | 4 | 0 | 0 | 1756 | 0 | 33 | 2 | 1780 | 53.94 | 1181 |
| 02 | 1088 | 1088 | 7139 | 23 | 97 | 8 | 0 | 0 | 1991 | 0 | 97 | 73 | 2006 | 20.68 | 1029 |
| 03 | 864 | 864 | 5713 | 6 | 4 | 2 | 0 | 0 | 871 | 0 | 4 | 5 | 871 | 217.75 | 860 |
| 04 | 571 | 571 | 8910 | 34 | 2 | 2 | 0 | 0 | 148 | 0 | 2 | 0 | 148 | 74.00 | 569 |

### bpmn-for-research, diagrammes des participants et corrigés

| genre | modèles | lus | activités | candidats DA | retenus DA* | position seule | lexique seul | deux | non corroborés | hors définition corroborées | décisions | exigences | points expert | questions par décision | modèles sans décision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| resultats | 3722 | 3722 | 32358 | 114 | 134 | 16 | 0 | 0 | 4753 | 0 | 134 | 78 | 4792 | 35.76 | 3630 |
| solution | 10 | 10 | 98 | 0 | 2 | 0 | 0 | 0 | 13 | 0 | 2 | 2 | 13 | 6.50 | 9 |

### Robustesse de la chaîne avec « definition-etendue »

| contrôle | modèles concernés | conformes | taux |
|---|---|---|---|
| invariants 8/8 respectés | 3754 | 3754 | 100.0 % |
| DMN produit relu conforme | 3754 | 3754 | 100.0 % |
| DRD sans circuit | 3754 | 3754 | 100.0 % |
| aller-retour T(T⁻¹(M)) = M (modèles avec décision) | 106 | 106 | 100.0 % |
| deux exécutions identiques | 3754 | 3754 | 100.0 % |

Charge laissée à l'expert avec « definition-etendue » : points soumis par modèle, moyenne 1.30, médiane 1.0, maximum 16 ; questions par décision inférée : moyenne 1.84, médiane 1.00 ; modèles avec au moins une décision : 106 sur 3754.

## Types d'activités rencontrés

| type | activités | part |
|---|---|---|
| task | 32139 | 98.4 % |
| autres | 346 | 1.1 % |
| userTask | 131 | 0.4 % |
| serviceTask | 44 | 0.1 % |
| businessRuleTask | 9 | 0.0 % |

La définition de référence des candidats (tâches utilisateur, tâches de règle métier, sous-processus repliés) ne couvre que 0.4 % des activités de ces collections, où la tâche générique domine ; les activités hors définition corroborées par un indice sont comptées à part (colonne « hors définition corroborées »), l'extension « definition-etendue » les retient.

## Charge laissée à l'expert (variante de référence)

Points soumis à l'expert par modèle : moyenne 1.32, médiane 1.0, maximum 16 ; questions par décision inférée (modèles avec au moins une décision) : moyenne 2.94, médiane 2.00.

| points soumis à l'expert | modèles |
|---|---|
| 0 | 829 |
| 1 | 1273 |
| 2 | 1398 |
| 3 | 192 |
| 4 | 37 |
| 5 | 15 |
| 6 | 3 |
| 7 | 3 |
| 10 et plus | 4 |

## Variante « definition-etendue + indice-semantique »

L'indice sémantique ne retient jamais seul : il propose. Sur une activité hors définition, il compte comme second indice avec la position. Le score d'un libellé est calculé isolément : il ne dépend que de ce libellé. Les colonnes donnent, par langue, les activités que le modèle de langue juge décisionnelles, les candidats que le seul indice sémantique propose à l'expert, et l'effet sur les décisions retenues et les points soumis à l'expert.

| collection / langue | modèles | activités | jugées décisionnelles par l'indice | candidats DA | proposés par le seul indice sémantique | décisions retenues (étendue) | décisions retenues (étendue + sémantique) | points expert (étendue) | points expert (étendue + sémantique) |
|---|---|---|---|---|---|---|---|---|---|
| bfr/EN | 202 | 1840 | 420 | 1 | 0 | 104 | 132 | 333 | 317 |
| bfr/DE | 3530 | 30616 | 6680 | 113 | 18 | 32 | 2477 | 4472 | 2656 |
| miwg | 22 | 213 | 53 | 79 | 10 | 33 | 33 | 70 | 70 |

## Modèles non lus

| motif | modèles |
|---|---|
| Aucun processus BPMN non vide dans le fichier. | 7 |

