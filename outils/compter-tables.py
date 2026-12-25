# -*- coding: utf-8 -*-
"""
Compte les tables de décision écrites par l'extension « logique » sur le
catalogue de patrons et sur le corpus de validation : nombre de modèles,
de tables, de règles, de règles écrites en FEEL et de tables exécutables.

Trois mesures par ensemble : l'extension « logique » seule ; avec la
définition étendue ; avec la définition étendue et l'indice sémantique
(si le modèle de langue est installé). Sur le catalogue, seule la
troisième fait apparaître la table du modèle dont la décision est écrite
dans les conditions des flux : sa tâche n'a que l'indice de position, et
il lui faut un second indice pour être retenue. Rien n'est consigné dans
le registre.

    python -X utf8 outils/compter-tables.py
"""
import glob
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)

from bpmn2dmn import semantique  # noqa: E402
from bpmn2dmn.parseur import parser_bpmn  # noqa: E402
from bpmn2dmn.qualification import VIDE  # noqa: E402
from bpmn2dmn.transformation import transformer  # noqa: E402


def compter(motifs, extensions):
    modeles = tables = regles = feel = executables = 0
    for motif in motifs:
        for fichier in sorted(glob.glob(os.path.join(RACINE, motif))):
            mf = transformer(parser_bpmn(fichier), VIDE, extensions)
            modeles += 1
            for table in mf.logique.values():
                tables += 1
                regles += len(table['regles'])
                feel += table['regles_lues']
                executables += 1 if table['executable'] else 0
    return modeles, tables, regles, feel, executables


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ensembles = (('catalogue de patrons',['catalogue-patterns/*.bpmn']),
                 ('corpus de validation', ['corpus/*.bpmn', 'jeux-test-camunda/*.bpmn']))
    variantes = [('logique seule', ['logique']),
                 ('logique et définition étendue', ['logique', 'definition-etendue'])]
    if semantique.disponible():
        variantes.append(('logique, définition étendue et indice sémantique',
                          ['logique', 'definition-etendue', 'indice-semantique']))
    print('ensemble ; variante ; modèles ; tables ; règles ; règles en FEEL ; tables exécutables')
    for nom, motifs in ensembles:
        for variante, extensions in variantes:
            print('%s ; %s ; %d ; %d ; %d ; %d ; %d'
                  % ((nom, variante) + compter(motifs, extensions)))


if __name__ == '__main__':
    main()
