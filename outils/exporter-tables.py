# -*- coding: utf-8 -*-
"""
Écrit dans un fichier JSON les tables de décision produites sur le catalogue
de patrons et sur le corpus de validation (extensions « logique »,
« définition étendue » et, s'il est installé, « indice sémantique ») :
colonnes d'entrée, politique de sélection, règles et cellules FEEL. Le
fichier sert à `outils/evaluer-tables-feel.js`, qui fait évaluer les
cellules par un interpréteur FEEL indépendant de l'outil.

    python -X utf8 outils/exporter-tables.py tables.json
"""
import glob
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)

from bpmn2dmn import semantique  # noqa: E402
from bpmn2dmn.parseur import parser_bpmn  # noqa: E402
from bpmn2dmn.qualification import VIDE  # noqa: E402
from bpmn2dmn.transformation import transformer  # noqa: E402

ENSEMBLES = (("catalogue de patrons", ["catalogue-patterns/*.bpmn"]),
             ("corpus de validation", ["corpus/*.bpmn", "jeux-test-camunda/*.bpmn"]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    extensions = ["logique", "definition-etendue"]
    if semantique.disponible():
        extensions.append("indice-semantique")
    tables = []
    for ensemble, motifs in ENSEMBLES:
        for motif in motifs:
            for fichier in sorted(glob.glob(os.path.join(RACINE, motif))):
                mf = transformer(parser_bpmn(fichier), VIDE, extensions)
                for decision, table in mf.logique.items():
                    tables.append({
                        "ensemble": ensemble,
                        "modele": os.path.basename(fichier),
                        "decision": decision,
                        "politique": table["politique"],
                        "executable": bool(table["executable"]),
                        "entrees": [{"variable": c["variable"], "type": c["type"]}
                                    for c in table["entrees"]],
                        "regles": [{"branche": r.get("branche"),
                                    "defaut": bool(r.get("defaut")),
                                    "cellules": r["cellules"]} for r in table["regles"]]})
    with open(sys.argv[1], "w", encoding="utf-8") as sortie:
        json.dump(tables, sortie, ensure_ascii=False, indent=1)
    print("%d tables, dont %d exécutables" % (len(tables),
                                              sum(1 for t in tables if t["executable"])))


if __name__ == "__main__":
    main()
