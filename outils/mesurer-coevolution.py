# -*- coding: utf-8 -*-
"""
Mesure la co-évolution sur le corpus de validation et, si des dossiers sont
donnés, sur des modèles écrits par d'autres.

Trois épreuves :

  1. édition du DRD : la première décision est renommée, une donnée d'entrée
     et une source de connaissance lui sont ajoutées, une décision nouvelle
     qui la requiert est insérée ; la synchronisation reporte ces changements
     sur le processus, puis la transformation rejouée doit redonner le DRD
     modifié ;
  2. règles des tables : dans chaque table à compléter, la première cellule
     de chaque règle est écrite ; la synchronisation reporte les règles en
     conditions FEEL sur les flux, puis la transformation rejouée doit
     relire les mêmes règles ;
  3. analyse d'impact sans modification : le DRD doit être déclaré identique.

Un fichier mis à jour n'est comparé au schéma BPMN 2.0 de l'OMG que si le
fichier d'origine y est conforme. Rien n'est consigné dans le registre.

    python -X utf8 outils/mesurer-coevolution.py
    python -X utf8 outils/mesurer-coevolution.py banc-ouvert/sources/bfr/EN banc-ouvert/sources/miwg
"""
import glob
import io
import os
import re
import sys
from collections import Counter

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)

from lxml import etree  # noqa: E402

from bpmn2dmn import coevolution  # noqa: E402
from bpmn2dmn.parseur import parser_bpmn  # noqa: E402
from bpmn2dmn.qualification import Arbitrages  # noqa: E402
from bpmn2dmn.serialiseur import serialiser_dmn  # noqa: E402
from bpmn2dmn.transformation import transformer  # noqa: E402

XSD_BPMN = etree.XMLSchema(etree.parse(
    os.path.join(RACINE, "build-xsd", "bpmn", "BPMN20.xsd")))


def conforme(texte: str) -> bool:
    try:
        return bool(XSD_BPMN.validate(etree.fromstring(texte.encode("utf-8"))))
    except etree.XMLSyntaxError:
        return False


def arbitrages_de(chemin: str) -> Arbitrages:
    fichier = chemin[:-len(".bpmn")] + ".arbitrages.json"
    return Arbitrages.depuis_json(fichier) if os.path.exists(fichier) else Arbitrages()


def drd_edite(dmn: str, decision_id: str) -> str:
    """Le DRD retouché de l'épreuve 1."""
    balise = re.search(r'<decision id="%s" name="([^"]*)">' % re.escape(decision_id), dmn)
    dmn = dmn.replace(
        balise.group(0),
        '<decision id="%s" name="%s (revue)">'
        '<informationRequirement id="irN"><requiredInput href="#InputData_nouvelle"/>'
        '</informationRequirement>'
        '<authorityRequirement id="arN"><requiredAuthority href="#KnowledgeSource_manuel"/>'
        '</authorityRequirement>' % (decision_id, balise.group(1)), 1)
    return dmn.replace(
        '<dmndi:DMNDI>',
        '<inputData id="InputData_nouvelle" name="Avis du service juridique"/>'
        '<knowledgeSource id="KnowledgeSource_manuel" name="Manuel de procédure"/>'
        '<decision id="Decision_nouvelle" name="Apprécier le risque du dossier">'
        '<informationRequirement id="irZ"><requiredDecision href="#%s"/>'
        '</informationRequirement></decision><dmndi:DMNDI>' % decision_id, 1)


def edition_du_drd(chemins, extensions, avec_arbitrages):
    c = Counter()
    genres = Counter()
    ecarts = []
    for chemin in chemins:
        texte = io.open(chemin, encoding="utf-8").read()
        arb = arbitrages_de(chemin) if avec_arbitrages else Arbitrages()
        c["modèles"] += 1
        try:
            mf = transformer(parser_bpmn(texte, est_texte=True), arb, extensions)
        except Exception:
            c["non lus"] += 1
            continue
        if not mf.decisions:
            c["sans décision"] += 1
            continue
        c["éprouvés"] += 1
        c["décisions"] += len(mf.decisions)
        dmn = serialiser_dmn(mf)
        bpmn2, _, rapport = coevolution.synchroniser(
            texte, drd_edite(dmn, mf.decisions[0].id), arb, extensions)
        c["DRD modifié retrouvé"] += 1 if rapport.coherent else 0
        if not rapport.coherent:
            ecarts.append((os.path.basename(chemin), "; ".join(rapport.ecarts)))
        for changement in rapport.changements:
            if changement.applique and changement.genre != "table":
                genres[changement.genre] += 1
        avant = set(parser_bpmn(texte, est_texte=True).noeuds)
        apres = set(parser_bpmn(bpmn2, est_texte=True).noeuds)
        c["éléments d'origine conservés"] += 1 if avant <= apres else 0
        if conforme(texte):
            c["sources conformes au schéma"] += 1
            c["mis à jour conformes au schéma"] += 1 if conforme(bpmn2) else 0
        identique = coevolution.impact(dmn, texte, arb, extensions)["identique"]
        c["impact sans modification : identique"] += 1 if identique else 0
    return c, genres, ecarts


def regles_des_tables(chemins):
    c = Counter()
    ecarts = []
    for chemin in chemins:
        texte = io.open(chemin, encoding="utf-8").read()
        arb = arbitrages_de(chemin)
        mf = transformer(parser_bpmn(texte, est_texte=True), arb, {"logique"})
        dmn = serialiser_dmn(mf)
        completees = set()
        for did, table in mf.logique.items():
            c["tables"] += 1
            c["règles"] += len(table["regles"])
            if table["executable"]:
                c["tables déjà exécutables"] += 1
                continue
            if not table["entrees"]:
                c["tables sans colonne d'entrée"] += 1
                continue
            for k, regle in enumerate(table["regles"], 1):
                vide = '<inputEntry id="%s_regle%d_e1"><text>-</text></inputEntry>' % (did, k)
                if regle.get("defaut") or vide not in dmn:
                    continue
                dmn = dmn.replace(vide, '<inputEntry id="%s_regle%d_e1"><text>"cas %d"</text>'
                                        '</inputEntry>' % (did, k, k))
                c["règles écrites dans le DRD"] += 1
                completees.add(did)
        c["tables complétées"] += len(completees)
        if not completees:
            continue
        c["modèles éprouvés"] += 1
        bpmn2, arb2, rapport = coevolution.synchroniser(texte, dmn, arb, {"logique"})
        if rapport.coherent and rapport.tables_coherentes:
            c["modèles cohérents, tables comprises"] += 1
        else:
            ecarts.append((os.path.basename(chemin),
                           "; ".join(rapport.ecarts + rapport.ecarts_tables)))
        mi2 = parser_bpmn(bpmn2, est_texte=True)
        c["conditions FEEL sur les flux"] += len(mi2.conditions)
        arb2 = Arbitrages.depuis_json(arb2)
        mf2 = transformer(mi2, arb2, {"logique"})
        for did in completees:
            if did in mf2.logique and mf2.logique[did]["executable"]:
                c["tables relues exécutables"] += 1
        if coevolution.impact(dmn, bpmn2, arb2, {"logique"})["identique"]:
            c["impact après report : identique"] += 1
        if conforme(texte):
            c["sources conformes au schéma"] += 1
            c["mis à jour conformes au schéma"] += 1 if conforme(bpmn2) else 0
    return c, ecarts


def afficher(titre, compteur, genres=None, ecarts=()):
    print(titre)
    for cle, valeur in compteur.items():
        print("  %s ; %d" % (cle, valeur))
    if genres:
        print("  changements appliqués ; %d" % sum(genres.values()))
        for cle, valeur in sorted(genres.items()):
            print("    %s ; %d" % (cle, valeur))
    for nom, detail in ecarts:
        print("  écart ; %s ; %s" % (nom, detail))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    corpus = (sorted(glob.glob(os.path.join(RACINE, "corpus", "*.bpmn")))
              + sorted(glob.glob(os.path.join(RACINE, "jeux-test-camunda", "*.bpmn"))))
    afficher("Corpus de validation, édition du DRD",
             *edition_du_drd(corpus, {"logique"}, True))
    afficher("Corpus de validation, règles des tables", *regles_des_tables(corpus))
    for dossier in sys.argv[1:]:
        tiers = sorted(glob.glob(os.path.join(dossier, "**", "*.bpmn"), recursive=True))
        afficher("%s, édition du DRD (définition étendue)" % dossier,
                 *edition_du_drd(tiers, {"definition-etendue", "logique"}, False))


if __name__ == "__main__":
    main()
