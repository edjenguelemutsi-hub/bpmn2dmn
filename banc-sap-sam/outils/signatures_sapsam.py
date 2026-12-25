# -*- coding: utf-8 -*-
"""
Signature de contenu de chaque modèle BPMN 2.0 de SAP-SAM, pour repérer les
copies : empreinte de la liste triée des formes (type et libellé) et des
flux (types et libellés de leurs extrémités).

    python -I signatures_sapsam.py ARCHIVE.zip SORTIE [--processus N]

Écrit SORTIE/signatures/<fichier>.csv (model_id ; signature).
"""
import argparse
import csv
import hashlib
import io
import json
import os
import zipfile
from multiprocessing import Pool

BPMN2 = "http://b3mn.org/stencilset/bpmn2.0#"


def signature(texte):
    try:
        m = json.loads(texte)
    except ValueError:
        return ""
    formes = {}

    def parcourir(f):
        for c in f.get("childShapes") or []:
            formes[c.get("resourceId")] = c
            parcourir(c)

    parcourir(m)

    def etiquette(c):
        p = c.get("properties") or {}
        n = p.get("name")
        n = "" if n is None or isinstance(n, (dict, list)) else " ".join(str(n).lower().split())
        return "%s:%s" % ((c.get("stencil") or {}).get("id") or "", n)

    elements = sorted(etiquette(c) for c in formes.values())
    arcs = []
    for c in formes.values():
        for o in c.get("outgoing") or []:
            r = o.get("resourceId") if isinstance(o, dict) else None
            if r in formes:
                arcs.append(etiquette(c) + ">" + etiquette(formes[r]))
    arcs.sort()
    return hashlib.sha1(("\n".join(elements) + "\n#\n" + "\n".join(arcs)).encode("utf-8")).hexdigest()


def traiter(tache):
    archive, nom, sortie = tache
    base = os.path.splitext(os.path.basename(nom))[0]
    cible = os.path.join(sortie, "signatures", base + ".csv")
    if os.path.exists(cible):
        return nom
    csv.field_size_limit(2 ** 31 - 1)
    with zipfile.ZipFile(archive) as z, z.open(nom) as brut, \
            open(cible + ".tmp", "w", encoding="utf-8", newline="") as out:
        w = csv.writer(out)
        w.writerow(["model_id", "signature"])
        rd = csv.reader(io.TextIOWrapper(brut, encoding="utf-8", newline=""))
        h = next(rd)
        ij, ins, iid = h.index("Model JSON"), h.index("Namespace"), h.index("Model ID")
        for r in rd:
            if len(r) > max(ij, ins) and r[ins] == BPMN2:
                w.writerow([r[iid], signature(r[ij])])
    os.replace(cible + ".tmp", cible)
    return nom


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("archive")
    p.add_argument("sortie")
    p.add_argument("--processus", type=int, default=10)
    a = p.parse_args()
    os.makedirs(os.path.join(a.sortie, "signatures"), exist_ok=True)
    with zipfile.ZipFile(a.archive) as z:
        noms = sorted(n for n in z.namelist() if n.endswith(".csv") and "/models/" in n)
    with Pool(a.processus) as pool:
        for k, n in enumerate(pool.imap_unordered(traiter, [(a.archive, n, a.sortie) for n in noms]), 1):
            print("%d/%d %s" % (k, len(noms), n), flush=True)
