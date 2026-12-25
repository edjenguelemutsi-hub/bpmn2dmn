# Corpus de validation : dix modèles détaillés

Ce dossier contient les dix modèles détaillés du corpus de validation du
transformateur BPMN vers DMN, chacun accompagné de sa **référence experte**
(fichier `.gold` : les libellés exacts des activités de décision
attendues). FIMEX est un processus réel, la BPCO vient de Bazhenova et
al. (2019), les huit autres sont écrits par l'auteur d'après les sources
citées dans le tableau. La précision et le rappel de la détection des
décisions se mesurent sur ces modèles et sur les dix modèles simples de
`jeux-test-camunda/`.

## Usage

Depuis la racine du dépôt (le dossier qui contient `cli.py`) :

```
python cli.py valider "corpus/*.bpmn"
```

Résultat attendu (version 1.3.0, inchangé depuis la 1.2.1) : **10 modèles, 32 décisions
attendues, 32 correctement détectées, 0 à tort, 0 manquée ; précision
100 %, rappel 100 %, invariants formels 8/8 sur chaque modèle, graphes
acycliques.**

Chaque modèle peut aussi être transformé individuellement :

```
python cli.py transformer corpus/credit-bancaire.bpmn
```

Le `.dmn` produit s'ouvre dans Camunda Modeler (onglet DRD) ou sur
https://demo.bpmn.io/dmn.

## Les modèles

| Fichier | Domaine | Inspiration | Décisions attendues | Particularités exercées |
|---|---|---|---|---|
| `fimex.bpmn` | Commerce extérieur (GUCE) | **Cas d'étude de référence** (processus réel e-FORCE/e-GOV) | 3 | Collaboration à 2 bassins, 3 couloirs dont un système, P₁ à P₆ au complet, mise en page d'origine Camunda |
| `copd.bpmn` | Santé (BPCO) | **Approche de référence** : Bazhenova, Zerbato, Oliboni & Weske, *Information Systems* 83 (2019), fig. 1 | 4 | Transcription de la figure 1 de l'article : 4 tâches utilisateur, 2 sous-processus repliés, 3 tâches sans type, 2 passerelles de branchement et 2 de convergence, événement-frontière non interruptif, data store EHR repris par deux références comme sur la figure, annotations en anglais |
| `credit-bancaire.bpmn` | Banque | Domaine bancaire de Bazhenova et al. (2019) ; pratique CEMAC | 3 | Chaîne P₄ (avis de solvabilité), data store « Centrale des risques », couloir système, annotation décorative |
| `sinistre-assurance.bpmn` | Assurance | Indemnisation zone CIMA ; « claim handling » (Dumas et al.) | 3 | Décision par lexique seul (« Vérifier les garanties »), P₄, couloir plateforme |
| `admission-hopital.bpmn` | Santé | Triage des urgences ; parallèle au cas BPCO | 3 | **Événement-frontière non interruptif** (P₃ optionnel), départ à message, data store DMP |
| `recrutement.bpmn` | Ressources humaines | « Hiring process » (Dumas et al., *Fundamentals of BPM*) ; pratique RH | 3 | Départ **sans** message, annotation décorative (charte), businessRuleTask |
| `marche-public.bpmn` | Marchés publics | Codes des marchés publics CEMAC, commissions de passation | 4 | **Passerelle inclusive** de branchement (indice de position), 4ᵉ décision par lexique seul, 3 couloirs |
| `dedouanement.bpmn` | Douane | Procédure SYDONIA (CNUCED) ; contexte GUCE voisin de FIMEX | 3 | Circuits de sélectivité, couloir « Système SYDONIA » écarté par ω, annotation sur le code QR écartée par γ |
| `bourse-etudes.bpmn` | Enseignement supérieur | Commissions nationales des bourses | 3 | Chaîne complète P₁-P₂-P₄-P₆, annotation d'autorité (arrêté ministériel) |
| `permis-construire.bpmn` | Urbanisme | Instruction des autorisations d'urbanisme communales | 3 | « Consulter … » comme distracteur (« consulter » ∉ L), data store plan d'urbanisme, 3 annotations (autorité, règle, décorative) |

**Total : 32 décisions attendues.**

## Conventions

- `fimex.bpmn` et `copd.bpmn` sont les deux modèles de référence ;
  `fimex.bpmn` garde sa mise en page d'origine, et la mesure contre son
  `.gold` normalise accents et casse (l'écart ASCII/accentué est sans
  effet). Depuis la version 1.2.1, `copd.bpmn` est la transcription
  fidèle de la figure 1 de Bazhenova et al. (2019) : le data store EHR y
  est repris par deux références (la première écrite par *Evaluate
  request* et lue par *Evaluate hospitalization*, la seconde lue et
  écrite par *Make working diagnosis*) ; l'ancienne transcription typait
  huit tâches en tâches utilisateur, n'avait qu'un sous-processus et
  aucune passerelle de convergence.
- Le cas FIMEX est accompagné de deux références supplémentaires :
  `fimex.arbitrages.json`, les arbitrages de l'expert (utilisés par
  `cli.py transformer -a` et figés dans les tests), et
  `fimex-drd-reference.dmn`, le DRD de référence établi à la main avec
  l'expert (exercé par le contrôle final). Les tests ne dépendent ainsi
  que de ce dossier.
- La BPCO est accompagnée de `copd.arbitrages.json` : les deux
  arbitrages (le médecin reconnu comme autorité, l'annotation sur
  l'état du patient requalifiée en donnée d'entrée) avec lesquels
  l'outil pose douze arcs, comparés dans le mémoire aux treize arcs du
  DRD publié.
- Les huit autres modèles sont écrits par l'auteur : chaque en-tête XML
  cite son inspiration. Leur mise en page BPMNDI est générée par
  `injecter_di.py` (module `bpmn2dmn.miseenpage`) ; déterministe, elle
  peut être retouchée dans Camunda Modeler.
- Un `.gold` liste **une décision par ligne** (libellé exact de la tâche
  dans le BPMN) ; les lignes `#` sont des commentaires.
- Les modèles générés en masse (des milliers, avec oracle complet) ne
  vivent pas ici : voir `python cli.py generer` et `python cli.py
  campagne` ; ce dossier ne contient que les modèles écrits et annotés à
  la main.
