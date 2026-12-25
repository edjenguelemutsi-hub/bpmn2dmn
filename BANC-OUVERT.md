# Banc d'essai ouvert : le transformateur sur des modèles écrits par d'autres

Version 1.3.0 (16 novembre 2026). Ce qui la sépare des versions 1.2.0 et
1.2.1 est dit dans les deux sections « Ce qui sépare les versions ».

Le corpus de validation de l'outil (vingt modèles, référence experte, 59
décisions) a été écrit et annoté par l'auteur ; sa portée statistique est
limitée. Ce banc d'essai soumet le transformateur à deux collections
publiques de modèles BPMN dessinés par d'autres, sans référence experte. Il
mesure la robustesse de la chaîne et la charge réelle laissée à l'expert,
pas la précision. Il montre aussi l'effet de la langue des libellés sur le
lexique fermé L.

Les chiffres ci-dessous viennent de `banc-ouvert/synthese.md` et
`banc-ouvert/resultats.csv`, produits par
`python -X utf8 outils/banc-ouvert.py` après
`python -X utf8 outils/telecharger-banc.py`.

## Les collections

| Collection | Modèles | Origine | Langue des libellés | Conditions d'usage |
|---|---|---|---|---|
| bpmn-for-research (bfr) | 3 739 | diagrammes dessinés par les participants de formations BPMN de Camunda, quatre exercices (expédition de marchandises, recours, scoring de crédit, restaurant en libre-service), plus le corrigé de chaque exercice | allemand (3 537) et anglais (202) | usage académique et de recherche seulement, lien vers https://github.com/camunda/bpmn-for-research à conserver |
| bpmn-miwg-test-suite (miwg) | 22 | modèles de référence du BPMN Model Interchange Working Group de l'OMG | anglais (48 des 213 activités libellées « Task 1 », « Task 2 »...) | OMG, https://github.com/bpmn-miwg/bpmn-miwg-test-suite |

Les deux collections retenues sont des fichiers BPMN 2.0 XML, lisibles
tels quels. La collection SAP Signavio Academic Models (Zenodo, 7012043) est
au format propre à Signavio et sa licence interdit de la redistribuer : elle
fait l'objet d'un banc à part, par conversion, décrit dans
`banc-sap-sam/LISEZ-MOI.md`. La collection de l'initiative académique BPM
(BPMAI, Zenodo), dans le même format, n'a pas été traitée.

## Le protocole

Chaque modèle est lu par le parseur (un échec est consigné avec son motif),
puis transformé dans trois variantes :

1. **référence** : l'algorithme raffiné, sans extension. Les candidats sont
   les tâches utilisateur, les tâches de règle métier et les sous-processus
   repliés, corroborés par la position ou le lexique (l'outil tel que
   publié) ;
2. **definition-etendue** : toute activité, quel que soit son type, devient
   candidate dès qu'un indice la corrobore ; elle est retenue avec les deux
   indices et soumise à l'expert avec un seul ;
3. **definition-etendue + indice-semantique** : l'indice sémantique s'ajoute
   comme indice ; sur une activité hors définition il compte comme second
   indice avec la position ; seul, il propose sans retenir.

Pour chaque variante : invariants, relecture du DMN produit, aller-retour
T(T⁻¹(M)) = M sur le DRD que la transformation vient de produire, quand il
a une décision, déterminisme (deux exécutions
identiques), durées, et toutes les grandeurs du registre. Aucun arbitrage
n'est appliqué. Dans les trois variantes, une activité a l'indice de
position quand elle est immédiatement suivie d'une passerelle exclusive ou
inclusive de branchement (au moins deux flux sortants).

## Résultats

**Lecture et robustesse.** 3 754 modèles lus sur 3 761 ; les 7 autres sont
des diagrammes vides (aucun processus non vide). Sur les 3 754 modèles et
dans chaque variante : invariants 8/8 respectés, DMN relu conforme, DRD sans
circuit, aller-retour exact sur tous les modèles qui ont une décision (26
en référence, 106 avec la définition étendue), deux exécutions identiques.
Durée moyenne d'une extraction complète : de l'ordre de 4 ms, maximum de
quelques dizaines de millisecondes (3,8 ms et 17 ms dans
`banc-ouvert/synthese.md`). Durée totale du banc, trois variantes, plongements
sémantiques compris : de deux à trois minutes (139 s dans
`banc-ouvert/synthese.md`).

**La définition de référence ne s'applique pas à ces collections.** La
tâche générique représente 98,4 % des 32 669 activités (tâches utilisateur
0,4 %, tâches de règle métier 0,03 %) : les participants d'une formation
ne typent pas leurs tâches. La variante de référence ne voit donc que 193
candidats et retient 48 décisions (16 dans bfr, toutes par la position ;
32 dans miwg) ; 3 719 des 3 732 modèles bfr n'ont aucune décision, et les
4 801 activités hors définition corroborées par un indice (4 788 dans bfr,
13 dans miwg) sont seulement signalées « hors définition ». C'est la limite
C01 du catalogue de patrons, observée à grande échelle, et la raison d'être
de l'extension « definition-etendue ».

**Avec la définition étendue, l'effet de la langue est net.** Sur les 202
modèles anglais, 104 décisions sont retenues (deux indices : un verbe de L
et une passerelle de branchement), 133 modèles sur 202 restent sans
décision ; sur les 3 530 modèles allemands, 32 décisions seulement (16
tâches typées retenues par la position, 16 activités hors définition qui
réunissent les deux indices, donc dont le libellé contient un verbe du
lexique), 3 506 modèles sans décision, et 4 464 candidats restent soumis à
l'expert, dont 4 367 avec un seul indice. Le lexique L ne contient aucun verbe
allemand : « prüfen », « auswählen », « entscheiden » lui échappent. C'est
la dépendance à une liste fermée, mesurée ici.

**L'indice sémantique lève cette dépendance, au prix d'erreurs visibles.**
Avec l'indice, les décisions retenues passent de 104 à 132 sur l'anglais et
de 32 à 2 477 sur l'allemand ; les points soumis à l'expert baissent de
4 472 à 2 656 sur l'allemand. Le score d'un libellé est calculé isolément :
il ne dépend que de ce libellé, et non des autres libellés du modèle ni de
l'ordre de traitement des modèles.

Un échantillon de 60 décisions allemandes retenues grâce au seul indice
sémantique a été tiré au sort (`banc-ouvert/echantillon-semantique-DE.md`).
50 désignent bien une étape de décision (« Widerspruch prüfen », « Regress
prüfen », « Lieferant auswählen ») et 10 non (« Versicherung
abschließen », souscrire l'assurance ; « Anfrage Warenversand »). Ce
comptage (50 sur 60, soit 83 %) vient d'un seul annotateur, l'auteur, sur
un tirage fait avec la version 1.2.0, donc avec une version antérieure de
l'indice de position et de l'indice sémantique (voir la section « Ce qui
sépare les versions 1.2.0 et 1.2.1 ») : il donne un ordre de grandeur, pas
une mesure de précision.

Sur les 213 activités de la collection miwg, l'indice en juge 53
décisionnelles. Aucune n'est l'une des 48 tâches sans nom métier
(« Task 1 », « Task 2 »...), mais on y trouve des notifications et des
opérations (« Notify Employee of Refusal », « Charge Credit Card ») : il
réagit au vocabulaire de la décision plus qu'au sens du libellé. C'est
pourquoi il propose au lieu de retenir.

**La charge laissée à l'expert.** Avec la définition étendue, un modèle
soumet en moyenne 1,30 point à l'expert (médiane 1, maximum 16). Rapportée
aux décisions inférées, la charge est de 1,84 question par décision en
moyenne des modèles (médiane 1,00). Cette moyenne ne porte que sur les 106
modèles qui ont au moins une décision retenue. En total sur total, ils
soumettent 268 questions pour 169 décisions, soit 1,6 par décision, contre
2,1 sur le corpus de validation.

La distribution des points par modèle que donne la synthèse est celle de la
variante de référence (moyenne 1,32, médiane 1, maximum 16) : 829 modèles
sans aucune question, 2 863 avec une à trois, 4 avec dix ou plus. Celle de
la définition étendue, calculée sur `banc-ouvert/resultats.csv`, en est très
proche : 838 modèles sans aucune question, 2 868 avec une à trois, 4 avec
dix ou plus.

| Variante | Décisions (bfr EN / bfr DE / miwg) | Points expert (bfr EN / DE / miwg) | Modèles bfr sans décision |
|---|---|---|---|
| référence | 0 / 16 / 32 | 406 / 4 485 / 71 | 3 719 |
| definition-etendue | 104 / 32 / 33 | 333 / 4 472 / 70 | 3 639 |
| definition-etendue + indice-semantique | 132 / 2 477 / 33 | 317 / 2 656 / 70 | 2 073 |

## Ce que le banc établit et ce qu'il n'établit pas

Il établit que la chaîne tient sur des fichiers venus d'ailleurs (lecture,
invariants, relecture, aller-retour, déterminisme, temps), que la
définition de référence des candidats présuppose un typage des tâches que
des modèles de formation n'ont pas, que le lexique fermé est aveugle à une
langue qu'il ne couvre pas, et que l'indice sémantique rend des décisions
lisibles dans cette langue. Il n'établit pas la précision ni le rappel du
transformateur sur ces modèles : il n'existe pas de référence experte pour
eux, et l'échantillon allemand est annoté par l'auteur seul, sur un tirage
fait avec la version 1.2.0 et une version antérieure de l'indice
sémantique. Une évaluation indépendante demanderait deux
annotateurs sur un tirage de ces modèles ; le banc en donne le protocole et
les fichiers.

## Ce qui sépare les versions 1.2.1 et 1.3.0

La version 1.3.0 intègre à l'algorithme raffiné trois généralisations qui
étaient des extensions : les données déclarées par le processus sont lues
comme des objets de données (patron P2), un événement conditionnel est
porteur de données (patron P3), et une décision retenue par la seule
position reçoit une suggestion de nom. Le banc a été rejoué en entier avec
cette base, puis sans ces trois règles, avec le même indice sémantique.
Les candidats, les décisions retenues et les points soumis à l'expert ne
dépendent pas de ces trois règles, dans les trois variantes et pour chaque
modèle. Seules changent les données d'entrée et les exigences de 68
modèles, sur 79 des 11 269 lignes de `banc-ouvert/resultats.csv` :

| Variante | Modèles concernés | Données d'entrée | Exigences | Sommets |
|---|---|---|---|---|
| référence | 3 (miwg, données du processus) | de 20 à 25 | de 24 à 31 | de 68 à 73 |
| definition-etendue | 8 (3 miwg ; 5 bfr, événements conditionnels) | de 87 à 97 | de 91 à 103 | de 256 à 266 |
| definition-etendue + indice-semantique | 68 (3 miwg ; 65 bfr) | de 1 424 à 1 496 | de 1 428 à 1 502 | de 4 066 à 4 138 |

Les invariants, la relecture du DMN, l'aller-retour et le déterminisme
restent conformes sur les 3 754 modèles lus.

## Ce qui sépare les versions 1.2.0 et 1.2.1

Depuis la version 1.2.1, l'indice de position ne compte que les passerelles
de branchement (au moins deux flux sortants). La version 1.2.0 comptait
aussi les passerelles qui ne font que réunir des branches, et ses chiffres
étaient plus élevés.

L'échantillon allemand a été tiré avec la version 1.2.0, avant cette
restriction, parmi les décisions retenues alors : elle en comptait 4 150
avec l'indice sémantique, contre 51 sans. Il n'a pas été tiré à nouveau sur
la population de la version 1.3.0 (2 477 contre 32). Le tirage a aussi été
fait avec une version antérieure de l'indice sémantique : l'indice de la
version 1.3.0 juge décisionnels 52 des 60 libellés de l'échantillon (45
des 50 jugés justes par l'auteur, 7 des 10 autres). Le comptage de
l'échantillon vaut pour le tirage d'origine.

## Fichiers

```
banc-ouvert/
  synthese.md                    tableaux de la synthèse (généré)
  resultats.csv                  une ligne par modèle et par variante, toutes les colonnes du registre (généré)
  echantillon-semantique-DE.md   les 60 décisions allemandes tirées au sort (version 1.2.0, version antérieure de l'indice sémantique) et leur jugement
  journal-execution.txt          journal de la dernière exécution
  sources/                       les modèles téléchargés (non versionnés dans le dépôt public ; quand ils sont présents, fournis sous leurs licences d'origine) : bfr/<EN|DE>/<01..04>/<resultats|solution>/, miwg/
outils/telecharger-banc.py       téléchargement des deux collections
outils/banc-ouvert.py            exécution et synthèse
```
