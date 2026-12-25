# -*- coding: utf-8 -*-
"""
Extraction de modèles SAP-SAM en fichiers BPMN 2.0 (.bpmn), avec leur
dessin, prêts à être ouverts dans l'application ou dans un outil BPMN.

Deux usages :

1. Sélection commentée à partir des résultats du banc :
     python -I extraire_modeles.py selection ARCHIVE.zip RESULTATS_BANC DOSSIER_SORTIE

2. Modèles choisis par leur identifiant (Model ID) :
     python -I extraire_modeles.py ids ARCHIVE.zip DOSSIER_SORTIE ID1 ID2 ...
   (parcourt toute l'archive : quelques minutes)

Chaque dossier produit contient un fichier index.csv qui décrit ses modèles.
"""
import csv
import glob
import hashlib
import io
import os
import sys
import zipfile
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from signavio_dessin import convertir_avec_dessin  # noqa: E402

BPMN2 = "http://b3mn.org/stencilset/bpmn2.0#"
VARIANTES = ["reference", "definition-etendue", "definition-etendue+indice-semantique"]

CATEGORIES = [
    ("1-taches-avec-table-de-decision", 60,
     "modèles dont une tâche de règle métier porte une table de décision remplie par le modélisateur"),
    ("2-francais", 50, "libellés en français, petits, moyens et grands modèles"),
    ("3-anglais", 50, "libellés en anglais, petits, moyens et grands modèles"),
    ("4-allemand", 50, "libellés en allemand, petits, moyens et grands modèles"),
    ("5-autres-langues", 50, "libellés en néerlandais, espagnol, portugais, italien ou autre langue"),
    ("6-sans-decision-retenue", 40,
     "au moins huit activités et aucune décision retenue, quelle que soit la variante"),
]
COLONNES = ["fichier", "model_id", "nom_du_modele", "langue", "activites", "passerelles",
            "decisions_reference", "decisions_definition_etendue", "decisions_indice_semantique",
            "points_expert_reference", "taches_avec_table", "taches_avec_table_retenues", "csv_source"]


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def _cle(mid):
    return hashlib.sha1(mid.encode()).hexdigest()


def lire_resultats(dossier):
    csv.field_size_limit(2 ** 31 - 1)
    modeles = {}
    for chemin in sorted(glob.glob(os.path.join(dossier, "*.csv"))):
        with open(chemin, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["lu"] != "1" or r["erreur"]:
                    continue
                m = modeles.setdefault(r["model_id"], {"csv_source": r["fichier_csv"], "langue": r["langue"]})
                v = r["variante"]
                m["decisions_" + v] = int(_f(r.get("decisions")))
                if v == "reference":
                    m["activites"] = int(_f(r.get("activites")))
                    m["passerelles"] = int(_f(r.get("passerelles")))
                    m["points_expert"] = int(_f(r.get("points_expert")))
                    m["tables"] = int(_f(r.get("taches_table_remplie")))
                    m["tables_retenues"] = int(_f(r.get("table_retenue")))
    return {k: m for k, m in modeles.items() if all(("decisions_" + v) in m for v in VARIANTES)}


TRANCHES = ((3, 8), (9, 20), (21, 10 ** 9))

# mots propres à une langue (absents des autres langues voisines), pour
# confirmer la langue d'un modèle sur les libellés de ses activités
PROPRES = {
    "FR": set("le les des du et pour avec une aux au est sont vérifier envoyer recevoir demande "
              "client facture commande créer traiter valider dossier paiement livraison réception "
              "contrôler établir préparer saisir informer enregistrer".split()),
    "EN": set("the and of for with is are check send receive order customer request create "
              "review approve invoice process notify prepare payment update get"
              .split()),
}
AUTRES = set("el los las del y para con pedido solicitud cliente factura enviar recibir "
             "o os as do da e com pedido solicitação enviar receber "
             "il lo gli della di per inviare ricevere ordine "
             "der die das und für mit von zu prüfen senden kunde "
             "si cu pentru ve ile bir için ja ning".split())


def _stratifier(candidats, n):
    """Candidats classés par tranche de taille (3 à 8, 9 à 20, plus de 20
    activités), chacun avec sa tranche ; n est le nombre visé."""
    pris = []
    for k, (lo, hi) in enumerate(TRANCHES):
        t = sorted([c for c in candidats if lo <= c[1]["activites"] <= hi], key=lambda c: _cle(c[0]))
        pris += [(c, k) for c in t[: 8 * n]]
    return pris


def _langue_confirmee(xml, langue):
    if langue not in PROPRES:
        return True
    import re
    noms = " ".join(re.findall(r'<(?:\w*[tT]ask|subProcess)\b[^>]*\bname="([^"]*)"', xml)).lower()
    mots = re.findall(r"[a-zàâçéèêëîïôûùœäöüßñ]+", noms)
    propres = sum(1 for m in mots if m in PROPRES[langue])
    autres = sum(1 for m in mots if m in AUTRES)
    return propres >= 3 and propres >= 3 * autres


def _nom_normalise(nom):
    import re
    n = re.sub(r"\((copy|kopie|copie|kopia|copia)\)", "", (nom or "").lower())
    return re.sub(r"[^a-z0-9àâçéèêëîïôûùœäöüßñ]+", " ", n).strip()


def choisir(modeles, sig):
    # un seul exemplaire par contenu identique (le premier dans l'ordre des empreintes)
    vus = set()
    tous = []
    for c in sorted(modeles.items(), key=lambda c: _cle(c[0])):
        s = sig.get(c[0], c[0])
        if s not in vus:
            vus.add(s)
            tous.append(c)
    choix = {}
    deja = set()

    def prendre(nom, liste):
        liste = [(c, k) for c, k in liste if c[0] not in deja]
        choix[nom] = liste
        deja.update(c[0] for c, _ in liste)

    avec_table = sorted([c for c in tous if c[1]["tables"] > 0], key=lambda c: _cle(c[0]))
    manquees = [c for c in avec_table if c[1]["tables_retenues"] < c[1]["tables"]]
    retenues = [c for c in avec_table if c[1]["tables_retenues"] == c[1]["tables"]]
    # chaque liste est un ordre de préférence ; la sélection définitive se fait
    # à l'extraction (langue confirmée, doublons écartés, quotas par tranche)
    prendre(CATEGORIES[0][0], [(c, None) for c in manquees + retenues[: 8 * 60]])
    for (nom, n, _), langues in zip(CATEGORIES[1:5], (["FR"], ["EN"], ["DE"], ["NL", "ES", "PT", "IT", "autre"])):
        prendre(nom, _stratifier([c for c in tous if c[1]["langue"] in langues and c[0] not in deja], n))
    sans = sorted([c for c in tous if c[1]["activites"] >= 8 and c[0] not in deja
                   and all(c[1]["decisions_" + v] == 0 for v in VARIANTES)], key=lambda c: _cle(c[0]))
    prendre(CATEGORIES[5][0], [(c, None) for c in sans[: 8 * CATEGORIES[5][1]]])
    return choix


def _ecrire_index(dossier, lignes):
    with open(os.path.join(dossier, "index.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(COLONNES)
        w.writerows(lignes)


def _ligne(fichier, mid, nom, m):
    return [fichier, mid, nom, m.get("langue", ""), m.get("activites", ""), m.get("passerelles", ""),
            m.get("decisions_reference", ""), m.get("decisions_definition-etendue", ""),
            m.get("decisions_definition-etendue+indice-semantique", ""), m.get("points_expert", ""),
            m.get("tables", ""), m.get("tables_retenues", ""), m.get("csv_source", "")]


def _parcourir(archive, fichiers, voulus):
    """Rend (model_id, nom, json) pour les modèles voulus, fichier par fichier."""
    csv.field_size_limit(2 ** 31 - 1)
    with zipfile.ZipFile(archive) as z:
        noms = sorted(n for n in z.namelist() if n.endswith(".csv") and "/models/" in n)
        if fichiers is not None:
            noms = [n for n in noms if os.path.splitext(os.path.basename(n))[0] in fichiers]
        for nom in noms:
            with z.open(nom) as brut:
                rd = csv.reader(io.TextIOWrapper(brut, encoding="utf-8", newline=""))
                h = next(rd)
                ij, ins, iid, inom = (h.index("Model JSON"), h.index("Namespace"),
                                      h.index("Model ID"), h.index("Name"))
                for r in rd:
                    if len(r) > ij and r[ins] == BPMN2 and r[iid] in voulus:
                        yield r[iid], r[inom], r[ij], os.path.splitext(os.path.basename(nom))[0]


def _nom_fichier(mid, nom):
    propre = "".join(ch if ch.isalnum() else "-" for ch in (nom or "")).strip("-")
    while "--" in propre:
        propre = propre.replace("--", "-")
    return ("%s_%s.bpmn" % (propre[:50].strip("-"), mid[:8])) if propre else mid + ".bpmn"


def selection(archive, resultats, sortie):
    modeles = lire_resultats(resultats)
    # copies au contenu identique : signatures de signatures_sapsam.py, si présentes
    sig = {}
    for chemin in glob.glob(os.path.join(os.path.dirname(os.path.abspath(resultats)), "signatures", "*.csv")):
        with open(chemin, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                sig[r["model_id"]] = r["signature"]
    choix = choisir(modeles, sig)
    voulus = {c[0] for liste in choix.values() for c, _ in liste}
    fichiers = {modeles[mid]["csv_source"] for mid in voulus}
    lus = {}
    for mid, nom, js, src in _parcourir(archive, fichiers, voulus):
        lus[mid] = (nom, convertir_avec_dessin(js)[0])
    langue_cat = {CATEGORIES[1][0]: "FR", CATEGORIES[2][0]: "EN"}
    noms_pris = set()
    lignes = defaultdict(list)
    for cat, n, _ in CATEGORIES:
        quotas = [n // 3 + (1 if k < n % 3 else 0) for k in range(3)]
        pris_tranche = [0, 0, 0]
        for (mid, m), k in choix[cat]:
            if len(lignes[cat]) >= n or mid not in lus:
                continue
            if k is not None and pris_tranche[k] >= quotas[k]:
                continue
            nom, xml = lus[mid]
            cles = {"nom:" + _nom_normalise(nom), "contenu:" + sig.get(mid, mid)}
            if cles & noms_pris or not _langue_confirmee(xml, langue_cat.get(cat)):
                continue
            noms_pris.update(cles)
            if k is not None:
                pris_tranche[k] += 1
            d = os.path.join(sortie, cat)
            os.makedirs(d, exist_ok=True)
            f = _nom_fichier(mid, nom)
            with open(os.path.join(d, f), "w", encoding="utf-8") as fh:
                fh.write(xml)
            lignes[cat].append(_ligne(f, mid, nom, m))
    for cat, ls in lignes.items():
        _ecrire_index(os.path.join(sortie, cat), sorted(ls))
    for cat, n, quoi in CATEGORIES:
        print("%-36s %3d modèles  (%s)" % (cat, len(lignes.get(cat, [])), quoi))


def par_ids(archive, sortie, ids):
    os.makedirs(sortie, exist_ok=True)
    lignes = []
    for mid, nom, js, src in _parcourir(archive, None, set(ids)):
        xml, _ = convertir_avec_dessin(js)
        f = _nom_fichier(mid, nom)
        with open(os.path.join(sortie, f), "w", encoding="utf-8") as fh:
            fh.write(xml)
        lignes.append(_ligne(f, mid, nom, {"csv_source": src}))
        print(f)
    _ecrire_index(sortie, sorted(lignes))
    manquants = set(ids) - {l[1] for l in lignes}
    if manquants:
        print("introuvables ou hors BPMN 2.0 :", " ".join(sorted(manquants)))


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "selection":
        selection(sys.argv[2], sys.argv[3], sys.argv[4])
    elif len(sys.argv) >= 5 and sys.argv[1] == "ids":
        par_ids(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        print(__doc__)
        sys.exit(2)
