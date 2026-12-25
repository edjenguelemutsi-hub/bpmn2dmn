# bpmn2dmn : référence complète des commandes

Ce document recense toutes les commandes de l'outil bpmn2dmn, version 1.3.3 :
les lanceurs, les dix commandes de `cli.py` avec chacune de leurs options,
les scripts du dossier `outils/`, les tests et contrôles du dossier `tests/`,
les commandes de l'interface web et les adresses de son API.

Toutes les commandes se tapent dans le dossier de l'application (celui qui
contient `cli.py`). Sous Windows, dans le dossier d'envoi, le fichier
`Invite-de-commandes.bat` ouvre une invite placée dans ce dossier, avec le
Python fourni. Sur une console Windows, l'option `-X utf8`
(`python -X utf8 cli.py ...`) assure l'affichage correct des accents ;
plusieurs scripts d'`outils/` la demandent dans leur mode d'emploi.

La liste des options de chaque commande s'affiche aussi avec `--help` :

    python cli.py --help
    python cli.py transformer --help


## 1. Lancer l'application

| Fichier | Système | Effet |
|---|---|---|
| `Lancer-application.bat` | Windows | double-clic : lance `python cli.py servir` et ouvre le navigateur |
| `Lancer-application.command` | macOS | double-clic : même effet |
| `lancer-application.sh` | Linux | `sh lancer-application.sh` : même effet ; installe une fois lxml et openpyxl dans `.venv` s'ils manquent |
| `Invite-de-commandes.bat` | Windows | dans le dossier d'envoi seulement : invite de commandes avec le Python fourni |

Les trois lanceurs transmettent leurs options à `servir`. Par exemple,
`Lancer-application.bat --reseau` rend l'application accessible aux autres
ordinateurs du réseau local.


## 2. Les commandes de `cli.py`

| Commande | Rôle |
|---|---|
| `transformer` | BPMN vers DRD (DMN) : la transformation T |
| `inverser` | DRD (DMN) vers squelette BPMN : le chemin inverse, avec contrôle de l'aller-retour |
| `valider` | mesure sur les modèles qui ont une référence experte (`.gold`) |
| `extensions` | liste des extensions de l'algorithme |
| `synchroniser` | co-évolution : un DRD modifié est reporté sur le BPMN |
| `impact` | analyse d'impact : effet d'un BPMN modifié sur le DRD précédent |
| `generer` | écriture de modèles de la banque de tests, avec leur oracle |
| `campagne` | campagne de vérification massive sur des modèles générés |
| `servir` | application web interactive |
| `registre` | synthèse du registre des expérimentations |


### 2.1 `transformer`

    python cli.py transformer MODELE.bpmn [-o SORTIE] [-a ARBITRAGES]
                              [--json RAPPORT] [--extensions NOMS]
                              [--sans-registre] [--registre DOSSIER]

Chaîne complète : lecture du BPMN, transformation, écriture du DRD au format
DMN 1.3, relecture du fichier produit. Le rapport s'affiche à l'écran
(décisions, données, sources de connaissance, BKM, exigences, points soumis
à l'expert).

| Option | Effet |
|---|---|
| `MODELE.bpmn` | le processus à transformer (obligatoire) |
| `-o`, `--sortie SORTIE` | fichier DMN produit ; par défaut `MODELE.drd.dmn` |
| `-a`, `--arbitrages ARBITRAGES` | fichier JSON des arbitrages de l'expert à appliquer |
| `--json RAPPORT` | écrit aussi le rapport au format JSON |
| `--extensions NOMS` | extensions à activer, séparées par des virgules, ou `toutes` (voir 2.4) |
| `--sans-registre` | ne consigne pas l'exécution dans le registre des expérimentations |
| `--registre DOSSIER` | autre dossier de registre (par défaut `experimentations/`) |

Fichiers écrits : le DMN, et à côté de lui un fichier `.trace.json` qui relie
chaque sommet et chaque exigence du DRD aux éléments BPMN dont ils
proviennent. Code de retour : 0 en cas de succès, 1 si le fichier est
illisible ou une option invalide.

Exemples :

    python cli.py transformer corpus/fimex.bpmn -o fimex.dmn -a corpus/fimex.arbitrages.json
    python cli.py transformer corpus/fimex.bpmn -o fimex-tables.dmn -a corpus/fimex.arbitrages.json --extensions logique


### 2.2 `inverser`

    python cli.py inverser MODELE.dmn [-o SORTIE]

Reconstruit à partir d'un DRD un squelette de processus BPMN et le fichier
d'arbitrages d'aller-retour, puis rejoue la transformation sur ce squelette
et compare le résultat au DRD lu.

| Option | Effet |
|---|---|
| `MODELE.dmn` | le DRD à inverser (obligatoire) |
| `-o`, `--sortie SORTIE` | fichier BPMN produit ; par défaut `MODELE.inverse.bpmn` |

Fichiers écrits : le BPMN et, à côté, `SORTIE.arbitrages.json`. Code de
retour : 0 si l'aller-retour est vérifié, 1 en cas d'écart ou de fichier
illisible.

    python cli.py inverser fimex.dmn -o fimex-squelette.bpmn


### 2.3 `valider`

    python cli.py valider [CHEMINS ...] [--extensions NOMS]
                          [--sans-registre] [--registre DOSSIER]

Transforme chaque modèle sans arbitrage, vérifie les invariants et, lorsque
le fichier `.gold` voisin existe, compare les décisions détectées à la
référence experte : décisions attendues, détectées, détectées à tort,
manquées, précision et rappel. Une synthèse cumulée termine l'affichage.

| Option | Effet |
|---|---|
| `CHEMINS` | fichiers ou motifs (`"corpus/*.bpmn"`) ; par défaut `corpus/*.bpmn` |
| `--extensions NOMS` | extensions à activer |
| `--sans-registre` | ne consigne pas les exécutions dans le registre |
| `--registre DOSSIER` | autre dossier de registre |

    python cli.py valider "corpus/*.bpmn" "jeux-test-camunda/*.bpmn" --sans-registre


### 2.4 `extensions`

    python cli.py extensions

Affiche les extensions facultatives et les généralisations intégrées.
Aucune option.

Extensions facultatives, désactivées par défaut, à passer à `--extensions` :

| Nom | Effet |
|---|---|
| `definition-etendue` | les autres types de tâches et les appels d'activité corroborés par kappa deviennent des candidats |
| `conditions-passerelle` | les variables lues dans les conditions des flux sortants d'une passerelle sont proposées comme données d'entrée (P7) |
| `roles-gouvernants` | un couloir dont le nom porte un indice de gouvernance est proposé comme source de connaissance (P5) |
| `logique` | chaque décision suivie d'une passerelle reçoit une table de décision, avec des règles en FEEL quand les conditions sont lisibles |
| `indice-semantique` | un modèle de langue léger juge le caractère décisionnel du libellé ; demande le modèle téléchargé (voir 3.3) |
| `toutes` | active toutes les extensions |

Généralisations intégrées depuis la version 1.3.0, toujours appliquées :
`evenements-conditionnels`, `donnees-processus` et `noms-suggeres`. Le
détail est dans `EXTENSIONS-ALGORITHME.md`.


### 2.5 `synchroniser`

    python cli.py synchroniser MODELE.bpmn DRD.dmn [-a ARBITRAGES] [-o SORTIE]
                               [--json RAPPORT] [--extensions NOMS]

Le DRD a été retouché (par exemple dans Camunda Modeler) : les
modifications sont reportées sur le processus d'origine, puis la cohérence
entre le BPMN mis à jour et le DRD modifié est vérifiée.

| Option | Effet |
|---|---|
| `MODELE.bpmn` | le processus d'origine (obligatoire) |
| `DRD.dmn` | le DRD modifié (obligatoire) |
| `-a`, `--arbitrages ARBITRAGES` | arbitrages appliqués lors de l'extraction d'origine |
| `-o`, `--sortie SORTIE` | BPMN mis à jour ; par défaut `MODELE.synchronise.bpmn` |
| `--json RAPPORT` | écrit le rapport au format JSON |
| `--extensions NOMS` | extensions actives lors de l'extraction d'origine |

Fichiers écrits : le BPMN mis à jour et `SORTIE.arbitrages.json`. Code de
retour : 0 si la cohérence est vérifiée, 2 en cas d'écart, 1 en cas
d'erreur de lecture.

    python cli.py synchroniser corpus/fimex.bpmn fimex-modifie.dmn -a corpus/fimex.arbitrages.json -o fimex-mis-a-jour.bpmn


### 2.6 `impact`

    python cli.py impact DRD.dmn MODELE.bpmn [-a ARBITRAGES] [--json RAPPORT]
                         [--extensions NOMS]

Le processus a été modifié : la commande indique ce qui change dans le DRD
précédemment produit (sommets disparus, renommés ou nouveaux, exigences
invalidées ou nouvelles, état des tables, nouveaux points soumis à
l'expert). Aucun fichier n'est modifié.

| Option | Effet |
|---|---|
| `DRD.dmn` | le DRD précédemment produit (obligatoire) |
| `MODELE.bpmn` | le processus modifié (obligatoire) |
| `-a`, `--arbitrages ARBITRAGES` | arbitrages de l'extraction précédente |
| `--json RAPPORT` | écrit le rapport au format JSON |
| `--extensions NOMS` | extensions actives lors de l'extraction précédente |

Code de retour : 0 si le DRD est inchangé, 2 s'il change, 1 en cas
d'erreur de lecture.

    python cli.py impact fimex.dmn fimex-modifie.bpmn -a corpus/fimex.arbitrages.json


### 2.7 `generer`

    python cli.py generer N [-d DOSSIER] [--graine G]

Écrit N modèles BPMN produits par le générateur de la banque de tests. Pour
chaque modèle : `modele-NNNNNN.bpmn`, son DRD attendu
(`modele-NNNNNN.attendu.json`) et ses décisions attendues
(`modele-NNNNNN.gold`).

| Option | Effet |
|---|---|
| `N` | nombre de modèles (obligatoire) |
| `-d`, `--dossier DOSSIER` | dossier de sortie ; par défaut `banque` |
| `--graine G` | première graine ; par défaut 1 (les graines vont de G à G + N - 1) |

    python cli.py generer 100 -d generes


### 2.8 `campagne`

    python cli.py campagne N [--graine G] [--sans-registre] [--registre DOSSIER]

Génère N modèles et soumet chacun à six contrôles : lecture,
transformation et invariants, comparaison à l'oracle, relecture du DMN
sérialisé, aller-retour T(T_inv(M)) = M, déterminisme. La campagne
s'arrête à la première divergence et affiche la graine en cause.

| Option | Effet |
|---|---|
| `N` | nombre de modèles (obligatoire) |
| `--graine G` | première graine ; par défaut 1 |
| `--sans-registre` | ne consigne pas la campagne dans `experimentations/campagnes.csv` |
| `--registre DOSSIER` | autre dossier de registre |

Code de retour : 0 si tous les modèles passent, 1 à la première divergence.

    python cli.py campagne 1000 --sans-registre

Pour plusieurs millions de modèles, la version répartie sur plusieurs
processus est `outils/campagne_parallele.py` (voir 3.2).


### 2.9 `servir`

    python cli.py servir [-p PORT] [--reseau] [--sans-navigateur]
                         [--sans-registre] [--registre DOSSIER]

Lance le serveur local et l'interface web (voir section 5). L'application
fonctionne sans connexion Internet ; Ctrl+C ou la fermeture de la fenêtre
l'arrête.

| Option | Effet |
|---|---|
| `-p`, `--port PORT` | port du serveur ; par défaut 8765 (adresse http://localhost:8765) |
| `--reseau` | rend l'application accessible aux autres ordinateurs du réseau local |
| `--sans-navigateur` | n'ouvre pas le navigateur au démarrage |
| `--sans-registre` | ne consigne pas les extractions faites dans l'interface |
| `--registre DOSSIER` | autre dossier de registre |

`python app.py` accepte les mêmes options.


### 2.10 `registre`

    python cli.py registre [--dernieres N] [--excel] [--registre DOSSIER]

Affiche la synthèse du registre des expérimentations. Chaque
`transformer`, chaque `valider` et chaque extraction faite dans l'interface
y ajoute une ligne, sauf avec `--sans-registre`.

| Option | Effet |
|---|---|
| `--dernieres N` | affiche aussi les N dernières expérimentations |
| `--excel` | régénère le classeur `registre.xlsx` |
| `--registre DOSSIER` | autre dossier de registre (par défaut `experimentations/`) |

    python cli.py registre --dernieres 10

Le sens de chaque colonne du registre est donné dans
`experimentations/dictionnaire-colonnes.md`.


## 3. Les scripts du dossier `outils/`

### 3.1 Catalogue de patrons et jeux d'essai

| Commande | Effet |
|---|---|
| `python outils/generer_catalogue_patterns.py` | régénère les 34 modèles de `catalogue-patterns/` avec leur référence `.gold` et leur DRD attendu `.attendu.json` |
| `python outils/executer_catalogue.py [--extensions NOMS] [--sans-registre] [--registre DOSSIER]` | transforme chaque modèle du catalogue, compare au DRD attendu, valide contre les schémas XSD et écrit le tableau dans `catalogue-patterns/LISEZ-MOI.md` ; avec `--extensions`, consigne seulement la variante dans le registre |
| `python -X utf8 outils/resultats_extensions.py` | compare le catalogue sans extension et avec toutes les extensions ; tableau dans `catalogue-patterns/resultats-extensions/LISEZ-MOI.md` |
| `python -X utf8 outils/compter-tables.py` | compte les tables de décision, règles et règles FEEL produites par l'extension `logique` sur le catalogue et le corpus |
| `python -X utf8 outils/mesurer-coevolution.py [dossier ...]` | mesure la co-évolution sur le corpus (édition du DRD, règles des tables, analyse d'impact) et, pour chaque dossier donné, sur les modèles qu'il contient, avec la définition étendue |
| `python -X utf8 outils/exporter-tables.py tables.json` | écrit dans un fichier JSON les tables de décision du catalogue et du corpus |
| `node outils/evaluer-tables-feel.js tables.json` | fait évaluer les cellules des tables exécutables par l'interpréteur FEEL feelin (à installer avant : `npm install feelin`) |
| `python outils/generer_jeux_camunda.py` | régénère les dix processus de `jeux-test-camunda/` et leur référence `.gold` |


### 3.2 Mesures et vérifications

| Commande | Effet |
|---|---|
| `python outils/valider_xsd.py` | valide les DMN produits contre DMN13.xsd et les BPMN produits contre BPMN20.xsd (schémas de `build-xsd/`) |
| `python outils/base-reference.py [> sortie.txt]` | compare la détection de l'outil à des détecteurs naïfs à un seul critère (type, position, lexique) sur les vingt modèles, puis note les arcs du DRD de FIMEX contre sa référence |
| `python -X utf8 outils/evaluer-indices.py [MOTIFS ...] [--sortie RAPPORT.md]` | compare les variantes du prédicat kappa (position, lexique, sémantique et leurs combinaisons) ; par défaut sur `corpus/*.bpmn` et `jeux-test-camunda/*.bpmn` |
| `python outils/campagne_parallele.py N [--graine G] [--processus P] [--lot L] [--journal FICHIER] [--sans-registre]` | campagne massive répartie sur P processus (par défaut le nombre de cœurs moins deux), par lots de L graines (par défaut 2000) ; `--journal` ajoute la sortie à un fichier |

Exemple de campagne répartie :

    python outils/campagne_parallele.py 10000000 --graine 1 --processus 10 --journal experimentations/journaux/campagne.log


### 3.3 Indice sémantique

| Commande | Effet |
|---|---|
| `pip install -r requirements-semantique.txt` | installe les bibliothèques de l'indice sémantique (numpy, onnxruntime, tokenizers) et celles du téléchargement et de l'apprentissage (huggingface_hub, scikit-learn) |
| `python -X utf8 outils/telecharger-modele.py` | télécharge le modèle de langue (environ 135 Mo) dans `bpmn2dmn/modeles/minilm-multilingue/` et contrôle ses empreintes SHA-256 |
| `python -X utf8 outils/entrainer-indice-semantique.py [--C 1.0] [--plis 5] [--sortie FICHIER]` | réapprend le classifieur à partir des exemples écrits à la main et écrit `bpmn2dmn/modeles/classifieur-semantique.json` |

Le classifieur fourni suffit à l'outil : l'apprentissage n'est pas rejoué à
l'exécution.


### 3.4 Banc d'essai ouvert

| Commande | Effet |
|---|---|
| `python -X utf8 outils/telecharger-banc.py` | télécharge les deux collections publiques (3 739 diagrammes de camunda/bpmn-for-research et 22 modèles du BPMN MIWG) dans `banc-ouvert/sources/` |
| `python -X utf8 outils/banc-ouvert.py [--sources DOSSIER] [--sortie DOSSIER] [--sans-semantique] [--limite N]` | rejoue le banc ; résultats dans `banc-ouvert/resultats.csv` et `banc-ouvert/synthese.md` ; `--limite N` ne traite que N modèles, `--sans-semantique` omet la variante avec l'indice sémantique |

Le protocole et les résultats sont décrits dans `BANC-OUVERT.md`.


### 3.5 Rendu visuel (Microsoft Edge sans fenêtre)

| Commande | Effet |
|---|---|
| `python outils/capturer_bpmn.py FICHIER.bpmn CAPTURE.png` | capture du BPMN tel que l'affiche bpmn-js, le moteur de Camunda Modeler |
| `python outils/capturer_dmn.py FICHIER.dmn CAPTURE.png` | capture du DRD tel que l'affiche dmn-js |
| `python outils/capturer_catalogue.py [MOTIF]` | captures de tous les modèles du catalogue et de leurs DRD dans `catalogue-patterns/figures/` ; `MOTIF` (par exemple `A0`, `B07`) en limite le nombre |
| `python outils/verifier_rendu_jeux.py` | vérifie que chaque fichier de `jeux-test-camunda/` s'importe sans erreur dans bpmn-js |

`outils/navigateur.py` n'est pas une commande : il donne aux scripts
ci-dessus l'emplacement de Microsoft Edge. Sur une autre machine, c'est la
seule ligne à adapter.


### 3.6 Bibliothèques de l'interface

    node outils/abaisser_champs_classe.js ui/lib/dmn-navigated-viewer.min.js

Rend les bibliothèques de `ui/lib/` lisibles par les navigateurs antérieurs
à 2021 (Safari 11.1 à 14.0). Demande Node.js et le paquet acorn. À rejouer
après toute mise à jour de ces bibliothèques.


## 4. Tests et contrôles du dossier `tests/`

| Commande | Effet |
|---|---|
| `python -m unittest discover -s tests` | les 152 tests unitaires et de robustesse |
| `python -m unittest discover -s tests -p test_catalogue.py` | un seul fichier de tests (même forme pour les autres `test_*.py`) |
| `python tests/controle_final.py` | entrées hostiles, dégénérées ou extrêmes : résultat conforme aux huit invariants ou refus propre, jamais d'exception imprévue |
| `python -X utf8 tests/controle_interface.py` | parcours complets de l'interface web dans Edge sans fenêtre (extraction, retour à l'accueil, inversion, co-évolution) |
| `python tests/client_api_inversion.py [PORT]` | inversion par l'API des DRD des dix jeux d'essai, puis entrées mal typées ; le serveur doit être lancé (`python cli.py servir`) |
| `python tests/banc_performance.py [N]` | temps de transformation d'une chaîne de N décisions liées (par défaut 800), pire cas du patron P4 |
| `python tests/fabriquer_page_rendu.py` | fabrique `ui/test-rendu.html`, page de contrôle du rendu du DRD de FIMEX et de son inverse |
| `python tests/fabriquer_page_rendu_corpus.py [MODELE.bpmn]` | fabrique `ui/test-rendu-corpus.html` (BPMN et DRD extrait côte à côte) ; par défaut `corpus/credit-bancaire.bpmn` |
| `python tests/fabriquer_page_rendu_extensions.py` | fabrique `ui/test-rendu-extensions.html`, contrôle du rendu d'un DMN produit avec toutes les extensions |

Les fichiers de tests unitaires sont `test_transformateur.py`,
`test_robustesse.py`, `test_extensions.py`, `test_catalogue.py`,
`test_registre.py`, `test_tracabilite_coevolution.py` et `test_disposition.py`. Une partie des
tests est sautée selon que le modèle de langue est installé ou non.


## 5. Les commandes de l'interface web

L'en-tête porte le bouton Accueil, qui réinitialise tout. Trois onglets
donnent accès aux trois modules.

Onglet « BPMN vers DMN (extraction du DRD) » :

| Bouton | Effet |
|---|---|
| zone de dépôt ou choix de fichier | charge un processus `.bpmn` |
| Charger l'exemple FIMEX | charge le processus FIMEX du corpus |
| Extensions de l'algorithme (volet replié) | cases à cocher des extensions de 2.4 |
| Extraire DRD | lance la transformation et affiche le DRD et les questions à l'expert |
| Appliquer avec mes arbitrages | rejoue la transformation avec les réponses de l'expert |
| Télécharger le .dmn | enregistre le DRD produit |
| Rapport (PDF) | imprime le rapport de l'extraction |
| Arbitrages (fichier de reprise) | enregistre les verdicts, réutilisables avec `cli.py -a` |
| Voir les dernières expérimentations | affiche le registre |
| Effacer, Retour à l'accueil | vident l'onglet |

Onglet « DMN vers BPMN (chemin inverse) » :

| Bouton | Effet |
|---|---|
| zone de dépôt ou choix de fichier | charge un DRD `.dmn` |
| Inverser vers BPMN | reconstruit le squelette de processus et vérifie l'aller-retour |
| Télécharger le .bpmn | enregistre le squelette |
| Rapport (PDF) | imprime le rapport de l'inversion |
| Arbitrages d'aller-retour | enregistre le fichier d'arbitrages associé |
| Effacer, Retour à l'accueil | vident l'onglet |

Onglet « Co-évolution (synchronisation et analyse d'impact) » :

| Bouton | Effet |
|---|---|
| zones de dépôt | chargent le processus `.bpmn` et le DRD `.dmn` |
| Reprendre le BPMN de l'onglet extraction | réutilise le processus déjà chargé |
| Arbitrages (facultatif) | charge les arbitrages de l'extraction d'origine |
| Synchroniser (DMN vers BPMN) | équivalent de `cli.py synchroniser` |
| Analyser l'impact (BPMN vers DRD) | équivalent de `cli.py impact` |
| Télécharger le .bpmn mis à jour | enregistre le processus synchronisé |
| Arbitrages mis à jour | enregistre les arbitrages synchronisés |
| Rapport (PDF) | imprime le rapport |
| Effacer, Retour à l'accueil | vident l'onglet |

Modes de démonstration, à ajouter à l'adresse de la page
(http://localhost:8765/?auto=1) :

| Adresse | Effet |
|---|---|
| `?auto=1` | charge l'exemple FIMEX et l'extrait |
| `?auto=2` | démonstration, Effacer, puis rechargement |
| `?auto=3` | démonstration, Accueil, puis contrôle de l'état initial |
| `?auto=4` | exemple FIMEX extrait, puis inversion du DRD produit |
| `?auto=5` | co-évolution : une décision renommée dans le DRD est reportée sur le BPMN |


## 6. L'API du serveur local

Le serveur lancé par `servir` répond aux adresses suivantes ; l'interface
web s'en sert, et `tests/client_api_inversion.py` les interroge
directement. Les requêtes POST portent un objet JSON.

| Méthode et adresse | Effet |
|---|---|
| `GET /` | la page de l'interface |
| `GET /api/sante` | état du serveur (version de Python, système) |
| `GET /api/extensions` | liste des extensions et disponibilité de l'indice sémantique |
| `GET /api/registre` | état du registre et quinze dernières expérimentations |
| `GET /registre/FICHIER` | téléchargement d'un fichier du registre (CSV, Excel) |
| `POST /api/transformer` | BPMN vers DRD |
| `POST /api/inverser` | DRD vers squelette BPMN |
| `POST /api/exemple` | renvoie le processus FIMEX |
| `POST /api/miseenpage` | ajoute une disposition graphique à un BPMN qui n'en a pas |
| `POST /api/synchroniser` | co-évolution DMN vers BPMN |
| `POST /api/impact` | analyse d'impact BPMN vers DRD |
