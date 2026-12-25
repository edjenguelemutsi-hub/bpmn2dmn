# -*- coding: utf-8 -*-
"""
Banc d'essai SAP-SAM : la version 1.3.1 de bpmn2dmn sur les modèles BPMN 2.0
de SAP Signavio Academic Models (Zenodo 7012043, version 0.5.1).

Même protocole que outils/banc-ouvert.py de l'application : lecture,
variantes « référence », « definition-etendue » et
« definition-etendue + indice-semantique », invariants, relecture du DMN,
aller-retour, déterminisme, durées et grandeurs du registre. Les modèles
sont lus dans l'archive, convertis en BPMN 2.0 XML en mémoire
(signavio_bpmn.py) ; aucun fichier n'est écrit par modèle.

    python -I banc_sapsam.py ARCHIVE.zip APPLICATION SORTIE [--processus N] [--limite-fichiers K]

Une ligne par modèle et par variante dans SORTIE/resultats/<fichier>.csv ;
un fichier déjà traité est sauté (reprise possible).
"""
import argparse
import csv
import io
import os
import re
import sys
import time
import zipfile
from collections import OrderedDict
from multiprocessing import Pool

BPMN2 = "http://b3mn.org/stencilset/bpmn2.0#"

MOTS = {
    "EN": "the and of to for check send receive order customer request create review approve invoice "
          "with is get process notify prepare payment update",
    "DE": "der die das und für mit von zu prüfen senden erstellen auftrag kunde bestellung rechnung "
          "anfrage bearbeiten ist ein eine an versenden genehmigen",
    "FR": "le la les des du de et pour avec un une envoyer vérifier commande client demande facture "
          "créer valider traiter recevoir au aux",
    "NL": "de het een en van voor met naar controleren versturen aanvraag klant bestelling factuur "
          "maken ontvangen goedkeuren",
    "ES": "el la los las de del y para con enviar verificar pedido cliente solicitud factura crear "
          "recibir aprobar revisar",
    "PT": "o a os as de do da e para com enviar verificar pedido cliente solicitação fatura criar "
          "receber aprovar",
    "IT": "il lo la i gli le di del della e per con inviare verificare ordine cliente richiesta "
          "fattura creare ricevere approvare",
}
MOTS = {k: set(v.split()) for k, v in MOTS.items()}


def langue(libelles):
    mots = re.findall(r"[a-zäöüßàâçéèêëîïôûùœáíóúñ]+", " ".join(libelles).lower())
    if not mots:
        return "?"
    score = {k: sum(1 for m in mots if m in v) for k, v in MOTS.items()}
    meilleur = max(score, key=score.get)
    return meilleur if score[meilleur] > 0 else "autre"


COLONNES_EN_PLUS = ["fichier_csv", "model_id", "langue", "variante", "lu", "erreur",
                    "conv_activites", "conv_taches_typees", "conv_flux", "conv_associations_donnees",
                    "conv_conditions", "determinisme", "activites_generiques_corroborees",
                    "activites_semantique", "taches_table_remplie", "table_retenue"]


def _initialiser(application):
    sys.path.insert(0, application)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _traiter_fichier(tache):
    archive, nom, sortie, application = tache
    _initialiser(application)
    from signavio_bpmn import convertir, ModeleIgnore
    from bpmn2dmn import semantique
    from bpmn2dmn.inverse import inverser
    from bpmn2dmn.metriques import NOMS_COLONNES, mesurer
    from bpmn2dmn.parseur import ErreurParseur, parser_bpmn
    from bpmn2dmn.qualification import Arbitrages
    from bpmn2dmn.serialiseur import serialiser_dmn
    from bpmn2dmn.transformation import transformer
    from bpmn2dmn.validation import equivalents

    ind = semantique.instance()
    colonnes = COLONNES_EN_PLUS + [c for c in NOMS_COLONNES if c not in COLONNES_EN_PLUS]
    base = os.path.splitext(os.path.basename(nom))[0]
    cible = os.path.join(sortie, "resultats", base + ".csv")
    if os.path.exists(cible):
        return nom, "deja"
    temp = cible + ".tmp"
    csv.field_size_limit(2 ** 31 - 1)
    t_debut = time.time()
    n_bpmn = 0
    with zipfile.ZipFile(archive) as z, z.open(nom) as brut, \
            open(temp, "w", newline="", encoding="utf-8") as f_out:
        w = csv.DictWriter(f_out, fieldnames=colonnes, extrasaction="ignore")
        w.writeheader()
        lecteur = csv.reader(io.TextIOWrapper(brut, encoding="utf-8", newline=""))
        entete = next(lecteur)
        i_json, i_ns, i_id = entete.index("Model JSON"), entete.index("Namespace"), entete.index("Model ID")
        for r in lecteur:
            if len(r) <= max(i_json, i_ns) or r[i_ns] != BPMN2:
                continue
            n_bpmn += 1
            ctx = {"fichier_csv": base, "model_id": r[i_id]}
            try:
                xml, st = convertir(r[i_json])
                mi = parser_bpmn(xml, est_texte=True)
            except (ModeleIgnore, ErreurParseur, ValueError) as e:
                ligne = dict(ctx, variante="reference", lu=0, erreur=str(e)[:100])
                w.writerow(ligne)
                continue
            except Exception as e:      # robustesse : tout échec est consigné
                ligne = dict(ctx, variante="reference", lu=0, erreur=("exception " + repr(e))[:100])
                w.writerow(ligne)
                continue
            noms = [a.nom for a in mi.activites.values()]
            ctx["langue"] = langue(noms)
            ids_table = st.pop("ids_table", [])
            for k, v in st.items():
                ctx["conv_" + k] = v
            ctx["taches_table_remplie"] = len(ids_table)
            variantes = [("reference", frozenset()),
                         ("definition-etendue", frozenset({"definition-etendue"})),
                         ("definition-etendue+indice-semantique",
                          frozenset({"definition-etendue", "indice-semantique"}))]
            for nom_v, ext in variantes:
                try:
                    t2 = time.perf_counter()
                    mf = transformer(mi, Arbitrages(), ext)
                    t3 = time.perf_counter()
                    dmn = serialiser_dmn(mf)
                    t4 = time.perf_counter()
                    aller_retour = None
                    if mf.decisions:
                        try:
                            bpmn2, arb = inverser(mf)
                            mf2 = transformer(parser_bpmn(bpmn2, est_texte=True), Arbitrages.depuis_json(arb))
                            aller_retour = equivalents(mf, mf2)[0]
                        except Exception:
                            aller_retour = False
                    ligne = mesurer(mi, mf, reference=None, dmn=dmn, aller_retour=aller_retour,
                                    durees={"analyse": 0.0, "transformation": (t3 - t2) * 1000,
                                            "serialisation": (t4 - t3) * 1000,
                                            "totale": (t4 - t2) * 1000})
                    ligne.update(ctx)
                    ligne["variante"] = nom_v
                    ligne["lu"] = 1
                    ligne["erreur"] = ""
                    mf_bis = transformer(mi, Arbitrages(), ext)
                    ligne["determinisme"] = 1 if equivalents(mf, mf_bis)[0] and serialiser_dmn(mf_bis) == dmn else 0
                    ligne["table_retenue"] = sum(1 for x in ids_table if x in mf.delta)
                    ligne["activites_generiques_corroborees"] = sum(
                        1 for p in mf.a_confirmer if p.categorie == "hors-definition")
                    if "indice-semantique" in ext and noms:
                        ligne["activites_semantique"] = sum(1 for s in ind.scores(noms) if s >= ind.seuil)
                except Exception as e:
                    ligne = dict(ctx, variante=nom_v, lu=1, erreur=("exception transformation " + repr(e))[:100])
                w.writerow(ligne)
    os.replace(temp, cible)
    return nom, "%d modèles BPMN en %.0f s" % (n_bpmn, time.time() - t_debut)


def principal():
    p = argparse.ArgumentParser()
    p.add_argument("archive")
    p.add_argument("application")
    p.add_argument("sortie")
    p.add_argument("--processus", type=int, default=10)
    p.add_argument("--limite-fichiers", type=int, default=0)
    a = p.parse_args()
    os.makedirs(os.path.join(a.sortie, "resultats"), exist_ok=True)
    with zipfile.ZipFile(a.archive) as z:
        noms = sorted(n for n in z.namelist() if n.endswith(".csv") and "/models/" in n)
    if a.limite_fichiers:
        noms = noms[:a.limite_fichiers]
    taches = [(a.archive, n, a.sortie, a.application) for n in noms]
    debut = time.time()
    with open(os.path.join(a.sortie, "journal.txt"), "a", encoding="utf-8") as j:
        j.write("début %s, %d fichiers\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), len(noms)))
        with Pool(a.processus) as pool:
            for k, (nom, etat) in enumerate(pool.imap_unordered(_traiter_fichier, taches), 1):
                ligne = "%d/%d %s : %s (%.0f s écoulées)" % (k, len(noms), nom, etat, time.time() - debut)
                print(ligne, flush=True)
                j.write(ligne + "\n")
                j.flush()
        j.write("fin %s\n" % time.strftime("%Y-%m-%d %H:%M:%S"))


if __name__ == "__main__":
    principal()
