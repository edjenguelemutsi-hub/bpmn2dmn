# Extensions de l'algorithme de transformation

Le catalogue de patrons (`catalogue-patterns/`) établit les limites de
l'algorithme raffiné tel qu'il est défini : ce qu'il ne voit pas (famille C) et
ce qu'il remet à l'expert (points d'arbitrage des familles A et B). Ce
document décrit ce qui en découle dans la version 1.3.0 : cinq extensions
optionnelles, et trois généralisations de patrons existants qui font partie
de l'algorithme raffiné depuis cette version (section « Généralisations
intégrées à l'algorithme raffiné »).
Depuis la version 1.2.1, l'indice de position, et les passerelles lues par
les extensions 2 et 4 et par les noms suggérés, se limitent aux passerelles
de branchement. Chacune des cinq extensions est **activable séparément**,
désactivée par défaut : sans extension, l'algorithme raffiné
s'exécute seul. Ses sorties sont figées par empreinte sur FIMEX, la BPCO et
le jeu `01-credit-bancaire` (texte DMN, sommets, arcs, points soumis à
l'expert ; `tests/test_extensions.py`, classe `TestSansExtensionReference`),
et chaque patron du catalogue est comparé à son DRD attendu
(`tests/test_catalogue.py`). Les identifiants des sommets sont dérivés du
modèle source et le DMN porte une trace, ce qui change le texte du fichier
mais pas le DRD : sur FIMEX, `tests/test_tracabilite_coevolution.py` vérifie
que les sommets et les exigences sont ceux d'une sortie conservée dans le
registre avec les anciens identifiants numérotés. La
variante retenue, « reference » ou la liste des extensions actives, est
consignée dans la colonne `variante` du registre des expérimentations, ce
qui permet de comparer les variantes sur une même table.

Notation : Mi = (Gi, τi, β) le modèle source, A les activités, DA les
candidates, corrobore le prédicat de corroboration (indice de position, indice
lexical L), DA* = {a ∈ DA | corrobore(a)}, ω et γ les fonctions de qualification,
P1 à P6 les patrons de la correspondance, δ et ι les appariements
injectifs, E_f les exigences du DRD. Une activité a l'indice de position
quand elle est immédiatement suivie d'une passerelle exclusive ou inclusive
de branchement (au moins deux flux sortants) ; une passerelle qui ne fait
que réunir des branches n'applique aucun verdict et ne compte pas. Dans la
suite, « passerelle » désigne, sauf mention contraire, une telle passerelle
de branchement.

## Activer une extension

```
python cli.py extensions                                   # la liste
python cli.py transformer modele.bpmn --extensions logique,roles-gouvernants
python cli.py transformer modele.bpmn --extensions toutes  # les cinq
python cli.py valider "catalogue-patterns/*.bpmn" --extensions toutes
```

Dans l'application web, le bloc « Extensions de l'algorithme » sous le
bouton « Extraire DRD » porte une case par extension ; le rapport affiche
la variante. Par l'API : champ `extensions` (liste de noms) de
`POST /api/transformer`, liste servie par `GET /api/extensions`.

Les noms `evenements-conditionnels`, `donnees-processus` et `noms-suggeres`
ne sont plus des extensions. Une commande ou une requête qui en nomme un
est refusée avec le message « intégrée à l'algorithme raffiné depuis la
version 1.3.0, toujours appliquée ; à retirer de la liste des extensions ».

## 1. `definition-etendue` : les activités hors définition

**Limite d'origine** : C01 (tâche générique devant une passerelle), C02
(tâche de service au verbe décisionnel), C03 (appel d'activité). La
définition de référence ne retient comme candidates que les tâches
utilisateur, les tâches de règle métier et les sous-processus repliés ; une
activité d'un autre type qui décide de fait est seulement signalée
« hors définition », le DRD reste vide.

**Règle** : DA_ext = DA ∪ {a ∈ A | τ(a) ∉ {userTask, businessRuleTask,
subProcess} ∧ corrobore(a)}. Pour ces candidates supplémentaires, la corroboration
est plus exigeante que pour DA : a ∈ DA* si les deux indices sont
présents (position et lexique), ou si l'expert la confirme ; avec un seul
indice, elle est soumise à l'expert (catégorie « candidat », motif nommant
le type et l'indice observé).

**Mise en œuvre** : `_Construction.extraire_candidats` et `corroborer`
(`candidats_etendus`) ; le motif de rétention de la décision mentionne le
type d'origine et l'extension.

**Effet sur le catalogue** : C01, C02 et C03 passent de 0 à 1 décision
(deux indices dans chaque cas) ; C04 voit sa tâche de service devenir une
candidate soumise à l'expert (un seul indice), retenue si l'expert
confirme.

**Ce qui reste à l'expert** : une candidate étendue à un seul indice. La
prudence est voulue : une tâche de service qui précède une passerelle peut
n'être qu'un calcul dont le résultat est testé plus loin.

## 2. `conditions-passerelle` : les variables des conditions (P7)

**Limite d'origine** : C04, le cas de l'approche par le flux de contrôle
(Batoulis et al., 2015) : la logique est dans les `conditionExpression`
des flux sortants des passerelles, que l'algorithme ne lit pas.

**Règle** : pour a ∈ DA* et toute passerelle exclusive ou inclusive g de
branchement (au moins deux flux sortants) atteinte depuis a en ne
traversant que des passerelles (cascade ; une passerelle de convergence est
traversée sans être retenue), pour
tout flux (g, t) ∈ E_s porteur d'une condition c, chaque identifiant v lu
dans c (hors littéraux, mots réservés et appels de fonction ; `${…}` et
`#{…}` de Camunda ouverts) qui ne nomme pas une donnée déjà reliée à
δ(a) est un **point d'arbitrage** de catégorie « condition », proposition
« I ». Si l'expert répond « I » (clé `condition:<v>` dans la section
`annotations` des arbitrages), v devient une donnée d'entrée ι(v) de
patron **P7**, une seule par variable pour tout le modèle (injectivité),
reliée par une exigence d'information à chaque décision dont une
passerelle la teste ; « non » l'écarte.

**Choix** : rien n'est ajouté au DRD sans arbitrage. Un identifiant
d'expression est un nom technique (`paysARisque`, `dossier.type`) qui ne
désigne pas toujours une donnée métier distincte de celles déjà lues ;
créer la donnée d'office contredirait le principe « proposer, motiver,
tracer, ne jamais deviner ».

**Mise en œuvre** : le parseur relève les conditions dans
`mi.conditions` ; `_variables_condition` extrait les identifiants ;
`_Construction.relier_conditions`.

**Effet** : sur C04, avec `definition-etendue` et l'arbitrage de la
candidate, les variables `montant` et `paysARisque` sont proposées puis,
acceptées, deviennent deux données d'entrée (P7) de la décision ; sur les
autres patrons du catalogue, aucune condition n'est écrite, l'extension
est sans effet.

## 3. `roles-gouvernants` : la qualification lexicale des rôles

**Limite d'origine** : A09, A08, A11, B06, B10, C06 : ω ne tranche que les
systèmes ; tout rôle humain est un point d'arbitrage (« gouverne-t-elle ou
applique-t-elle ? »).

**Règle** : ω_ext(r) = KS si le nom de r porte, par mots entiers, un
indice de gouvernance (comité, commission, conseil, jury, directeur,
direction, chef, responsable, autorité, ministre, signataire, superviseur,
contrôleur, inspecteur, board, committee, director, manager…), la source
de connaissance étant créée et reliée par une exigence d'autorité ; le
point d'arbitrage subsiste avec la proposition « KS (indice lexical) »,
comme γ le fait pour une annotation d'autorité, et l'expert peut encore
écarter la ressource. Les autres rôles humains restent indéterminés.

**Mise en œuvre** : `IND_GOUVERNANCE` et `indice_gouvernance` dans
`qualification.py` ; `_Construction.relier_ressource`.

**Effet** : A08, A09, C06 (couloir « Chef de service »), A11 (« Chef de
service ») gagnent une source de connaissance et une exigence
d'autorité ; sur FIMEX, « Agent signataire » est proposé comme source (le
DRD du cas d'étude après arbitrage la retient), « Agent de traitement »
reste à arbitrer.

## 4. `logique` : la table de décision écrite depuis les conditions des flux

**Limite d'origine** : le niveau produit est le DRD ; la logique interne
des décisions (les règles « si... alors... ») restait à écrire dans Camunda
Modeler. La table est écrite à partir des conditions portées par les flux
de séquence sortants des passerelles ; sans condition lisible, elle garde
ses entrées, ses valeurs de sortie et des cellules à compléter.

**Règle** : pour a ∈ DA* suivie d'une passerelle exclusive ou inclusive g
de branchement (au moins deux flux sortants ;
en cascade : un flux dont la cible est une autre passerelle de choix sans
activité intermédiaire est déplié, la branche terminale portant la
conjonction des conditions rencontrées), la décision δ(a) reçoit dans le DMN
une `decisionTable` :

- **entrées** : les données d'entrée et décisions reliées à δ(a) par une
  exigence d'information (une colonne chacune, variable FEEL dérivée du
  libellé), puis une colonne par variable lue dans les conditions des flux
  et qui ne correspond à aucune exigence (une variable arbitrée par P7 est
  rattachée au nœud qu'elle a créé) ; le type de la colonne (`number`,
  `boolean`, `string`) vient des littéraux comparés ;
- **sortie** : le verdict, nommé d'après la passerelle, dont les valeurs
  admises sont les libellés des branches terminales (à défaut le nom du
  nœud cible) ;
- **règles** : une par branche, ou une par terme quand la condition est une
  disjonction ; chaque cellule porte le test unaire FEEL tiré de la condition
  (`> 5000000`, `"CM"`, `true`, `[18..65)`, `not("A", "B")`) ; une condition
  non lue laisse ses cellules à compléter (`-`) et reste en description de
  la règle ; le flux par défaut (`default` de la passerelle) devient une
  dernière règle sans condition, la politique passant de `UNIQUE` à `FIRST` ;
- **sans aucune condition**, une passerelle qui pose une question fermée
  (branches oui/non, yes/no, ja/nein) donne une colonne booléenne nommée
  d'après la question, avec `true` et `false` en cellules ;
- la table est dite **exécutable** quand chaque règle est écrite ou couverte
  par le flux par défaut : un moteur DMN peut alors l'évaluer.

Le module `bpmn2dmn/feel.py` lit le sous-ensemble commun à FEEL, au JUEL de
Camunda (`${...}`), à JavaScript et à Groovy : comparaisons d'une variable
à un littéral (nombre, chaîne, booléen), variables booléennes nues,
négation, conjonction, disjonction, parenthèses. Tout ce qui sort de ce
sous-ensemble (appel de fonction, arithmétique, comparaison de deux
variables) rend la condition « non lue » : rien n'est deviné. Le DRD
(V_f, E_f) est strictement inchangé.

**Mise en œuvre** : `transformation._TableDecision` (branches en cascade,
colonnes, règles), `feel.analyser` et `feel.test_unaire`,
`serialiseur._table_de_decision` ; le parseur relève les identifiants des
flux (`mi.ids_flux`) et les flux par défaut (`mi.flux_defaut`). La table est
relue par `inverse.parser_dmn` (co-évolution : ses règles, modifiées dans le
DRD, sont reportées en conditions FEEL sur les flux ; voir
`TRACABILITE-COEVOLUTION.md`). Le DMN produit reste conforme au XSD DMN 1.3
(`outils/valider_xsd.py`) et dmn-js ouvre chaque table. L'inverse T⁻¹
ignore la table pour reconstruire le squelette, et le contrôle
d'aller-retour ne compare que les sommets et les exigences. L'égalité
T(T⁻¹(M)) = M vaut pour un DRD produit par la transformation (toutes les
exigences arrivent sur une décision, aucun nœud isolé), avec le fichier
d'arbitrages écrit par l'inversion ; pour un autre DRD, l'outil signale
l'écart.

**Effet** : sur le catalogue, toutes extensions actives, 30 tables, 61
règles dont 59 écrites en FEEL, 29 tables exécutables (les passerelles du
catalogue posent des questions fermées) ; avec la seule extension
`logique`, 26 tables, 52 règles dont 50 écrites en FEEL, 25 tables
exécutables (`python -X utf8 outils/compter-tables.py`) ; C04, le cas des conditions écrites, donne une table à trois
règles et deux colonnes typées (`montant` : number, `paysARisque` :
boolean), exécutable. Sur le corpus de validation, où aucun flux ne porte
de condition écrite, 36 tables et 74 règles, dont 4 écrites en FEEL (deux
questions fermées de la BPCO) et 2 tables exécutables : les autres tables
restent à compléter, ce que le rapport dit.

## 5. `indice-semantique` : un troisième indice pour corrobore, lu par un modèle de langue

**Limite d'origine** : le lexique L est une liste fermée de verbes
français et anglais, réglée à la lumière de FIMEX et de la BPCO ; un
libellé dans une autre langue ou avec un verbe absent de la liste n'a que
l'indice de position. Une liste fermée expose au sur-apprentissage sur les
deux cas d'étude.

**Règle** : un modèle de phrases multilingue (MiniLM-L12, douze couches,
384 dimensions, exécuté par ONNX Runtime sur le processeur, quantifié en
entiers de 8 bits, 118 Mo) plonge le libellé ; une régression logistique
apprise sur 392 libellés écrits à la main (150 décisions, 242
non-décisions, en français, anglais, allemand et espagnol, dans des
domaines variés, aucun repris des candidats du corpus de validation)
donne un score
entre 0 et 1 ; l'indice corrobore_s(a) vaut vrai au-dessus du seuil 0,5, fixé en
validation croisée sur les exemples. Chaque libellé est plongé isolément :
son score ne dépend que de lui, et non des libellés traités avec lui.
Dans le prédicat :

- un candidat de DA corroboré par la position ou le lexique est retenu
  comme avant ;
- un candidat de DA que seul l'indice sémantique corrobore **n'est pas
  retenu : il est soumis à l'expert** avec la proposition « décision
  (indice sémantique) », le score, le seuil et l'exemple d'apprentissage
  le plus proche dans le motif (même règle que pour une candidate étendue
  à un seul indice) ;
- un candidat sans aucun indice est soumis à l'expert, le motif disant que
  l'indice sémantique ne le juge pas décisionnel non plus ;
- avec `definition-etendue`, une activité hors définition est retenue avec
  la position et le lexique **ou** la position et l'indice sémantique ;
- le motif de rétention de chaque décision porte le score.

**Ce que l'indice garde des exigences du cadre** : il est déterministe
(mêmes fichiers, identifiés par leur empreinte SHA-256, mêmes poids, même
seuil), tracé (score et exemple proche dans le motif et dans le DMN), et
optionnel : sans l'extension, rien ne change ; avec elle, le DRD de
référence de FIMEX ne change pas non plus, seuls les motifs et les
propositions à l'expert changent (`tests/test_tracabilite_coevolution.py`,
classe `TestIndiceSemantique`, exécutée quand le modèle de langue est
installé).

**Mesure** (`experimentations/evaluation-indices-kappa-2026-11-16.md`,
`python outils/evaluer-indices.py`, version 1.3.0) : sur
les 106 candidats du corpus de validation, l'indice sémantique seul retient
66 candidats
(17 à tort, 10 décisions manquées), précision 74 %, rappel 83 % ;
« position ou sémantique » (le lexique remplacé) : 74 candidats (17 à
tort, 2 décisions manquées), précision 77 %,
rappel 97 % ; la référence « position ou lexique » : 100 / 100. Le
remplacement pur du lexique coûte donc en précision, ce qui justifie la
règle « proposer sans retenir » ; les erreurs sont nommées dans le rapport
(« Saisir l'observation de réexamen » jugé décisionnel, « Statuer sur
la mainlevée » non). Sur le banc d'essai ouvert
(`BANC-OUVERT.md`), où les libellés sont allemands et le lexique aveugle,
l'indice fait passer les décisions retenues de 32 à 2 477 sur 3 530
modèles. Faute de référence experte, la part de ces décisions qui est juste
n'est pas mesurée. Seul repère : sur un échantillon de 60 décisions tiré avec
la version 1.2.0 (avant la restriction aux passerelles de branchement, avec
une version antérieure de l'indice sémantique, et non tiré à nouveau
depuis), l'auteur, seul annotateur, en juge 50 justes
(`banc-ouvert/echantillon-semantique-DE.md`) ; c'est un ordre de grandeur,
pas une mesure de précision.

**Mise en œuvre** : `bpmn2dmn/semantique.py` (`Plongeur`,
`IndiceSemantique`, `entrainer`), exemples dans
`bpmn2dmn/modeles/exemples-indice-semantique.txt`, classifieur dans
`bpmn2dmn/modeles/classifieur-semantique.json`, apprentissage par
`outils/entrainer-indice-semantique.py`, modèle téléchargé par
`outils/telecharger-modele.py` (dépendances : `requirements-semantique.txt`).
Sans le modèle, l'extension est annoncée indisponible (ligne de commande,
`GET /api/extensions`, case grisée dans l'application) et tout le reste
fonctionne.

## Effet mesuré sur le catalogue

`catalogue-patterns/resultats-extensions/LISEZ-MOI.md` donne, patron par
patron, le DRD sans extension et le DRD avec les cinq extensions
(D / I / KS / BKM / exigences / points experts), les sorties `.drd.dmn` et
`.rapport.json` étant dans le même dossier. En résumé : 4 patrons de la
famille C gagnent une décision (C01, C02, C03 et C04), 4 gagnent une source
de connaissance (A08, A09, A11, C06), 1 gagne un nom suggéré (C04, dont la
décision n'est retenue qu'avec les extensions), 27 reçoivent au moins une
table de décision (30 tables en tout, dont 29 exécutables) ; dans C04, la tâche de service est retenue par la
position et l'indice sémantique, avec deux variables P7 et une table à
trois règles FEEL ; B03 (candidat non corroboré), C05 (passerelle
d'événements) et C09 (verbe hors lexique) reçoivent une proposition de
l'indice sémantique ; C05 et C07
(décision sans lecture) restent des limites : elles tiennent au modèle
source ; l'annotation de C08 (annotation ambiguë) reste soumise à
l'expert, comme celle de A03. La donnée d'entrée de C10 et les noms suggérés de B01, B04 et B09
viennent de l'algorithme raffiné : ils figurent dans les deux colonnes.

## Généralisations intégrées à l'algorithme raffiné (version 1.3.0)

Trois règles, des extensions jusqu'à la version 1.2.1, généralisent un
patron existant sans changer le cadre formel : les six patrons P1 à P6 et
la définition des activités candidates sont les mêmes. Elles sont toujours
appliquées et ne s'activent ni ne se désactivent. Sur le corpus de
validation, aucun modèle ne porte d'événement conditionnel ni de donnée
déclarée par le processus, et aucune décision ne reçoit de nom suggéré : la
sortie de `python cli.py valider` y donne les mêmes résultats qu'en version
1.2.1. Les empreintes de `tests/test_extensions.py` couvrent le même texte
DMN, les mêmes sommets et les mêmes exigences ; elles ont été recalculées
pour deux textes seulement : la question posée pour un candidat sans
indice, dont la ponctuation a été revue (« Est-ce une décision ? »), et le
motif d'une annotation proposée comme modèle de connaissance métier
(« elle énonce une règle, dont la logique reste à écrire » : le nœud est
posé sans logique encapsulée).

### Les événements conditionnels (patron P3)

**Limite d'origine** : le critère de porteur de données ne retenait que les
événements à message et à signal.

**Règle** : un événement à `conditionalEventDefinition` est porteur (sa
condition porte sur des données du processus : il apporte une valeur à la
décision qu'il précède ou à laquelle il est attaché) ; P3 s'applique.
Restent non porteurs : la minuterie (un délai n'est pas une donnée, patron
C06), les frontières d'erreur et d'escalade interruptives (elles
interrompent l'activité au lieu de l'alimenter, et signalent un échec
plutôt qu'une valeur d'entrée).

**Mise en œuvre** : le parseur relève les définitions de chaque
événement (`mi.definitions_evenements`) ; `transformation._mi_generalise`
marque porteurs les événements conditionnels sur une copie de Mi (le Mi lu
reste intact).

**Effet** : aucun diagramme du catalogue ne porte d'événement
conditionnel ; la règle est vérifiée par un test dédié
(`tests/test_extensions.py`). Sur le banc d'essai ouvert, elle ajoute des
données d'entrée à 65 modèles quand leurs décisions sont retenues
(`BANC-OUVERT.md`).

### Les données déclarées par le processus (patron P2)

**Limite d'origine** : C10. Une donnée déclarée par l'`ioSpecification`
du processus (`dataInput`, `dataOutput`) n'est ni un objet ni un data store ;
l'association qui la lit visait un identifiant inconnu et la décision
restait sans exigence.

**Règle** : DN = D_o ∪ D_s ∪ A_no, où D_o reçoit aussi {d ∈
ioSpecification(p) | ∃ (d, a) ou (a, d) association de données} ; ces
données sont des objets de données, leurs associations sont des lectures
ou des écritures ordinaires, P2 s'applique.

**Mise en œuvre** : le parseur relève `mi.donnees_processus` et
`mi.flux_donnees_ecartes` ; `transformation._mi_generalise` les adopte sur
la copie de Mi. Le parseur signale toujours l'association comme une
anomalie de lecture non bloquante dans le rapport.

**Effet** : C10 produit 1 donnée d'entrée et 1 exigence d'information ; son
verdict dans le catalogue passe de « limite » à « conforme ». Sur le banc
d'essai ouvert, trois modèles de la collection miwg gagnent des données
d'entrée.

### Les noms suggérés (fonction de nommage δ)

**Limite d'origine** : B01, B04, B09 : une activité retenue par la seule
position garde un libellé qui ne dit pas ce qu'elle décide (« Instruire le
dossier »).

**Règle** : pour a ∈ DA* retenue par la position seule et non renommée,
si la passerelle de branchement qui suit porte une question « Q ? », le nom
suggéré est « Décider si q » (q = Q, initiale en minuscule) ; sinon
« Décider : Q ». La suggestion est consignée dans
`rapport["suggestions_noms"]` ; δ n'est modifié que par un renommage de
l'expert (bouton « utiliser » dans l'application). Le DRD produit est
inchangé.

**Mise en œuvre** : `_Construction.suggerer_noms`.

**Effet** : B01, B04, B09 reçoivent une suggestion (« Décider si demande
recevable », « Décider : Contrôles requis ») ; les passerelles de FIMEX
n'ont pas de libellé, aucune suggestion.

## Risques et garanties

- Les extensions n'altèrent jamais l'algorithme raffiné : test
  d'empreintes, 152 tests, contrôle final de 20 épreuves, validation XSD,
  campagne du générateur inchangée.
- Chaque extension conserve les huit invariants : les nouveaux sommets
  passent par la fabrique (injectivité), les arcs par `_ajouter_arc` (pas
  de doublon), aucun arc n'arrive sur une donnée d'entrée, la condition
  d'acyclicité n'est pas contournée (P7 et P5 étendus ne créent que des
  arcs vers des décisions depuis des sommets sans arc entrant).
- `definition-etendue` et `roles-gouvernants` élargissent ce que
  l'algorithme propose ; ils ne retirent rien à l'expert, qui garde le
  dernier mot par les arbitrages `candidats` et `ressources`.
- `conditions-passerelle` dépend de la qualité des expressions écrites
  dans le modèle ; l'analyse des identifiants est volontairement simple
  et tout est soumis à l'expert.
- `logique` écrit les règles que les conditions des flux permettent de
  lire ; une table est annoncée exécutable seulement si chaque règle est
  écrite, et une condition non lue reste visible en description.
- `indice-semantique` ne retient jamais seul : il propose, avec son score ;
  sa précision mesurée sur le corpus de validation (74 %) et l'absence de
  référence experte sur le banc ouvert interdisent d'en faire un critère de
  rétention automatique.
