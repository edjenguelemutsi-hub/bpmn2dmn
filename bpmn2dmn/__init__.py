# -*- coding: utf-8 -*-
"""
bpmn2dmn : transformateur BPMN <-> DMN au niveau des exigences de décision (DRD).

Implémente le cadre formel du mémoire : les métamodèles réduits Mi et Mf,
la transformation T (patrons P1 à P6, P7 en extension), la transformation
inverse T_inv et la sérialisation DMN 1.3 + DMNDI et BPMN 2.0 + BPMNDI.

Chaîne de construction : BPMN.xml -> parseur -> Mi -> transformation -> Mf
-> serialiseur -> DRD.xml -> visualiseur.
"""

__version__ = "1.3.3"
