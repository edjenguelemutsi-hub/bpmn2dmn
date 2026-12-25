# bpmn2dmn

Extraction of DMN decision requirements diagrams (DRD) from BPMN process models,
by a formal graph transformation with hybrid filtering of decision candidates.
Version 1.2 adds decision tables written in FEEL, stable identifiers and
traceability between the two models (DMN-to-BPMN synchronisation, impact
analysis), an optional semantic clue computed by a light multilingual language
model, and an open benchmark on more than three thousand third-party models.
Version 1.2.1 restricts the position clue to branching gateways and corrects the COPD
model of the corpus (see "Changes in 1.2.1"). Version 1.3.0 (16 November 2026) makes
three generalisations of existing patterns part of the refined algorithm and keeps five
optional extensions (see "Changes in 1.3.0"). Version 1.3.1 (24 November 2026) draws
every DRD with a layered layout that minimises line crossings (see "Changes in 1.3.1").
Version 1.3.2 (21 December 2026) corrects the co-evolution on files that declare BPMN as
their default namespace and adds two measurement tools (see "Changes in 1.3.2").
Version 1.3.3 (25 December 2026) changes no code: it aligns the title of the associated
article and completes the register of campaigns (see "Changes in 1.3.3").

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23736473.svg)](https://doi.org/10.5281/zenodo.23736473)
[![Licence](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

This tool accompanies the article:

> R. Djeumen, F. Edjenguele. *Data-driven extraction of DMN decision models from BPMN
> processes: A formal graph transformation approach with hybrid candidate filtering.*
> 2026 (under review; this reference will be updated on publication).

## How to cite

If this tool helps your work, please cite the article above and the software:

> F. Edjenguele, R. Djeumen. *bpmn2dmn* (version 1.3.3). Zenodo, 2026.
> https://doi.org/10.5281/zenodo.23736473
> (concept DOI, resolving to the latest deposited version; version 1.3.3:
> https://doi.org/10.5281/zenodo.25631855; versions 1.3.0 to 1.3.2 were not deposited
> separately; version 1.2.0: https://doi.org/10.5281/zenodo.24089310;
> version 1.0.0, the version of the article's first submission: https://doi.org/10.5281/zenodo.23736474)

A BibTeX entry is available through the "Cite this repository" button of GitHub (file
`CITATION.cff`). We would be glad to hear about the work in which the tool was useful:
open an issue on this repository.

## What it does

- reads a BPMN 2.0 file and builds the reduced process graph $M_i$ (activities,
  gateways, events, flows, lanes, data objects, data stores, annotations, flow
  conditions, default flows);
- applies the six patterns $P_1$ to $P_6$ of the transformation $T$ (four closed, two
  open; a seventh, optional pattern $P_7$ comes with the extensions) and the hybrid
  corroboration predicate $\kappa$ (position clue: the task is immediately followed by a
  branching exclusive or inclusive gateway, one with at least two outgoing flows, a
  gateway that only merges branches does not count; lexical clue: a decision verb in
  its label); since version 1.3.0 the refined algorithm (the algorithm run without
  extension) also reads the data declared at
  process level (`ioSpecification`) as data objects ($P_2$), treats an event with a
  conditional definition as a data-carrying event ($P_3$) and, for a decision retained
  by the position clue alone, suggests a name taken from the question of the gateway
  (the naming function $\delta$ is only changed by the expert);
- writes a DMN 1.3 file with DMNDI layout, **stable identifiers** derived from the BPMN
  elements (`Decision_T3`, `InputData_do_dossier`) and a **trace element** on every node
  and requirement (source element, pattern, clues), checks eight invariants on the
  result (acyclicity, well-formed requirements, no duplicate arc, ...) and records every
  question left to the human expert; a `.trace.json` file accompanies the DMN;
- with the `logique` extension, writes for each decision followed by a branching gateway a
  **decision table** whose rules are read from the conditions written on the outgoing
  sequence flows (FEEL, JUEL, JavaScript subsets) and written as FEEL unary tests, with
  typed input columns, the default flow as last rule (hit policy FIRST) and, for a
  yes/no gateway without conditions, a boolean input named after the question; tables
  whose every rule is written are executable by a DMN engine;
- **synchronises** a DRD modified in Camunda Modeler back to the BPMN file
  (`synchroniser`: renamed, added or removed decisions, input data, requirements,
  knowledge sources, table rules written as flow conditions), then replays the
  transformation and checks that it gives the modified DRD back; **analyses the impact**
  of a modified process on a previously produced DRD (`impact`: vanished or renamed
  nodes, invalidated requirements);
- with the `indice-semantique` extension, adds a third clue to $\kappa$: a light
  multilingual sentence model (MiniLM-L12, ONNX, 118 MB, run on the CPU) and a logistic
  classifier trained on hand-written labels judge whether a label is decisional in any
  language; each label is embedded on its own, so its score depends on that label only;
  the clue never retains a decision alone, it proposes it to the expert with its score
  and the nearest training example;
- offers the inverse transformation $T^{-1}$ (DRD to BPMN skeleton, written with a
  verdict file): replaying $T$ on the skeleton with that verdict file gives the DRD
  back, $T(T^{-1}(M)) = M$, when the DRD is one that $T$ produces (every requirement
  ends on a decision and no input data, knowledge source or business knowledge model is
  isolated); for any other DRD the `inverser` command and the interface report the
  nodes and requirements that are lost, and the command returns code 1;
- offers a generator of test
  models with their oracle (the expected DRD, computed apart from the transformation
  code while the model is built), a CSV register of all runs, five optional
  extensions of the algorithm, disabled by default (`EXTENSIONS-ALGORITHME.md`), and an
  open benchmark on 3,761 third-party models (`BANC-OUVERT.md`).

## Requirements

Python 3.10 or later (developed and tested with Python 3.13) and two libraries, lxml
(co-evolution, XSD validation) and openpyxl (used by one test):

```
pip install -r requirements.txt
```

Everything runs offline. The web interface embeds the bpmn-js and dmn-js viewers.

The semantic clue is optional. It needs three more libraries at run time (two others
serve to download the model and to retrain the classifier) and the model files (about
135 MB in all, of which 118 MB for the ONNX model; downloaded once, not versioned in the
public repository):

```
pip install -r requirements-semantique.txt
python outils/telecharger-modele.py
```

Without them, the extension is listed as unavailable and everything else works.

## Use

From the root of the repository:

```
python cli.py transformer corpus/fimex.bpmn -o fimex.dmn -a corpus/fimex.arbitrages.json
python cli.py transformer corpus/fimex.bpmn -o fimex.dmn --extensions logique   # decision tables
python cli.py synchroniser corpus/fimex.bpmn fimex-modifie.dmn -a corpus/fimex.arbitrages.json -o fimex-mis-a-jour.bpmn
python cli.py impact fimex.dmn fimex-modifie.bpmn -a corpus/fimex.arbitrages.json
python cli.py inverser fimex.dmn -o fimex-squelette.bpmn
python cli.py valider "corpus/*.bpmn" "jeux-test-camunda/*.bpmn"   # the 20 models against their expert references
python cli.py generer 100 -d generes       # 100 generated models with their oracle
python cli.py campagne 1000                # mass campaign: invariants, oracle, round trip on each produced DRD
python cli.py servir                       # web interface at http://localhost:8765
python cli.py registre --dernieres 10      # summary of the experiment register
python cli.py extensions                   # the five optional extensions, and the three integrated generalisations
```

`fimex-modifie.dmn` and `fimex-modifie.bpmn` are not shipped: they are to be produced by
the user (the DRD `fimex.dmn` edited in an editor such as Camunda Modeler for
`synchroniser`, a modified copy of the process `corpus/fimex.bpmn` for `impact`).

Every `transformer` or `valider` run appends a line to `experimentations/registre.csv`
and writes its outputs next to it; a `campagne` run appends one line to
`experimentations/campagnes.csv`. Add `--sans-registre` (or set `BPMN2DMN_SANS_REGISTRE=1`)
to leave the register as published. A register written without the columns added in
version 1.2 is migrated in place (no line is lost).

On Windows, `Lancer-application.bat` starts the web interface with a double click. On
macOS, `Lancer-application.command` does the same from the Finder; on Linux, run
`sh lancer-application.sh` from the folder. Both check for Python 3.10 or later and, if
lxml or openpyxl is missing, install them once into a local `.venv` folder (an Internet
connection is needed for that first run only). A folder copied from Windows or extracted
from an archive may lose the execution permission: run `chmod +x Lancer-application.command
lancer-application.sh` once, and on macOS open the `.command` file the first time with a
right click, then Open, so that the system accepts it. The
interface has three tabs: extraction (BPMN to DRD, with the expert's verdicts and the
decision tables), inverse path (DRD to BPMN skeleton) and co-evolution (a modified DRD
synchronised back to the process, or the impact of a modified process on the DRD).
The code, its comments, the messages of the tool and the secondary notes (`LISEZ-MOI.md`
files) are written in French.

## Layout of the repository

| Folder or file | Content |
|---|---|
| `bpmn2dmn/` | the library: parser, metamodels, transformation, validation, serialiser, layout of the DRD (`disposition.py`), inverse transformation, generator, extensions, register, reports (`rapports.py`), `feel.py` (flow conditions and FEEL tests), `coevolution.py` (traceability, synchronisation, impact), `semantique.py` (semantic clue) |
| `bpmn2dmn/modeles/` | the training labels and the trained classifier of the semantic clue; the language model files are downloaded here (`minilm-multilingue/`, checksums in `minilm-multilingue.sha256`) |
| `cli.py`, `app.py`, `ui/` | command line, local web server and interface |
| `corpus/` | the ten detailed models of the validation corpus (FIMEX, COPD and eight others) with their expert references (`.gold`), the FIMEX and COPD verdict files (`fimex.arbitrages.json`, `copd.arbitrages.json`) and the FIMEX reference DRD |
| `jeux-test-camunda/` | the ten simple models of the validation corpus, with their expert references; they open in Camunda Modeler |
| `catalogue-patterns/` | one small model per pattern, per guard and per limit case, with the expected result; `resultats-extensions/` gives the effect of the extensions, decision tables included |
| `tests/` | unit and robustness tests (`python -m unittest discover -s tests`, 152 tests; one is skipped when the language model is installed, and the `TestIndiceSemantique` class is skipped when it is not); `controle_interface.py` drives the web interface headlessly |
| `build-xsd/` | the OMG XML schemas of BPMN 2.0 and DMN 1.3, used by the schema checks |
| `outils/` | side tools: baselines, parallel campaigns, XSD validation, captures, training and evaluation of the semantic clue (`entrainer-indice-semantique.py`, `evaluer-indices.py`), measurement of the co-evolution (`mesurer-coevolution.py`), evaluation of the decision tables by an independent FEEL interpreter (`exporter-tables.py`, `evaluer-tables-feel.js`), benchmark (`telecharger-banc.py`, `banc-ouvert.py`) |
| `banc-sap-sam/` | the run of version 1.3.1 on the SAP Signavio Academic Models: scripts, log and summaries (the models themselves are not redistributed) |
| `experimentations/` | the register of extractions (`registre.csv`, `campagnes.csv`), its column dictionary, the outputs of each run, the evaluation of the $\kappa$ variants on the corpus and the logs of the large campaigns (`journaux/`) |
| `banc-ouvert/` | the synthesis of the open benchmark (`synthese.md`, `resultats.csv`, the German sample); the 3,761 downloaded models are not versioned in the public repository |
| `EXTENSIONS-ALGORITHME.md` | description of the five optional extensions and of the three generalisations integrated into the refined algorithm in version 1.3.0 |
| `TRACABILITE-COEVOLUTION.md` | stable identifiers, trace, synchronisation and impact analysis |
| `BANC-OUVERT.md` | the open benchmark: collections, protocol, results |
| `COMMANDES.md` | complete reference, in French, of every command: launchers, `cli.py` commands with all their options, tools, tests, web interface and local API |

## Reproducing the figures of the article

- `python cli.py valider "corpus/*.bpmn" "jeux-test-camunda/*.bpmn"` prints, for each of the
  twenty models, the detected decisions against the expert reference, then the precision and
  recall (59 decisions, 32 in `corpus/` and 27 in `jeux-test-camunda/`);
- `experimentations/registre.csv` is the register cited in the article; one line is
  enough to replay an extraction identically (`experimentations/LISEZ-MOI.md`);
- `python cli.py campagne N` repeats the large-scale check of the implementation;
- `python outils/evaluer-indices.py` compares the variants of $\kappa$ (position, lexical,
  semantic and their combinations) on the corpus; `python outils/banc-ouvert.py` replays
  the open benchmark after `python outils/telecharger-banc.py`.

## What changed in version 1.2

Version 1.2 adds four things: the decision tables are written in FEEL from the flow
conditions; the identifiers of the DRD are stable and every element carries its trace,
which makes the DMN-to-BPMN synchronisation and the impact analysis possible; the closed
verb list of $\kappa$ can be complemented by a semantic clue that reads any language;
and the tool has been run on 3,761 models written by others.

The stable identifiers change the text of the DMN file, not the DRD: on FIMEX,
`tests/test_tracabilite_coevolution.py` checks that the DRD (same nodes, same names,
same requirements) is that of an output kept in the register with the former numbered
identifiers. The outputs of the algorithm without extension are pinned by fingerprints
on three models (FIMEX, COPD and `01-credit-bancaire`; `tests/test_extensions.py`), and
each pattern of the catalogue is compared with its expected DRD
(`tests/test_catalogue.py`). Version 1.2.1 then changes the position clue and the COPD
model, see below.

## Changes in 1.2.1

Version 1.2.1 (15 November 2026) corrects the position clue and one model of the corpus. The figures of the
corpus given here are unchanged in version 1.3.0; those of the open benchmark are given
for version 1.3.0 in `BANC-OUVERT.md`.

1. The position clue is restricted to branching gateways: an activity has it only when
   it is immediately followed by an exclusive or inclusive gateway with at least two
   outgoing flows. A gateway that only merges branches applies no verdict and no longer
   designates the activity before it. The same restriction applies to the gateways read
   by the extensions `conditions-passerelle`, `noms-suggeres` and `logique`, and to the
   gateway on which `synchroniser` writes the rules of a decision table.
2. `corpus/copd.bpmn` is a faithful transcription of Figure 1 of Bazhenova et al. (2019):
   four user tasks, two collapsed sub-processes, three untyped tasks, two branching and
   two merging gateways, and the EHR data store drawn twice as in the figure (the first
   reference is written by *Evaluate request* and read by *Evaluate hospitalization*, the
   second is read and written by *Make working diagnosis*). The earlier transcription typed eight tasks as user tasks, had a
   single sub-process and no merging gateway.
3. One test added (`test_kappa_position_ignore_la_convergence`): the suite of version
   1.2.1 has 142 tests (141 passed and 1 skipped when the language model is installed).
4. `outils/banc-ouvert.py` reports the share of each activity type against the total of
   the activities (32,669) and writes relative paths in its log.
5. Two campaign logs are included in `experimentations/journaux/`:
   `campagne-10-millions-2026-09-04.log` (10,000,000 generated models, 9 processes,
   15,147 s, no divergence) and `campagne-30000.log` (30,000 models, seeds 2,000,000 to
   2,029,999). The first log dates from 4 September 2026, before version 1.2; version
   1.2.1 was replayed on 10,000 generated models (`experimentations/campagnes.csv`).

On the validation corpus of twenty models the 59 decisions are still all found (precision and
recall 100%); the candidates go from 109 to 106 and the points submitted to the expert
from 124 to 121, both on the COPD model. The
results of the open benchmark change more, since many activities of its models are
followed by a gateway that only merges branches: see `BANC-OUVERT.md`.

## Changes in 1.3.0

Version 1.3.0 (16 November 2026) makes three rules, optional extensions until version
1.2.1, part of the refined algorithm. Each one generalises an existing pattern; the six
patterns $P_1$ to $P_6$ and the definition of the candidate activities are unchanged.

1. Data declared at process level (`ioSpecification`, `dataInput` and `dataOutput`) and
   read or written by an activity are treated as data objects: pattern $P_2$ applies
   (formerly `donnees-processus`).
2. An event with a conditional definition carries data: pattern $P_3$ applies, as for a
   message or a signal event (formerly `evenements-conditionnels`).
3. A decision retained by the position clue alone receives a suggested name, taken from
   the question of the gateway that follows it; the DRD is not changed and the naming
   function $\delta$ is only modified when the expert accepts the name (formerly
   `noms-suggeres`).

Five optional extensions remain, disabled by default: `definition-etendue`,
`conditions-passerelle`, `roles-gouvernants`, `logique` and `indice-semantique`
(`--extensions toutes` activates these five). A command or a request that still names
one of the three integrated rules as an extension is refused with a message saying that
it is part of the refined algorithm since version 1.3.0.

On the validation corpus nothing changes: no model has a conditional event or process
data, and no decision receives a suggested name. The results of `valider` on the twenty
models are those of version 1.2.1 (59 decisions, 106 candidates, 121 points
submitted to the expert). Only the wording of two messages differs: the question asked
about a candidate without any clue is now a sentence of its own ("Est-ce une décision ?"),
and an annotation proposed as a business knowledge model is said to state a rule whose
logic remains to be written ("elle énonce une règle, dont la logique reste à écrire"):
the node is created without encapsulated logic. The fingerprints of
`tests/test_extensions.py` were recomputed for these two texts alone
(same DMN text, same nodes, same requirements). The pools of `corpus/fimex.bpmn` and
`jeux-test-camunda/07-bourse-etudes.bpmn` are labelled "e-GUCE - module e-GOV
(MINCOMMERCE)" and "Université - Service des bourses"; a pool label is not read by
the transformation, the DRDs are unchanged and only the model codes of these two
files change in the register (lines EXP-000201 and EXP-000202). In the pattern catalogue, `C10` now yields its input data
without extension (verdict "conforme" instead of "limite") and `B01`, `B04` and `B09`
show a suggested name. One test is added
(`test_regles_reportees_sur_la_passerelle_de_branchement`): the suite has 143 tests
(142 passed and 1 skipped when the language model is installed). On the open benchmark the
three rules change neither the candidates, the retained decisions nor the points
submitted to the expert;
68 of the 3,754 models gain input data and requirements (`BANC-OUVERT.md`). Version
1.3.0 was replayed on 10,000 generated models, with no divergence
(`experimentations/campagnes.csv`); the generator produces neither conditional events
nor process data, and its oracle is unchanged.

## Changes in 1.3.1

Version 1.3.1 (24 November 2026) changes only the drawing of the DRD, written in the
DMNDI block of the DMN file. The transformation, the DRD itself (nodes, requirements,
identifiers, trace) and all the measures are unchanged.

1. A new module, `bpmn2dmn/disposition.py`, lays the DRD out in layers (Sugiyama, Tagawa
   and Toda, 1981). A decision is placed one layer above the highest of its required
   decisions. An input data, a knowledge source or a BKM is placed just below the lowest
   decision it serves, instead of on a common bottom row. A BKM or a knowledge source
   that serves a single decision is placed on its side (BKM on the left, source on the
   right); a knowledge source or a BKM that serves several decisions is also tried above
   them, an input data never. The order of each row minimises the line crossings
   (barycentre sweeps, then an exact branch and bound search, within a fixed budget);
   the abscissas bring each symbol close to its neighbours (least squares under order
   constraints, solved by isotonic regression); a requirement that crosses several
   layers is given a reserved passage in each of them, so that it crosses no symbol,
   and is drawn as a straight line whenever this adds no defect. Parts of the DRD with
   no link between them are placed side by side, row by row.
2. `disposition.defauts` measures a drawing: line crossings, overlapping lines, symbols
   crossed by a line, overlapping symbols, bends. The drawing of version 1.3.0 is kept
   unchanged whenever it has none of these defects; otherwise the better of the two
   drawings is written. FIMEX, without and with the expert's verdicts, keeps exactly the
   drawing of the published figures.
3. On the 110 DRDs of the corpus, of the test sets and of the pattern catalogue (each
   model without extension, with the expert's verdicts when they are provided, and with
   the extensions), the reading defects go from 187 to 0; 27 drawings change, the 83
   others are identical. On 2,000 DRDs produced by the generator (1,000 seeds, without
   and with the extensions), the drawings with at least one defect go from 1,290 to 83;
   the remaining crossings come from dense generated graphs in which several inputs are
   shared by the same decisions. The layout takes 7 ms on average on these DRDs, and
   less than half a second in the worst case.
4. `tests/test_disposition.py` adds eight tests (no reading defect on the models
   provided, FIMEX drawing unchanged, never worse than version 1.3.0, determinism,
   information always flowing upwards, side placement, a chain of 300 decisions, and a
   modified FIMEX whose DRD, impact analysis and synchronisation follow the change): the
   suite has 151 tests. The fingerprints of `tests/test_extensions.py` were recomputed
   for COPD and `01-credit-bancaire`, whose DMNDI block alone changes. The outputs and
   the figure of the pattern `B08` in `catalogue-patterns/` were regenerated; the other
   outputs of the catalogue are unchanged.
5. `outils/capturer_dmn.py`, `outils/capturer_bpmn.py` and `outils/verifier_rendu_jeux.py`
   delete the temporary page they write in `ui/`.

## Changes in 1.3.3

Version 1.3.3 (25 December 2026) changes no code. The transformation, the DRD, the
decision tables, the co-evolution and the measures of version 1.3.2 are unchanged.

1. The reference of the associated article, in this file and in `CITATION.cff`, takes the
   title of the article: *Data-driven extraction of DMN decision models from BPMN
   processes: A formal graph transformation approach with hybrid candidate filtering*.
2. The verification campaign of 10,000 generated models (`python cli.py campagne 10000`)
   was run again and is recorded in `experimentations/campagnes.csv` under this version:
   10,000 models verified, no divergence, the same counts as under versions 1.2.0 to
   1.3.0.
3. The benchmark on the SAP Signavio collection (`banc-sap-sam/`) was made with version
   1.3.1 and has not been run again.

## Changes in 1.3.2

Version 1.3.2 (21 December 2026) corrects the co-evolution on files that declare BPMN as
their default namespace. The transformation, the DRD and the measures of the earlier
versions are unchanged.

1. When the synchronisation writes a rule of a decision table as a condition on a
   sequence flow, the type of the condition (`tFormalExpression`) was always written with
   the `bpmn:` prefix, even in a file that does not declare this prefix. The updated file
   was then rejected by the BPMN 2.0 schema. The type now takes the prefix that the file
   gives to BPMN, and no prefix when BPMN is the default namespace
   (`coevolution.EditeurBPMN.poser_condition`). The defect was found by running the
   synchronisation on models written by others: of the 71 schema-valid source files that
   yield at least one decision in the English models of `bpmn-for-research` and in the OMG
   models, 12 gave an updated file that the schema rejected; all 71 are now valid.
2. `outils/mesurer-coevolution.py` measures the co-evolution. On the validation corpus,
   the edit of the DRD (a decision renamed, an input data and a knowledge source added, a
   new decision inserted) is carried over to the process and the replayed transformation
   gives back the modified DRD on 19 models out of 20; on the COPD model, the inserted task
   inherits the knowledge source of its lane, which the expert's verdicts make an
   authority, and the report names this difference. The rules written in the 34 tables to
   complete (70 rules) are carried over as 70 FEEL conditions on the flows and read back
   as 34 executable tables. On the models written by others, with the extended definition,
   the modified DRD is found again on the 82 models that have at least one decision.
3. `outils/exporter-tables.py` and `outils/evaluer-tables-feel.js` have the cells of the
   executable decision tables evaluated by feelin, the FEEL interpreter of bpmn.io, which
   is independent of this tool (`npm install feelin`): 31 tables, 63 rules, 65 cells, no
   difference between the rule selected and the rule expected.
4. `tests/test_tracabilite_coevolution.py` adds one test (type of the condition with and
   without a prefix): the suite has 152 tests.

## Licence

- Everything in this repository (code, models, references, register) is released under
  the MIT licence, see `LICENSE`.
- Embedded viewers bpmn-js and dmn-js: bpmn.io licence, see `ui/lib/LICENSE-bpmn.io.txt`.
  The "Powered by bpmn.io" mark must be kept.
- OMG schemas in `build-xsd/`: Copyright Object Management Group, redistributed unchanged.
- The language model of the semantic clue (paraphrase-multilingual-MiniLM-L12-v2, ONNX
  export by Xenova) is distributed by its authors under the Apache 2.0 licence.
- The models of the open benchmark: camunda/bpmn-for-research (academic use only, link
  to the repository to be kept) and bpmn-miwg-test-suite (OMG).
- The benchmark models and the language model are not in the public repository, where
  they are downloaded by the user; when present in the folder, they are redistributed
  under their original licences.

## Authors

- Francis Edjenguele, University of Douala and Single Window for Foreign Trade
  Operations (GUCE), Douala, Cameroon
- Rodrigue Djeumen, University of Douala, Cameroon

The FIMEX model is published with the agreement of GUCE.
