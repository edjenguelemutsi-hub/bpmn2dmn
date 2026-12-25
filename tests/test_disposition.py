# -*- coding: utf-8 -*-
"""
Tests de la disposition du DRD (bpmn2dmn/disposition.py et
serialiseur.positionner) : aucun défaut de lecture sur les modèles fournis,
dessin de FIMEX inchangé, résultat déterministe, information toujours
montante, robustesse sur une longue chaîne de décisions.
"""
import glob
import hashlib
import os
import re
import sys
import unittest

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, RACINE)

from bpmn2dmn import disposition
from bpmn2dmn.metamodeles import BKM, DECISION, INPUT_DATA, KNOWLEDGE_SOURCE
from bpmn2dmn.parseur import parser_bpmn
from bpmn2dmn.qualification import Arbitrages
from bpmn2dmn.serialiseur import _positionner_v130, positionner, serialiser_dmn
from bpmn2dmn.transformation import transformer

EXTENSIONS = frozenset({"definition-etendue", "conditions-passerelle",
                        "roles-gouvernants", "logique"})

# Empreinte du bloc DMNDI de FIMEX (sans arbitrage, avec les arbitrages de
# l'expert, avec les extensions) : c'est le dessin publié dans les figures
# et il ne doit pas changer.
DESSIN_FIMEX = {
    "sans": "4e1b1ebdc31cf509fc5f168d46d8dcce75334a5a5dcc00a8b82f34c3f8e35002",
    "arb": "51d0789ac9ec5237dce41aec826bba71a524db8b3b5135655098784ba7cba55d",
    "ext": "51d0789ac9ec5237dce41aec826bba71a524db8b3b5135655098784ba7cba55d",
}


def _modeles():
    motifs = ("corpus/*.bpmn", "jeux-test-camunda/*.bpmn", "catalogue-patterns/*.bpmn")
    return sorted(f for m in motifs for f in glob.glob(os.path.join(RACINE, m)))


def _variantes(chemin):
    arb = os.path.splitext(chemin)[0] + ".arbitrages.json"
    arb = Arbitrages.depuis_json(arb) if os.path.exists(arb) else None
    yield "sans", Arbitrages(), frozenset()
    if arb is not None:
        yield "arb", arb, frozenset()
    yield "ext", arb or Arbitrages(), EXTENSIONS


def _dessin(mf) -> str:
    dmn = serialiser_dmn(mf)
    bloc = re.search(r"<dmndi:DMNDI>.*</dmndi:DMNDI>", dmn, re.S).group(0)
    return hashlib.sha256(bloc.encode("utf-8")).hexdigest()


class TestDisposition(unittest.TestCase):

    def test_aucun_defaut_de_lecture_sans_extension(self):
        """Sur les modèles fournis, sans extension (avec ou sans les
        arbitrages de l'expert) : aucun croisement, aucun tracé superposé,
        aucun symbole traversé, aucun chevauchement."""
        for chemin in _modeles():
            for nom, arb, ext in _variantes(chemin):
                if ext:
                    continue
                mf = transformer(parser_bpmn(chemin), arb, ext)
                d = disposition.defauts(*positionner(mf))
                self.assertEqual(disposition.note(d)[0], 0,
                                 "%s (%s) : %s" % (os.path.basename(chemin), nom, d))

    def test_jamais_pire_que_la_disposition_precedente(self):
        for chemin in _modeles():
            for nom, arb, ext in _variantes(chemin):
                mf = transformer(parser_bpmn(chemin), arb, ext)
                avant = disposition.note(disposition.defauts(*_positionner_v130(mf)))
                apres = disposition.note(disposition.defauts(*positionner(mf)))
                self.assertLessEqual(apres, avant,
                                     "%s (%s)" % (os.path.basename(chemin), nom))

    def test_dessin_de_fimex_inchange(self):
        """Une disposition déjà sans défaut est gardée telle quelle : le
        DRD de FIMEX garde exactement le dessin des figures publiées."""
        chemin = os.path.join(RACINE, "corpus", "fimex.bpmn")
        for nom, arb, ext in _variantes(chemin):
            mf = transformer(parser_bpmn(chemin), arb, ext)
            self.assertEqual(positionner(mf), _positionner_v130(mf), nom)
            self.assertEqual(_dessin(mf), DESSIN_FIMEX[nom], nom)

    def test_deterministe(self):
        for chemin in _modeles():
            mf = transformer(parser_bpmn(chemin))
            self.assertEqual(serialiser_dmn(mf),
                             serialiser_dmn(transformer(parser_bpmn(chemin))))

    def test_information_montante(self):
        """Une donnée d'entrée est toujours sous la décision qu'elle
        alimente, une décision requise sous la décision qui la requiert."""
        for chemin in _modeles():
            for nom, arb, ext in _variantes(chemin):
                mf = transformer(parser_bpmn(chemin), arb, ext)
                pos, _ = positionner(mf)
                for u, v in mf.arcs:
                    if mf.noeuds[u].type in (INPUT_DATA, DECISION):
                        self.assertLess(pos[v][1], pos[u][1],
                                        "%s (%s) : %s -> %s"
                                        % (os.path.basename(chemin), nom, u, v))

    def test_symboles_adosses(self):
        """Un BKM ou une source qui ne sert qu'une décision est posé sur
        son flanc, à la hauteur de la décision, relié par un trait droit."""
        chemin = os.path.join(RACINE, "corpus", "marche-public.bpmn")
        mf = transformer(parser_bpmn(chemin))
        pos, routes = positionner(mf)
        for u, v in mf.arcs:
            if mf.noeuds[u].type in (BKM, KNOWLEDGE_SOURCE):
                pu, pv = pos[u], pos[v]
                self.assertAlmostEqual(pu[1] + pu[3] / 2, pv[1] + pv[3] / 2, delta=1)
                self.assertEqual(len(routes[(u, v)]), 2)

    def test_fimex_modifie(self):
        """FIMEX modifié comme dans Camunda Modeler (une nouvelle décision
        qui alimente « Statuer sur la conformité du dossier », une nouvelle
        donnée lue par cette décision) : le DRD suit la modification, sa
        disposition est sans défaut, l'analyse d'impact signale les ajouts
        et la synchronisation d'un DRD retouché reste cohérente."""
        from bpmn2dmn import coevolution
        chemin = os.path.join(RACINE, "corpus", "fimex.bpmn")
        arb = Arbitrages.depuis_json(os.path.join(RACINE, "corpus", "fimex.arbitrages.json"))
        with open(chemin, encoding="utf-8") as f:
            texte = f.read()
        dmn_avant = serialiser_dmn(transformer(parser_bpmn(texte, est_texte=True), arb))

        def remplacer(t, a, b):
            self.assertEqual(t.count(a), 1, a)
            return t.replace(a, b)
        t = remplacer(texte, '<bpmn:sequenceFlow id="f3"     sourceRef="T2"  targetRef="T3"/>',
                      '<bpmn:sequenceFlow id="f3" sourceRef="T2" targetRef="T13"/>'
                      '<bpmn:sequenceFlow id="f3b" sourceRef="T13" targetRef="T3"/>')
        t = remplacer(t, '<bpmn:userTask id="T3" name="Vérifier la conformité documentaire">',
                      '<bpmn:businessRuleTask id="T13" name="Évaluer le risque du dossier">'
                      '<bpmn:incoming>f3</bpmn:incoming><bpmn:outgoing>f3b</bpmn:outgoing>'
                      '<bpmn:property id="Prop_T13" name="__targetRef_placeholder"/>'
                      '<bpmn:dataInputAssociation id="dia_r"><bpmn:sourceRef>do_dossier'
                      '</bpmn:sourceRef><bpmn:targetRef>Prop_T13</bpmn:targetRef>'
                      '</bpmn:dataInputAssociation><bpmn:dataOutputAssociation id="doa_r">'
                      '<bpmn:targetRef>do_risque</bpmn:targetRef></bpmn:dataOutputAssociation>'
                      '</bpmn:businessRuleTask>'
                      '<bpmn:userTask id="T3" name="Vérifier la conformité documentaire">')
        t = remplacer(t, '<bpmn:dataInputAssociation id="dia2">',
                      '<bpmn:dataInputAssociation id="dia_risque"><bpmn:sourceRef>do_risque'
                      '</bpmn:sourceRef><bpmn:targetRef>Prop_T3</bpmn:targetRef>'
                      '</bpmn:dataInputAssociation><bpmn:dataInputAssociation id="dia_avis">'
                      '<bpmn:sourceRef>do_avis</bpmn:sourceRef><bpmn:targetRef>Prop_T3'
                      '</bpmn:targetRef></bpmn:dataInputAssociation>'
                      '<bpmn:dataInputAssociation id="dia2">')
        t = remplacer(t, '<bpmn:dataStoreReference  id="ds_agents"',
                      '<bpmn:dataObjectReference id="do_risque" name="Niveau de risque" '
                      'dataObjectRef="DO_dossier"/><bpmn:dataObjectReference id="do_avis" '
                      'name="Avis du service des contrôles" dataObjectRef="DO_dossier"/>'
                      '<bpmn:dataStoreReference  id="ds_agents"')

        mf = transformer(parser_bpmn(t, est_texte=True), arb)
        self.assertIn("Évaluer le risque du dossier", [n.nom for n in mf.decisions])
        self.assertIn("Avis du service des contrôles", [n.nom for n in mf.inputs])
        d = disposition.defauts(*positionner(mf))
        self.assertEqual(disposition.note(d)[0], 0, d)

        r = coevolution.impact(dmn_avant, t, arb)
        self.assertFalse(r["identique"])
        self.assertEqual(sorted(x["nom"] for x in r["sommets_nouveaux"]),
                         ["Avis du service des contrôles", "Évaluer le risque du dossier"])
        self.assertIn(("Évaluer le risque du dossier", "Statuer sur la conformité du dossier"),
                      [(x["de"], x["vers"]) for x in r["exigences_nouvelles"]])

        dmn = serialiser_dmn(mf).replace('name="Évaluer le risque du dossier"',
                                         'name="Évaluer le niveau de risque"')
        bpmn2, _, rapport = coevolution.synchroniser(t, dmn, arb)
        self.assertTrue(rapport.coherent, rapport.ecarts)
        self.assertIn('name="Évaluer le niveau de risque"', bpmn2)

    def test_longue_chaine(self):
        """Chaîne de 300 décisions liées : disposition calculée, sans défaut."""
        corps = ['<bpmn:startEvent id="s"/>']
        prec = "s"
        for i in range(300):
            corps.append('<bpmn:businessRuleTask id="t%d" name="Décider %d">'
                         '<bpmn:dataInputAssociation><bpmn:sourceRef>o%d</bpmn:sourceRef>'
                         '</bpmn:dataInputAssociation>'
                         '<bpmn:dataOutputAssociation><bpmn:targetRef>o%d</bpmn:targetRef>'
                         '</bpmn:dataOutputAssociation></bpmn:businessRuleTask>'
                         % (i, i, i, i + 1))
            corps.append('<bpmn:dataObjectReference id="o%d" name="Objet %d"/>' % (i, i))
            corps.append('<bpmn:sequenceFlow id="f%d" sourceRef="%s" targetRef="t%d"/>'
                         % (i, prec, i))
            prec = "t%d" % i
        corps.append('<bpmn:dataObjectReference id="o300" name="Objet 300"/>')
        xml = ('<?xml version="1.0" encoding="UTF-8"?>'
               '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" '
               'id="d" targetNamespace="http://essai"><bpmn:process id="p">%s'
               '</bpmn:process></bpmn:definitions>' % "".join(corps))
        mf = transformer(parser_bpmn(xml, est_texte=True))
        self.assertGreaterEqual(len(mf.decisions), 300)
        d = disposition.defauts(*positionner(mf))
        self.assertEqual(disposition.note(d)[0], 0, d)


if __name__ == "__main__":
    unittest.main()
