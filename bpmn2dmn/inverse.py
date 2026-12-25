# -*- coding: utf-8 -*-
"""
Transformation inverse T_inv : DMN (DRD) -> BPMN 2.0, le chemin retour.

Un DRD ne contient pas toute l'information d'un processus (ordre
d'exécution, branches et ressources ont été abstraits par T). T_inv
reconstruit donc un squelette de processus canonique : chaque décision
devient une tâche
utilisateur suivie d'une passerelle exclusive (l'indice de position de kappa
est garanti par construction), les tâches sont ordonnées topologiquement
selon les IR décision -> décision, chaque IR d1 -> d2 devient un objet de
données écrit par d1 et lu par d2 (retrouvé par P4 raffiné, exclu par P2
raffiné), chaque donnée d'entrée un objet lu (P2), chaque source ou BKM une
annotation associée (P6). Un fichier d'arbitrages accompagne le BPMN pour
fixer les verdicts gamma et les noms.

Domaine de validité de l'aller-retour. T, rejouée sur le squelette avec ce
fichier d'arbitrages, redonne le DRD de départ, T(T_inv(Mf)) = Mf, lorsque
Mf est un DRD produit par T : toutes ses exigences arrivent sur une
décision, et aucune donnée, source ou modèle de connaissance n'y est
isolé. T_inv est donc un inverse à droite de T sur son image, et non un
inverse. Hors de ce domaine, le squelette ne restitue pas tout : une
exigence qui n'arrive pas sur une décision (entre deux BKM, entre deux
sources, d'une décision vers une source) et un nœud sans exigence vers une
décision n'ont pas d'image dans un processus, T ne créant un nœud que
relié à une décision. `inverser` ne contrôle pas ce domaine et ne lève
aucune erreur : c'est l'appelant (`cli.py inverser`, l'application web,
les tests) qui rejoue T et compare les deux DRD par
`validation.equivalents`, laquelle énumère les sommets et les exigences
perdus ; la commande affiche alors l'écart et retourne le code 1.

La fonction `inverser` enchaîne les étapes ; `_Squelette` porte l'état du
document en construction (éléments MODEL, éléments DI, positions).
"""
from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple
from xml.sax.saxutils import quoteattr, escape

from .metamodeles import (BKM, DECISION, INPUT_DATA, KNOWLEDGE_SOURCE,
                          Mf, NoeudMf)
from .parseur import _local
from .serialiseur import texte_xml

# Disposition du squelette. Les objets lus par une tâche sont posés juste
# au-dessus d'elle, reliés par de courtes associations presque verticales ;
# l'objet résultat d'une décision est posé plus haut, entre sa tâche et la
# tâche suivante, et ses deux associations (écriture, lecture) dessinent un
# chevron symétrique. Les annotations sont juste sous leur tâche, les fins
# d'arrêt sous les passerelles. Chaque association est un segment droit
# avec un point d'ancrage propre sur le bord de la tâche : deux
# associations ne partagent jamais de tracé.
X0, Y_TACHES, Y_FIN = 60, 230, 380
LT, HT = 140, 80           # tâche
H_DON = 50                 # objet de données
Y_ENTREES = Y_TACHES - 50 - H_DON       # objets lus
Y_RESULTATS = Y_TACHES - 100 - H_DON    # objets résultats
Y_ANNOT_HAUT = Y_TACHES + HT + 55       # annotations, rangée proche
Y_ANNOT_BAS = Y_FIN + 90                # annotations, rangée de repli
L_ANNOT, H_ANNOT = 180, 44  # annotation
PAS_DON = 110              # entre deux objets de données
PAS_ANNOT = 200            # entre deux annotations
ECART = 115                # entre une passerelle et la tâche suivante
L_VERDICT = 100            # largeur du libellé d'une passerelle
L_LIB, H_LIGNE, C_CAR = 100, 14, 7.2   # libellés : largeur, interligne,
                                       # largeur moyenne d'un caractère

Rect = Tuple[float, float, float, float]


def _hauteur_libelle(texte: str, largeur: float = L_LIB) -> float:
    """Hauteur d'un libellé externe une fois coupé aux espaces dans la
    largeur donnée (estimation sur la police par défaut des visionneuses)."""
    par_ligne = max(1, int(largeur / C_CAR))
    lignes, courante = 1, 0
    for mot in texte.split():
        n = len(mot)
        if courante and courante + 1 + n > par_ligne:
            lignes += 1 + (n - 1) // par_ligne
            courante = n % par_ligne or par_ligne
        else:
            courante += (1 if courante else 0) + n
    return lignes * H_LIGNE + 4


def _ancrages(souhaits: List[float], gauche: float, droite: float,
              ecart: float = 18) -> List[float]:
    """Points d'ancrage sur un bord [gauche, droite] : chaque souhait est
    ramené dans le bord, puis les points sont écartés d'au moins `ecart`
    en gardant l'ordre (souhaits supposés triés). Des segments droits
    menés vers des ancrages rangés dans le même ordre que leurs extrémités
    ne se croisent pas."""
    n = len(souhaits)
    if not n:
        return []
    ecart = min(ecart, (droite - gauche) / max(1, n - 1)) if n > 1 else ecart
    pts = [min(max(s, gauche), droite) for s in souhaits]
    for i in range(1, n):
        pts[i] = max(pts[i], pts[i - 1] + ecart)
    if pts[-1] > droite:
        pts[-1] = droite
        for i in range(n - 2, -1, -1):
            pts[i] = min(pts[i], pts[i + 1] - ecart)
    return pts


class ErreurDMN(Exception):
    """Fichier DMN illisible ou sans décision."""


def parser_dmn(chemin_ou_texte: str, est_texte: bool = False,
               exiger_decision: bool = True) -> Mf:
    """Lit un fichier (ou une chaîne) DMN, versions 1.1 à 1.5, et construit
    Mf. Un DRD sans décision est refusé, sauf demande contraire (relecture
    d'un DRD que T a produit vide)."""
    try:
        if est_texte:
            racine = ET.parse(io.StringIO(chemin_ou_texte)).getroot()
        else:
            racine = ET.parse(chemin_ou_texte).getroot()
    except ET.ParseError as e:
        raise ErreurDMN("XML mal formé : %s" % e) from e
    if _local(racine.tag) != "definitions":
        raise ErreurDMN("La racine n'est pas <definitions> (DMN attendu).")

    mf = Mf(nom=racine.get("name") or racine.get("id") or "DRD")
    correspondance = {"decision": DECISION, "inputData": INPUT_DATA,
                      "knowledgeSource": KNOWLEDGE_SOURCE,
                      "businessKnowledgeModel": BKM}

    # les nœuds, avec leur trace (élément BPMN d'origine, patron) quand le
    # fichier vient de l'outil, et leur table de décision s'il y en a une
    for elem in racine:
        t = _local(elem.tag)
        if t in correspondance:
            nid = elem.get("id") or ("n%d" % (len(mf.noeuds) + 1))
            n = NoeudMf(id=nid, type=correspondance[t], nom=elem.get("name") or nid)
            trace = _lire_trace(elem)
            if trace is not None:
                n.origine = trace.get("source", "")
                n.pattern = trace.get("pattern", "")
                if trace.get("motif"):
                    mf.motifs_corroboration[nid] = trace["motif"]
            mf.noeuds[nid] = n
            if t == "decision":
                table = _lire_table(elem)
                if table is not None:
                    mf.logique[nid] = table

    if exiger_decision and not mf.decisions:
        raise ErreurDMN("Aucune décision dans le fichier DMN.")

    # les exigences (href="#id")
    def cible_href(e: ET.Element) -> Optional[str]:
        for enfant in e:
            h = enfant.get("href") or ""
            if h.startswith("#"):
                return h[1:]
        return None

    for elem in racine:
        t = _local(elem.tag)
        if t not in correspondance:
            continue
        vid = elem.get("id")
        for req in elem:
            rt = _local(req.tag)
            if rt in ("informationRequirement", "knowledgeRequirement",
                      "authorityRequirement"):
                u = cible_href(req)
                if u and u in mf.noeuds and vid in mf.noeuds:
                    arc = (u, vid)
                    if arc not in mf.arcs:
                        mf.arcs.append(arc)
                        trace = _lire_trace(req)
                        if trace is not None and trace.get("pattern"):
                            mf.arcs_origine[arc] = trace["pattern"]
    return mf


def _lire_trace(elem: ET.Element) -> Optional[Dict[str, str]]:
    """L'élément bpmn2dmn:trace d'un extensionElements, s'il existe."""
    for enfant in elem:
        if _local(enfant.tag) == "extensionElements":
            for x in enfant:
                if _local(x.tag) == "trace":
                    return dict(x.attrib)
    return None


def _texte(elem: Optional[ET.Element]) -> str:
    if elem is None:
        return ""
    for enfant in elem:
        if _local(enfant.tag) == "text":
            return (enfant.text or "").strip()
    return (elem.text or "").strip()


def _lire_table(decision: ET.Element) -> Optional[Dict]:
    """La table de décision d'un élément <decision>, dans la forme que
    l'extension « logique » produit (entrées, règles, politique), pour la
    co-évolution : les règles modifiées dans le DMN sont reportées sur les
    conditions des flux du processus."""
    table = None
    for enfant in decision:
        if _local(enfant.tag) == "decisionTable":
            table = enfant
            break
    if table is None:
        return None
    entrees: List[Dict] = []
    for inp in table:
        if _local(inp.tag) != "input":
            continue
        expr = None
        for x in inp:
            if _local(x.tag) == "inputExpression":
                expr = x
        variable = _texte(expr) or (inp.get("label") or "")
        entrees.append({"variable": variable, "libelle": inp.get("label") or variable,
                        "type": (expr.get("typeRef") if expr is not None else None) or "string",
                        "source": "dmn", "noeud": None})
    sortie_label = ""
    for out in table:
        if _local(out.tag) == "output":
            sortie_label = out.get("label") or out.get("name") or ""
            break
    regles: List[Dict] = []
    for regle in table:
        if _local(regle.tag) != "rule":
            continue
        cellules: Dict[str, str] = {}
        k = 0
        sortie = ""
        description = ""
        for x in regle:
            lt = _local(x.tag)
            if lt == "inputEntry":
                if k < len(entrees):
                    cellules[entrees[k]["variable"]] = _texte(x) or "-"
                k += 1
            elif lt == "outputEntry":
                sortie = _texte(x).strip()
                if len(sortie) >= 2 and sortie[0] == sortie[-1] == '"':
                    sortie = sortie[1:-1]
            elif lt == "description":
                description = (x.text or "").strip()
        lue = any(v.strip() not in ("", "-") for v in cellules.values())
        regles.append({"branche": sortie, "cible": "", "flux": "", "cellules": cellules,
                       "condition": description, "lue": lue,
                       "defaut": description == "flux par défaut"})
    return {"passerelle": sortie_label, "passerelle_id": "",
            "politique": table.get("hitPolicy") or "UNIQUE",
            "entrees": entrees, "regles": regles,
            "regles_lues": sum(1 for r in regles if r["lue"]),
            "executable": bool(regles) and all(r["lue"] or r["defaut"] for r in regles),
            "branches": [{"sortie": r["branche"], "condition": r["condition"]}
                         for r in regles]}


def _tri_topologique(mf: Mf) -> List[str]:
    """Ordre topologique des décisions selon les IR décision -> décision
    (les décisions requises d'abord), stable par ordre du document."""
    dec = [n.id for n in mf.decisions]
    rang = {d: i for i, d in enumerate(dec)}
    requises: Dict[str, List[str]] = {d: [] for d in dec}
    for u, v in mf.arcs:
        if u in requises and v in requises:
            requises[v].append(u)
    resultat: List[str] = []
    etat: Dict[str, int] = {}       # 1 : en cours, 2 : classée

    def par_rang(d):
        return iter(sorted(requises[d], key=lambda x: rang[x]))

    # parcours en profondeur, pile explicite : une chaîne de plusieurs
    # milliers de décisions dépasserait la pile d'appels. Une requise en
    # cours de visite (cycle : DRD invalide signalé ailleurs) est ignorée.
    for depart in dec:
        if depart in etat:
            continue
        etat[depart] = 1
        pile = [(depart, par_rang(depart))]
        while pile:
            d, restantes = pile[-1]
            for r in restantes:
                if r not in etat:
                    etat[r] = 1
                    pile.append((r, par_rang(r)))
                    break
            else:
                etat[d] = 2
                resultat.append(d)
                pile.pop()
    return resultat


def inverser(mf: Mf, nom_processus: str = "") -> Tuple[str, Dict]:
    """Mf -> (document BPMN 2.0 + BPMNDI, arbitrages d'aller-retour).
    L'aller-retour T(T_inv(Mf)) = Mf vaut, avec ces arbitrages, pour un Mf
    produit par T ; la fonction ne le vérifie pas elle-même."""
    squelette = _Squelette(mf, nom_processus)
    squelette.poser_chaine_principale()      # début -> [tâche -> passerelle]* -> fins
    squelette.poser_donnees_entree()         # P2 : objets lus
    squelette.poser_objets_resultat()        # P4 : IR décision -> décision
    squelette.poser_annotations()            # P6 : sources et BKM
    corps = squelette.injecter_associations_donnees()
    corps = squelette.ajouter_flux_sequence(corps)
    return squelette.assembler(corps, squelette.formes_di()), squelette.arbitrages


def _arete_di(eid: str, points: List[Tuple[float, float]],
              libelle: Optional[Rect] = None) -> str:
    """Élément BPMNEdge d'une arête, par ses points de passage, avec la
    position de son libellé si elle est imposée."""
    wp = "".join('<di:waypoint x="%d" y="%d"/>' % (round(a), round(b))
                 for a, b in points)
    if libelle:
        wp += ('<bpmndi:BPMNLabel><dc:Bounds x="%d" y="%d" width="%d" '
               'height="%d"/></bpmndi:BPMNLabel>'
               % tuple(round(v) for v in libelle))
    return ('      <bpmndi:BPMNEdge id="die_%s" bpmnElement="%s">%s'
            '</bpmndi:BPMNEdge>' % (eid, eid, wp))


class _Squelette:
    """Le squelette de processus en construction et ses étapes."""

    def __init__(self, mf: Mf, nom_processus: str):
        self.mf = mf
        self.ordre = _tri_topologique(mf)
        self.nom = texte_xml(nom_processus or (mf.nom or "Processus reconstruit"))
        self.noms = {n.id: texte_xml(n.nom) for n in mf.noeuds.values()}
        self.arbitrages: Dict[str, Dict] = {"annotations": {}, "renommages": {},
                                            "ressources": {}, "candidats": {},
                                            "noms": {}}
        self.pris: Dict[str, int] = {}             # identifiants déjà attribués
        self.M: List[str] = []                     # éléments MODEL
        self.DI: List[str] = []                    # éléments DI (arêtes)
        self.flux: List[Tuple[str, str, str, str]] = []   # (id, source, cible, nom)
        self.n_flux = 0
        self.pos: Dict[str, Rect] = {}
        self.libelles: Dict[str, str] = {}         # objet de données -> nom
        self.taches: Dict[str, str] = {}           # décision -> id de tâche
        self.passerelles: Dict[str, str] = {}      # décision -> id de passerelle
        self.assoc_data: List[Tuple[str, str, str]] = []   # (genre, donnée, tâche)
        self.assoc_annot: List[Tuple[str, str, str]] = []  # (id, annotation, tâche)
        self._planifier()

    # ------------------------------------------------------------------
    # services
    # ------------------------------------------------------------------
    def id_sur(self, prefixe: str, brut: str) -> str:
        """Identifiant XML unique même après nettoyage (« d.1 » et « d-1 »
        se réduisent tous deux à « d_1 » : on suffixe alors un compteur)."""
        base = prefixe + re.sub(r"[^A-Za-z0-9_]", "_", brut)
        n = self.pris.get(base, 0)
        self.pris[base] = n + 1
        return base if n == 0 else "%s_%d" % (base, n + 1)

    def flecher(self, s: str, t: str, nomf: str = "") -> str:
        """Déclare un flux de séquence s -> t et retourne son identifiant."""
        self.n_flux += 1
        fid = "f%d" % self.n_flux
        self.flux.append((fid, s, t, nomf))
        return fid

    def _planifier(self) -> None:
        """Abscisses de toutes les formes, calculées avant de les poser.
        On parcourt les décisions dans l'ordre de la chaîne ; chaque tâche
        est poussée vers la droite juste assez pour que ses objets lus
        (centrés au-dessus d'elle) et ses annotations (centrées
        au-dessous) ne chevauchent pas ceux de la tâche précédente, et pour
        laisser la place de l'objet résultat de la décision précédente."""
        mf = self.mf
        rang = {d: i for i, d in enumerate(self.ordre)}

        def premier(cibles: List[str]) -> Optional[str]:
            return min(cibles, key=lambda c: rang[c]) if cibles else None

        def cibles_de(nid: str) -> List[str]:
            return [v for u, v in mf.arcs if u == nid and v in rang]

        # un objet lu par une seule tâche se pose au-dessus d'elle ; un objet
        # partagé par plusieurs tâches se pose plus haut, au milieu de ses
        # lecteurs ; une annotation se pose sous la première tâche visée
        entrees_de: Dict[str, List[str]] = {d: [] for d in self.ordre}
        sans_lecteur: List[str] = []
        entrees_partagees: Dict[str, List[str]] = {}
        for n in mf.inputs:
            cibles = cibles_de(n.id)
            if len(set(cibles)) > 1:
                entrees_partagees[n.id] = cibles
            else:
                p = premier(cibles)
                (entrees_de[p] if p else sans_lecteur).append(n.id)
        annots_de: Dict[str, List[int]] = {d: [] for d in self.ordre}
        annots_libres: List[int] = []
        for k, n in enumerate(mf.sources + mf.bkms, start=1):
            p = premier(cibles_de(n.id))
            (annots_de[p] if p else annots_libres).append(k)
        ecrivains = {u for u, v in mf.arcs
                     if u in rang and v in rang}

        self.cx_donnee: Dict[str, float] = {}   # entrée ou décision écrivain -> centre
        self.x_annot: Dict[int, float] = {}     # rang d'annotation -> bord gauche
        self.y_annot: Dict[int, float] = {}     # rang d'annotation -> bord haut
        self.x_tache: Dict[str, float] = {}
        self.y_donnee: Dict[str, float] = {}    # objet -> bord haut
        cx_libre = X0 + 40          # premier centre libre, rangée des données
        x_annot_libre = X0          # premier bord gauche libre, rangée des annotations
        x_min = X0 + 120            # bord gauche minimal de la prochaine tâche
        for d in self.ordre:
            ins, ans = entrees_de[d], annots_de[d]
            tcx = x_min + LT / 2
            if ins:
                tcx = max(tcx, cx_libre + (len(ins) - 1) * PAS_DON / 2)
            if ans:
                tcx = max(tcx, x_annot_libre +
                          ((len(ans) - 1) * PAS_ANNOT + L_ANNOT) / 2)
            for j, i in enumerate(ins):
                self.cx_donnee[i] = tcx + (j - (len(ins) - 1) / 2) * PAS_DON
            if ins:
                cx_libre = self.cx_donnee[ins[-1]] + PAS_DON
            # une annotation seule se tient juste sous sa tâche ; plusieurs,
            # plus larges que la tâche, descendent sous les fins d'arrêt
            y_ans = Y_ANNOT_HAUT if len(ans) == 1 else Y_ANNOT_BAS
            for j, k in enumerate(ans):
                self.x_annot[k] = (tcx - ((len(ans) - 1) * PAS_ANNOT + L_ANNOT) / 2
                                   + j * PAS_ANNOT)
                self.y_annot[k] = y_ans
            if ans:
                x_annot_libre = self.x_annot[ans[-1]] + PAS_ANNOT
            tx = tcx - LT / 2
            self.x_tache[d] = tx
            fin_passerelle = tx + LT + 40 + 50
            x_min = fin_passerelle + ECART
            if d in ecrivains:
                # sommet du chevron : à mi-chemin entre l'ancrage d'écriture
                # (bord droit de la tâche) et l'ancrage de lecture (bord
                # gauche de la tâche suivante)
                ecriture = tx + LT - 15
                c = max(cx_libre, (ecriture + x_min + 15) / 2)
                self.cx_donnee[d] = c
                self.y_donnee[d] = Y_RESULTATS
                cx_libre = c + PAS_DON
                x_min = max(x_min, 2 * c - ecriture - 15)
        self.x_fin_ok = x_min - ECART + 150
        for i in sans_lecteur:
            self.cx_donnee[i] = cx_libre
            cx_libre += PAS_DON
        for k in annots_libres:
            self.x_annot[k] = x_annot_libre
            self.y_annot[k] = Y_ANNOT_BAS
            x_annot_libre += PAS_ANNOT
        self._poser_partages(entrees_partagees)

    def _poser_partages(self, entrees: Dict[str, List[str]]) -> None:
        """Objets partagés : chacun au milieu de ses lecteurs, sur la
        rangée haute, décalé vers la droite tant qu'il chevaucherait un
        voisin de cette rangée."""
        def milieu(cibles: List[str]) -> float:
            xs = [self.x_tache[c] + LT / 2 for c in cibles]
            return (min(xs) + max(xs)) / 2

        hauts = [c for o, c in self.cx_donnee.items()
                 if self.y_donnee.get(o) == Y_RESULTATS]
        for i, cibles in sorted(entrees.items(), key=lambda e: milieu(e[1])):
            c = milieu(cibles)
            while any(abs(c - h) < PAS_DON for h in hauts):
                c += PAS_DON / 2
            hauts.append(c)
            self.cx_donnee[i] = c
            self.y_donnee[i] = Y_RESULTATS

    def _declarer_objet(self, oid: str, nom: str) -> None:
        """dataObjectReference + son dataObject porteur ; le porteur passe
        lui aussi par id_sur : « X » et « X_o » donneraient sinon deux
        fois le même identifiant."""
        oid_o = self.id_sur(oid, "_o")
        self.libelles[oid] = nom
        self.M.append('    <bpmn:dataObjectReference id="%s" name=%s '
                      'dataObjectRef="%s"/>' % (oid, quoteattr(nom), oid_o))
        self.M.append('    <bpmn:dataObject id="%s"/>' % oid_o)

    # ------------------------------------------------------------------
    # étapes
    # ------------------------------------------------------------------
    def poser_chaine_principale(self) -> None:
        """start -> [tâche_d -> passerelle_d]* -> end ; chaque passerelle a
        une branche « poursuivre » et sa propre fin « arrêter » juste
        dessous, ce qui évite les longues diagonales à travers le diagramme.
        L'événement de départ est sans définition de message : un départ
        porteur créerait par P3 une donnée d'entrée absente du DRD d'origine
        et briserait l'aller-retour T(T_inv(Mf)) = Mf."""
        M, pos = self.M, self.pos
        M.append('    <bpmn:startEvent id="debut" name="Début"/>')
        pos["debut"] = (X0, Y_TACHES + HT / 2 - 18, 36, 36)
        precedent = "debut"

        for did in self.ordre:
            d = self.mf.noeuds[did]
            tid = self.id_sur("t_", did)
            gid = self.id_sur("g_", did)
            self.taches[did] = tid
            self.passerelles[did] = gid
            M.append('    <bpmn:userTask id="%s" name=%s>'
                     % (tid, quoteattr(self.noms[did])))
            M.append('    </bpmn:userTask>')
            M.append('    <bpmn:exclusiveGateway id="%s" name=%s/>'
                     % (gid, quoteattr("Verdict : " + self.noms[did])))
            self.flecher(precedent, tid)
            self.flecher(tid, gid)
            x = self.x_tache[did]
            pos[tid] = (x, Y_TACHES, LT, HT)
            pos[gid] = (x + LT + 40, Y_TACHES + HT / 2 - 25, 50, 50)
            precedent = gid
            self.arbitrages["renommages"][tid] = d.nom

        M.append('    <bpmn:endEvent id="fin_ok" name="Processus poursuivi"/>')
        pos["fin_ok"] = (self.x_fin_ok, Y_TACHES + HT / 2 - 18, 36, 36)
        self.flecher(precedent, "fin_ok", "poursuivre")
        # une fin d'arrêt locale sous chaque passerelle, en descente verticale
        for i, did in enumerate(self.ordre):
            gid = self.passerelles[did]
            fid_fin = "fin_arret_%d" % (i + 1)
            M.append('    <bpmn:endEvent id="%s" name="Instruction arrêtée"/>'
                     % fid_fin)
            gx, _, gw, _ = pos[gid]
            pos[fid_fin] = (gx + gw / 2 - 18, Y_FIN, 36, 36)
            self.flecher(gid, fid_fin, "arrêter")

    def poser_donnees_entree(self) -> None:
        """P2 : chaque objet est posé au-dessus de son premier lecteur, à
        l'abscisse fixée par `_planifier`."""
        for n in self.mf.inputs:
            oid = self.id_sur("do_", n.id)
            self._declarer_objet(oid, self.noms[n.id])
            lecteurs = [v for u, v in self.mf.arcs
                        if u == n.id and v in self.taches]
            cx = self.cx_donnee[n.id]
            self.pos[oid] = (cx - 18, self.y_donnee.get(n.id, Y_ENTREES),
                             36, H_DON)
            for v in lecteurs:
                self.assoc_data.append(("in", oid, self.taches[v]))

    def poser_objets_resultat(self) -> None:
        """P4 : chaque IR décision -> décision devient un objet « Résultat »
        écrit par la source et lu par la cible, posé entre la passerelle de
        la source et la tâche suivante."""
        mf, pos = self.mf, self.pos
        resultats: Dict[str, str] = {}      # décision source -> id d'objet résultat
        for u, v in mf.arcs:
            if mf.noeuds[u].type == DECISION and mf.noeuds[v].type == DECISION:
                if u not in resultats:
                    resultats[u] = self.id_sur("res_", u)
                rid = resultats[u]
                if rid not in pos:
                    self._declarer_objet(rid, "Résultat : " + self.noms[u])
                    cx = self.cx_donnee[u]
                    pos[rid] = (cx - 18, Y_RESULTATS, 36, H_DON)
                    self.assoc_data.append(("out", rid, self.taches[u]))
                self.assoc_data.append(("in", rid, self.taches[v]))

    def poser_annotations(self) -> None:
        """P6 : sources de connaissance et BKM -> annotations et arbitrages.
        L'annotation se centre sous sa première tâche cible (rangée dédiée,
        sous les fins d'arrêt) ; ses associations sont tracées par
        `ancrer_annotations`."""
        M, pos = self.M, self.pos
        for k_annot, n in enumerate(self.mf.sources + self.mf.bkms, start=1):
            anid = "annot%d" % k_annot
            if n.type == KNOWLEDGE_SOURCE:
                texte = self.noms[n.id]
                self.arbitrages["annotations"][anid] = "KS"
            else:
                texte = re.sub(r"^Règle\s*:\s*", "", self.noms[n.id])
                self.arbitrages["annotations"][anid] = "BKM"
            # restitution exacte du libellé au retour (préfixe « Règle : »
            # absent, nom long, homonymes... : le nom d'origine fait foi)
            self.arbitrages["noms"][anid] = n.nom
            M.append('    <bpmn:textAnnotation id="%s"><bpmn:text>%s'
                     '</bpmn:text></bpmn:textAnnotation>' % (anid, escape(texte)))
            cibles = [v for u, v in self.mf.arcs
                      if u == n.id and v in self.taches]
            pos[anid] = (self.x_annot[k_annot], self.y_annot[k_annot], L_ANNOT,
                         max(H_ANNOT, _hauteur_libelle(texte, L_ANNOT - 14) + 10))
            for k, v in enumerate(cibles):
                aid = "assoc_%s_%d" % (anid, k)
                M.append('    <bpmn:association id="%s" sourceRef="%s" '
                         'targetRef="%s"/>' % (aid, anid, self.taches[v]))
                self.assoc_annot.append((aid, anid, self.taches[v]))
        self.ancrer_annotations()

    def ancrer_annotations(self) -> None:
        """Associations des annotations : du milieu du haut de l'annotation
        vers un ancrage propre au bas de la tâche, en segment droit ; les
        ancrages d'une tâche suivent l'ordre des annotations qui la visent."""
        par_tache: Dict[str, List[Tuple[float, float, str]]] = {}
        for aid, anid, tid in self.assoc_annot:
            ax, ay, aw, _ = self.pos[anid]
            par_tache.setdefault(tid, []).append((ax + aw / 2, ay, aid))
        for tid, liens in par_tache.items():
            tx, ty, tw, th = self.pos[tid]
            liens.sort()
            docks = _ancrages([c for c, _, _ in liens], tx + 15, tx + tw - 15)
            for (acx, ay, aid), dock in zip(liens, docks):
                self.DI.append(_arete_di(aid, [(acx, ay), (dock, ty + th)]))

    def injecter_associations_donnees(self) -> List[str]:
        """Les associations de données sont des éléments enfants des
        tâches : chaque bloc userTask est réécrit en y injectant ses
        lectures et ses écritures. Chaque association est un segment droit
        entre le bas de l'objet et un ancrage propre sur le haut de la
        tâche ; les ancrages d'une tâche suivent l'ordre des objets, si bien
        que ses associations ne se croisent ni ne se superposent. Une
        lecture et une écriture du même objet ont des tracés distincts :
        aucune ne peut passer pour une flèche à double sens."""
        lectures: Dict[str, List[str]] = {}
        ecritures: Dict[str, List[str]] = {}
        for genre, donnee, tache in self.assoc_data:
            (lectures if genre == "in" else ecritures)                 .setdefault(tache, []).append(donnee)
        ancrage = self._ancrages_donnees(lectures, ecritures)

        n_assoc = 0
        corps: List[str] = []
        for ligne in self.M:
            if '<bpmn:userTask id="' not in ligne:
                corps.append(ligne)
                continue
            tid = ligne.split('id="')[1].split('"')[0]
            corps.append(ligne)
            ty = self.pos[tid][1]
            # le XSD BPMN 2.0 exige un targetRef sur chaque
            # dataInputAssociation : une propriété interne de la tâche
            # sert de cible (même convention que Camunda Modeler)
            if lectures.get(tid):
                corps.append('      <bpmn:property id="prop_%s" '
                             'name="__targetRef_placeholder"/>' % tid)
            for donnee in lectures.get(tid, []):
                n_assoc += 1
                corps.append('      <bpmn:dataInputAssociation id="dia%d">'
                             '<bpmn:sourceRef>%s</bpmn:sourceRef>'
                             '<bpmn:targetRef>prop_%s</bpmn:targetRef>'
                             '</bpmn:dataInputAssociation>'
                             % (n_assoc, donnee, tid))
                ox, oy, ow, oh = self.pos[donnee]
                dock = ancrage[(tid, "in", donnee)]
                self.DI.append(_arete_di("dia%d" % n_assoc,
                                         [(ox + ow / 2, oy + oh), (dock, ty)]))
            for donnee in ecritures.get(tid, []):
                n_assoc += 1
                corps.append('      <bpmn:dataOutputAssociation id="doa%d">'
                             '<bpmn:targetRef>%s</bpmn:targetRef>'
                             '</bpmn:dataOutputAssociation>'
                             % (n_assoc, donnee))
                ox, oy, ow, oh = self.pos[donnee]
                dock = ancrage[(tid, "out", donnee)]
                self.DI.append(_arete_di("doa%d" % n_assoc,
                                         [(dock, ty), (ox + ow / 2, oy + oh)]))
        return corps

    def _ancrages_donnees(self, lectures: Dict[str, List[str]],
                          ecritures: Dict[str, List[str]]
                          ) -> Dict[Tuple[str, str, str], float]:
        """Abscisse d'ancrage, sur le haut de la tâche, de chaque
        association (tâche, genre, objet)."""
        ancrage: Dict[Tuple[str, str, str], float] = {}
        for tid in set(lectures) | set(ecritures):
            tx, _, tw, _ = self.pos[tid]
            liens = [(self.pos[o][0] + self.pos[o][2] / 2, g, o)
                     for g, objets in (("in", lectures.get(tid, [])),
                                       ("out", ecritures.get(tid, [])))
                     for o in objets]
            liens.sort()
            docks = _ancrages([c for c, _, _ in liens], tx + 15, tx + tw - 15)
            for (_, g, o), dock in zip(liens, docks):
                ancrage[(tid, g, o)] = dock
        return ancrage

    def ajouter_flux_sequence(self, corps: List[str]) -> List[str]:
        """Flux de séquence ancrés bord à bord. Conformité XSD : les
        artefacts (annotations, associations) doivent suivre tous les
        éléments de flux dans <process>, ils sont donc reportés en fin."""
        artefacts = [l for l in corps if "<bpmn:textAnnotation" in l
                     or "<bpmn:association " in l]
        corps = [l for l in corps if l not in artefacts]
        for fid, s, t, nomf in self.flux:
            attr_nom = " name=%s" % quoteattr(nomf) if nomf else ""
            corps.append('    <bpmn:sequenceFlow id="%s" sourceRef="%s" '
                         'targetRef="%s"%s/>' % (fid, s, t, attr_nom))
            sx, sy, sw, sh = self.pos[s]
            tx, ty, tw, th = self.pos[t]
            scx, scy = sx + sw / 2, sy + sh / 2
            tcx, tcy = tx + tw / 2, ty + th / 2
            if abs(scy - tcy) < 4:                       # même rangée
                lib = ((sx + sw + tx) / 2 - 35, scy - 20, 70, 14) if nomf else None
                self.DI.append(_arete_di(fid, [(sx + sw, scy), (tx, tcy)], lib))
            elif tcy > scy:                              # descente (fin d'arrêt)
                # libellé « arrêter » à gauche de la descente, le libellé
                # de la passerelle occupant sa droite
                lib = (scx - 54, (sy + sh + ty) / 2 - 7, 46, 14) if nomf else None
                self.DI.append(_arete_di(fid, [(scx, sy + sh), (tcx, ty)], lib))
            else:
                self.DI.append(_arete_di(fid, [(sx + sw, scy),
                                               ((sx + sw + tx) / 2, scy),
                                               ((sx + sw + tx) / 2, tcy),
                                               (tx, tcy)]))
        corps.extend(artefacts)              # artefacts en dernier (XSD)
        return corps

    def formes_di(self) -> List[str]:
        """Formes DI. Le libellé d'une passerelle est posé sous le losange,
        à droite de la branche « arrêter » : au-dessus, il serait traversé
        par les associations qui montent de la tâche vers la rangée des
        données. Le libellé d'un objet de données est centré au-dessus de
        lui, à l'écart des associations qui partent de son bas."""
        verdicts = {gid: "Verdict : " + self.noms[did]
                    for did, gid in self.passerelles.items()}
        shapes = []
        for nid, (px, py, w, h) in self.pos.items():
            label = ""
            if nid in verdicts:
                hl = _hauteur_libelle(verdicts[nid], L_VERDICT)
                label = ('<bpmndi:BPMNLabel><dc:Bounds x="%d" y="%d" '
                         'width="%d" height="%d"/></bpmndi:BPMNLabel>'
                         % (round(px + w / 2 + 12), round(py + h + 2),
                            L_VERDICT, round(hl)))
            elif nid in self.libelles:
                hl = _hauteur_libelle(self.libelles[nid])
                label = ('<bpmndi:BPMNLabel><dc:Bounds x="%d" y="%d" '
                         'width="%d" height="%d"/></bpmndi:BPMNLabel>'
                         % (round(px + w / 2 - L_LIB / 2), round(py - hl - 4),
                            L_LIB, round(hl)))
            # le X d'une passerelle exclusive n'est dessiné que sur demande
            marqueur = ' isMarkerVisible="true"' if nid in verdicts else ""
            shapes.append('      <bpmndi:BPMNShape id="di_%s" bpmnElement="%s"%s>'
                          '<dc:Bounds x="%d" y="%d" width="%d" height="%d"/>%s'
                          '</bpmndi:BPMNShape>'
                          % (nid, nid, marqueur, round(px), round(py), round(w),
                             round(h), label))
        return shapes

    def assembler(self, corps: List[str], shapes: List[str]) -> str:
        """Le document BPMN complet : definitions, process, BPMNDI."""
        pid = "Process_" + re.sub(r"[^A-Za-z0-9_]", "_", self.nom)[:32]
        doc = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<bpmn:definitions '
            'xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" '
            'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" '
            'xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
            'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" '
            'id="Definitions_inverse" targetNamespace="http://bpmn2dmn/inverse" '
            'exporter="bpmn2dmn" exporterVersion="1.0">',
            '  <bpmn:process id="%s" name=%s isExecutable="false">'
            % (pid, quoteattr(self.nom)),
        ]
        doc.extend(corps)
        doc.append('  </bpmn:process>')
        doc.append('  <bpmndi:BPMNDiagram id="diag_inverse">')
        doc.append('    <bpmndi:BPMNPlane id="plane_inverse" bpmnElement="%s">' % pid)
        doc.extend(shapes)
        doc.extend(self.DI)
        doc.append('    </bpmndi:BPMNPlane>')
        doc.append('  </bpmndi:BPMNDiagram>')
        doc.append('</bpmn:definitions>')
        return "\n".join(doc) + "\n"
