# -*- coding: utf-8 -*-
"""
Synthèse du banc SAP-SAM : lit SORTIE/resultats/*.csv et écrit
SORTIE/synthese.md et SORTIE/synthese.json.

    python -I synthese_sapsam.py SORTIE [--distincts]

Avec --distincts, un seul exemplaire de chaque modèle au contenu identique
est compté (signatures de signatures_sapsam.py) ; les fichiers écrits sont
alors synthese-distincts.md et synthese-distincts.json.
"""
import csv
import glob
import json
import os
import statistics
import sys
from collections import Counter, defaultdict

VARIANTES = ["reference", "definition-etendue", "definition-etendue+indice-semantique"]
SOMMES = ["activites", "activites_utilisateur", "activites_regle_metier", "activites_generiques",
          "sous_processus", "passerelles", "passerelles_exclusives", "flux_sequence",
          "objets_donnees", "magasins_donnees", "annotations", "couloirs",
          "da_candidats", "da_retenus", "da_position_seule", "da_lexical_seul", "da_deux_indices",
          "da_non_corrobores", "decisions", "donnees_entree", "sources_connaissance", "bkm",
          "ef_exigences", "ir", "kr", "ar", "points_expert", "pe_candidats", "pe_ressources",
          "pe_annotations", "pe_hors_definition", "activites_generiques_corroborees",
          "tables_decision", "regles", "regles_feel", "tables_executables", "conv_conditions",
          "taches_table_remplie", "table_retenue"]


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def main():
    sortie = sys.argv[1]
    distincts = "--distincts" in sys.argv
    csv.field_size_limit(2 ** 31 - 1)
    garder = None
    if distincts:
        premier = {}
        for chemin in glob.glob(os.path.join(sortie, "signatures", "*.csv")):
            with open(chemin, encoding="utf-8", newline="") as fh:
                for r in csv.DictReader(fh):
                    s = r["signature"] or r["model_id"]
                    if s not in premier or r["model_id"] < premier[s]:
                        premier[s] = r["model_id"]
        garder = set(premier.values())
    lus = 0
    echecs = Counter()
    exceptions = Counter()
    agg = {v: defaultdict(float) for v in VARIANTES}
    par_langue = {v: defaultdict(lambda: defaultdict(float)) for v in VARIANTES}
    controles = {v: Counter() for v in VARIANTES}
    durees = {v: [] for v in VARIANTES}
    sans_decision = Counter()
    modeles = 0
    fichiers = sorted(glob.glob(os.path.join(sortie, "resultats", "*.csv")))
    for chemin in fichiers:
        with open(chemin, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                v = r["variante"]
                if garder is not None and r["model_id"] not in garder:
                    continue
                if v == "reference":
                    modeles += 1
                if r["lu"] == "0":
                    echecs[r["erreur"]] += 1
                    continue
                if r["erreur"]:
                    exceptions[(v, r["erreur"][:80])] += 1
                    continue
                if v == "reference":
                    lus += 1
                lg = r.get("langue") or "?"
                for k in SOMMES:
                    agg[v][k] += f(r.get(k))
                    par_langue[v][lg][k] += f(r.get(k))
                agg[v]["modeles"] += 1
                par_langue[v][lg]["modeles"] += 1
                if f(r.get("decisions")) == 0:
                    sans_decision[v] += 1
                    par_langue[v][lg]["sans_decision"] += 1
                c = controles[v]
                c["invariants_ok"] += 1 if f(r.get("invariants_violes")) == 0 else 0
                c["relu_ok"] += 1 if r.get("dmn_relu_conforme") in ("1", "True") else 0
                c["acyclique"] += 1 if r.get("acyclique") in ("1", "True") else 0
                c["determinisme"] += 1 if r.get("determinisme") == "1" else 0
                if r.get("aller_retour") not in ("", None):
                    c["ar_testes"] += 1
                    c["ar_ok"] += 1 if r["aller_retour"] in ("1", "True") else 0
                durees[v].append(f(r.get("duree_totale_ms")))
    res = {"fichiers": len(fichiers), "modeles_bpmn": modeles, "lus": lus,
           "echecs_lecture": dict(echecs.most_common()), "exceptions": {"%s | %s" % k: n for k, n in exceptions.items()},
           "variantes": {}}
    for v in VARIANTES:
        a = agg[v]
        d = sorted(durees[v]) or [0]
        res["variantes"][v] = {
            "totaux": {k: a[k] for k in ["modeles"] + SOMMES},
            "controles": dict(controles[v]),
            "modeles_sans_decision": sans_decision[v],
            "duree_ms_moyenne": statistics.mean(d), "duree_ms_mediane": statistics.median(d),
            "duree_ms_p99": d[int(0.99 * (len(d) - 1))], "duree_ms_max": d[-1],
            "par_langue": {lg: dict(x) for lg, x in par_langue[v].items()},
        }
    suffixe = "-distincts" if distincts else ""
    with open(os.path.join(sortie, "synthese%s.json" % suffixe), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)

    L = []
    L.append("# Banc SAP-SAM : synthèse%s\n" % (" (un exemplaire par modèle au contenu identique)" if distincts else ""))
    L.append("Fichiers CSV traités : %d ; modèles BPMN 2.0 : %d ; lus : %d ; non lus : %d.\n"
             % (len(fichiers), modeles, lus, sum(echecs.values())))
    L.append("## Modèles non lus\n")
    L.append("| motif | modèles |\n|---|---|")
    for m, n in echecs.most_common(15):
        L.append("| %s | %d |" % (m.replace("|", "/"), n))
    L.append("\nExceptions pendant la transformation : %d.\n" % sum(exceptions.values()))
    for k, n in exceptions.most_common(10):
        L.append("- %s : %d" % (k, n))
    L.append("\n## Robustesse\n")
    L.append("| variante | modèles | invariants 8/8 | DMN relu conforme | DRD sans circuit | déterminisme | aller-retour (testés / exacts) | durée moyenne (ms) | médiane | 99e centile | max |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for v in VARIANTES:
        c = controles[v]
        x = res["variantes"][v]
        L.append("| %s | %d | %d | %d | %d | %d | %d / %d | %.2f | %.2f | %.2f | %.1f |" % (
            v, agg[v]["modeles"], c["invariants_ok"], c["relu_ok"], c["acyclique"], c["determinisme"],
            c["ar_testes"], c["ar_ok"], x["duree_ms_moyenne"], x["duree_ms_mediane"], x["duree_ms_p99"], x["duree_ms_max"]))
    L.append("\n## Résultats par variante\n")
    cols = ["modeles", "activites", "activites_utilisateur", "activites_regle_metier", "activites_generiques",
            "da_candidats", "da_retenus", "da_position_seule", "da_lexical_seul", "da_deux_indices",
            "decisions", "ef_exigences", "points_expert", "activites_generiques_corroborees"]
    L.append("| variante | " + " | ".join(cols) + " | modèles sans décision | points par décision |")
    L.append("|---|" + "---|" * (len(cols) + 2))
    for v in VARIANTES:
        a = agg[v]
        L.append("| %s | %s | %d | %s |" % (v, " | ".join("%d" % a[k] for k in cols), sans_decision[v],
                                           ("%.2f" % (a["points_expert"] / a["decisions"])) if a["decisions"] else "-"))
    L.append("\n## Tâches de règle métier dotées d'une table remplie par le modélisateur\n")
    L.append("| variante | tâches | retenues comme décision |\n|---|---|---|")
    for v in VARIANTES:
        L.append("| %s | %d | %d |" % (v, agg[v]["taches_table_remplie"], agg[v]["table_retenue"]))
    L.append("\n## Par langue des libellés (variante de référence, puis définition étendue)\n")
    for v in VARIANTES[:2] + VARIANTES[2:]:
        L.append("\n### %s\n" % v)
        L.append("| langue | modèles | activités | candidats DA | décisions | points expert | modèles sans décision | points par décision |")
        L.append("|---|---|---|---|---|---|---|---|")
        for lg, x in sorted(par_langue[v].items(), key=lambda t: -t[1]["modeles"]):
            L.append("| %s | %d | %d | %d | %d | %d | %d | %s |" % (
                lg, x["modeles"], x["activites"], x["da_candidats"], x["decisions"], x["points_expert"],
                x["sans_decision"], ("%.2f" % (x["points_expert"] / x["decisions"])) if x["decisions"] else "-"))
    with open(os.path.join(sortie, "synthese%s.md" % suffixe), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
