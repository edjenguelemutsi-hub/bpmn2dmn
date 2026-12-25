# -*- coding: utf-8 -*-
"""
Le rapport d'extraction sous forme de dictionnaire, tel qu'il est écrit en
JSON par la ligne de commande, renvoyé par l'application web et conservé
par le registre des expérimentations.
"""
from __future__ import annotations

from .extensions import variante
from .validation import verifier_invariants


def rapport_json(mf) -> dict:
    r = _rapport_json_base(mf)
    if mf.extensions:
        r["extensions"] = list(mf.extensions)
        r["variante"] = variante(mf.extensions)
    if mf.suggestions_noms:
        r["suggestions_noms"] = dict(mf.suggestions_noms)
    if mf.logique:
        r["logique"] = {did: _table_json(table) for did, table in mf.logique.items()}
    return r


def _table_json(table: dict) -> dict:
    """Une table de décision (extension logique) dans le rapport."""
    return {"passerelle": table["passerelle"],
            "politique": table.get("politique", "UNIQUE"),
            "executable": bool(table.get("executable")),
            "entrees": [{"variable": c["variable"], "libelle": c["libelle"],
                         "type": c["type"], "source": c["source"]}
                        for c in table.get("entrees", [])],
            "regles": [{"branche": x["branche"], "cellules": x["cellules"],
                        "lue": x["lue"], "defaut": x["defaut"],
                        "condition": x["condition"]}
                       for x in table.get("regles", [])],
            "branches": [b["sortie"] for b in table["branches"]]}


def _rapport_json_base(mf) -> dict:
    return {
        "nom": mf.nom,
        "resume": mf.resume(),
        "decisions": [{"id": n.id, "nom": n.nom, "origine": n.origine,
                       "motif": mf.motifs_corroboration.get(n.id, "")}
                      for n in mf.decisions],
        "inputs": [{"id": n.id, "nom": n.nom, "pattern": n.pattern}
                   for n in mf.inputs],
        "sources": [{"id": n.id, "nom": n.nom, "pattern": n.pattern}
                    for n in mf.sources],
        "bkms": [{"id": n.id, "nom": n.nom} for n in mf.bkms],
        "IR": mf.IR, "KR": mf.KR, "AR": mf.AR,
        "acyclique": mf.acyclique(),
        "invariants_violes": verifier_invariants(mf),
        "a_confirmer": [{"cle": p.cle, "categorie": p.categorie,
                         "objet": p.objet, "motif": p.motif,
                         "proposition": p.proposition}
                        for p in mf.a_confirmer],
        "ecartes": [{"cle": p.cle, "categorie": p.categorie,
                     "objet": p.objet, "motif": p.motif}
                    for p in mf.ecartes],
    }
