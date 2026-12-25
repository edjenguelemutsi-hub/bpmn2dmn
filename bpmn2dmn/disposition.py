# -*- coding: utf-8 -*-
"""
Disposition du DRD en couches, et contrôle de la qualité d'une disposition.

La disposition suit la méthode de Sugiyama, Tagawa et Toda (1981) :

  1. rangs : une décision est posée une couche au-dessus de la plus haute
     de ses décisions requises ; une donnée d'entrée, une source ou un BKM
     est posé juste sous la plus basse de ses cibles, et non sur une rangée
     commune tout en bas ; un BKM ou une source qui ne sert qu'une décision
     est adossé à son flanc (BKM à gauche, source à droite), selon la
     convention de `corpus/fimex-drd-reference.dmn` ;
  2. une exigence qui franchit plusieurs couches reçoit un point de passage
     réservé dans chaque couche traversée : elle ne peut couper aucun
     symbole ;
  3. l'ordre de chaque rangée est choisi pour réduire le nombre de
     croisements : balayages par barycentres, puis, sur les rangées
     courtes, essai de tous les ordres possibles ;
  4. les abscisses rapprochent chaque symbole de ses voisins (moindres
     carrés sous contraintes d'ordre et d'écartement, résolus par
     régression isotone), si bien que les données se rangent sous leur
     décision et que les exigences sont courtes et le plus souvent
     verticales ;
  5. chaque exigence part du haut de sa source et arrive par le bas de sa
     cible, en un point qui lui est propre.

`defauts` mesure une disposition : croisements, tracés superposés,
traversées de symboles, chevauchements, coudes. `serialiseur.positionner`
s'en sert pour garder telle quelle une disposition déjà sans défaut.
"""
from __future__ import annotations

import itertools
from typing import Dict, List, Optional, Tuple

from .metamodeles import BKM, DECISION, KNOWLEDGE_SOURCE, Mf

Point = Tuple[float, float]
Rect = Tuple[float, float, float, float]
Arc = Tuple[str, str]

MARGE = 40
ECART_X = 50            # entre deux symboles voisins d'une rangée
ECART_PASSAGE = 40      # entre un symbole et un point de passage
ECART_PASSAGES = 18     # entre deux points de passage
ECART_FLANC = 60        # entre une décision et le symbole adossé à son flanc
ECART_Y = 100           # entre deux rangées
ECART_COMPOSANTES = 90  # entre deux parties sans lien du DRD
PAS_POINTES = 16        # entre deux pointes d'arrivée sur un même bord
ZONE_BORD = 0.32        # demi-largeur utile d'un bord, en fraction de la largeur
ESSAI_COMPLET = 6       # taille maximale d'une rangée pour l'essai de tous les ordres
BUDGET_EXACT = 20000   # ordres partiels examinés au plus par la recherche exacte


# ----------------------------------------------------------------------
# mesure d'une disposition
# ----------------------------------------------------------------------
def _segments(routes: Dict[Arc, List[Point]]) -> List[Tuple[Arc, Point, Point]]:
    seg = []
    for arc, pts in routes.items():
        for a, b in zip(pts, pts[1:]):
            if a != b:
                seg.append((arc, a, b))
    return seg


def _oriente(p: Point, q: Point, r: Point) -> float:
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def _se_coupent(a: Point, b: Point, c: Point, d: Point) -> bool:
    """Intersection propre de deux segments (hors extrémités communes)."""
    o1, o2 = _oriente(a, b, c), _oriente(a, b, d)
    o3, o4 = _oriente(c, d, a), _oriente(c, d, b)
    return (o1 * o2 < -1e-6) and (o3 * o4 < -1e-6)


def _se_superposent(a: Point, b: Point, c: Point, d: Point) -> bool:
    """Deux segments alignés qui partagent un tronçon de plus de 2 px."""
    if abs(_oriente(a, b, c)) > 1e-6 or abs(_oriente(a, b, d)) > 1e-6:
        return False
    if abs(a[0] - b[0]) >= abs(a[1] - b[1]):
        i = 0
    else:
        i = 1
    lo = max(min(a[i], b[i]), min(c[i], d[i]))
    hi = min(max(a[i], b[i]), max(c[i], d[i]))
    return hi - lo > 2


def _traverse(a: Point, b: Point, rect: Rect, marge: float = 4.0) -> bool:
    """Le segment a-b passe-t-il à l'intérieur du rectangle (réduit) ?"""
    x0, y0, w, h = rect
    xmin, ymin, xmax, ymax = x0 + marge, y0 + marge, x0 + w - marge, y0 + h - marge
    if xmax <= xmin or ymax <= ymin:
        return False
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - xmin), (dx, xmax - a[0]),
                 (-dy, a[1] - ymin), (dy, ymax - a[1])):
        if p == 0:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return False
    return t1 - t0 > 1e-9


def defauts(pos: Dict[str, Rect], routes: Dict[Arc, List[Point]]) -> Dict[str, int]:
    """Défauts de lecture d'une disposition : croisements de tracés,
    tracés superposés, tracés qui traversent un symbole, symboles qui se
    chevauchent, coudes. Une disposition est sans défaut si tous valent 0."""
    seg = _segments(routes)
    croisements = superposes = 0
    # balayage selon x : on ne compare que les segments dont les emprises
    # horizontales se recouvrent
    ordre = sorted(range(len(seg)), key=lambda i: min(seg[i][1][0], seg[i][2][0]))
    actifs: List[int] = []
    for i in ordre:
        arc_i, a, b = seg[i]
        gauche = min(a[0], b[0])
        actifs = [j for j in actifs if max(seg[j][1][0], seg[j][2][0]) >= gauche - 1]
        for j in actifs:
            arc_j, c, d = seg[j]
            if arc_i == arc_j:
                continue
            if max(a[1], b[1]) < min(c[1], d[1]) - 1 or \
               max(c[1], d[1]) < min(a[1], b[1]) - 1:
                continue
            if _se_superposent(a, b, c, d):
                superposes += 1
            elif _se_coupent(a, b, c, d):
                croisements += 1
        actifs.append(i)
    traversees = 0
    for (u, v), a, b in seg:
        for nid, rect in pos.items():
            if nid not in (u, v) and _traverse(a, b, rect):
                traversees += 1
    chevauchements = 0
    rects = sorted(pos.values())
    for i, (x, y, w, h) in enumerate(rects):
        for x2, y2, w2, h2 in rects[i + 1:]:
            if x2 >= x + w:
                break
            if y < y2 + h2 and y2 < y + h:
                chevauchements += 1
    coudes = sum(max(0, len(p) - 2) for p in routes.values())
    return {"croisements": croisements, "superposes": superposes,
            "traversees": traversees, "chevauchements": chevauchements,
            "coudes": coudes}


def note(d: Dict[str, int]) -> Tuple[int, int]:
    """Clé de comparaison : d'abord les défauts de lecture, puis les coudes."""
    return (d["croisements"] + d["superposes"] + d["traversees"]
            + d["chevauchements"], d["coudes"])


def sans_defaut(d: Dict[str, int]) -> bool:
    return note(d) == (0, 0)


# ----------------------------------------------------------------------
# outils de placement
# ----------------------------------------------------------------------
def _isotone(cibles: List[float], poids: List[float]) -> List[float]:
    """Régression isotone (fusion des blocs adjacents en violation) :
    minimise la somme des poids * (y - cible)^2 sous y croissant."""
    blocs: List[List[float]] = []
    for t, w in zip(cibles, poids):
        blocs.append([t * w, w, 1])
        while len(blocs) > 1 and \
                blocs[-2][0] / blocs[-2][1] > blocs[-1][0] / blocs[-1][1]:
            s, w2, n = blocs.pop()
            blocs[-1][0] += s
            blocs[-1][1] += w2
            blocs[-1][2] += n
    y: List[float] = []
    for s, w, n in blocs:
        y.extend([s / w] * int(n))
    return y


def _placer(desirs: List[float], poids: List[float],
            separations: List[float]) -> List[float]:
    """Positions les plus proches des désirs, dans l'ordre donné, deux
    voisines i et i+1 étant distantes d'au moins separations[i]."""
    cumul = [0.0]
    for s in separations:
        cumul.append(cumul[-1] + s)
    y = _isotone([d - c for d, c in zip(desirs, cumul)], poids)
    return [a + c for a, c in zip(y, cumul)]


class _Element:
    """Un élément d'une rangée : un symbole (avec ses éventuels symboles
    adossés) ou le point de passage d'une exigence longue."""
    __slots__ = ("cle", "noeud", "arc", "rang", "g", "d", "h", "creation")

    def __init__(self, cle, noeud, arc, rang, g, d, h, creation):
        self.cle = cle            # identifiant unique de l'élément
        self.noeud = noeud        # sommet du DRD, ou None (point de passage)
        self.arc = arc            # exigence portée (point de passage)
        self.rang = rang
        self.g = g                # emprise à gauche de l'ancre
        self.d = d                # emprise à droite de l'ancre
        self.h = h                # hauteur
        self.creation = creation  # ordre de création (ordre initial)


# ----------------------------------------------------------------------
# disposition en couches
# ----------------------------------------------------------------------
def _longueur(routes: Dict[Arc, List[Point]]) -> float:
    return sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
               for pts in routes.values() for a, b in zip(pts, pts[1:]))


def disposer(mf: Mf, dims: Dict[str, Tuple[float, float]]
             ) -> Tuple[Dict[str, Rect], Dict[Arc, List[Point]]]:
    """Disposition en couches. Une source ou un BKM qui sert plusieurs
    décisions est d'abord posé sous elles ; s'il en résulte des
    croisements, il est aussi essayé au-dessus d'elles, et la disposition
    retenue est celle qui a le moins de défauts, puis les tracés les plus
    courts."""
    pos, routes = _disposer(mf, dims, frozenset())
    if note(defauts(pos, routes))[0] == 0:
        return pos, routes
    cibles: Dict[str, int] = {}
    sources_de: Dict[str, int] = {}
    for u, v in mf.arcs:
        cibles[u] = cibles.get(u, 0) + 1
        sources_de[v] = sources_de.get(v, 0) + 1
    # seules les sources de connaissance et les BKM peuvent être posés
    # au-dessus de leurs cibles : l'information monte toujours
    pivots = [n for n in mf.noeuds
              if mf.noeuds[n].type in (KNOWLEDGE_SOURCE, BKM)
              and cibles.get(n, 0) >= 2 and not sources_de.get(n)]
    if not pivots:
        return pos, routes
    if len(pivots) <= 4:
        essais = [frozenset(c) for k in range(1, len(pivots) + 1)
                  for c in itertools.combinations(pivots, k)]
    else:
        essais = [frozenset([p]) for p in pivots] + [frozenset(pivots)]
    meilleur = ((note(defauts(pos, routes)), _longueur(routes)), pos, routes)
    for dessus in essais:
        p2, r2 = _disposer(mf, dims, dessus)
        cle = (note(defauts(p2, r2)), _longueur(r2))
        if cle < meilleur[0]:
            meilleur = (cle, p2, r2)
    return meilleur[1], meilleur[2]


def _disposer(mf: Mf, dims: Dict[str, Tuple[float, float]], dessus
              ) -> Tuple[Dict[str, Rect], Dict[Arc, List[Point]]]:
    """Une disposition ; les sommets de `dessus` sont posés une couche
    au-dessus de la plus haute de leurs cibles."""
    ids = list(mf.noeuds)
    if not ids:
        return {}, {}
    index = {n: i for i, n in enumerate(ids)}
    type_de = {n: mf.noeuds[n].type for n in ids}
    arcs = [(u, v) for u, v in dict.fromkeys(mf.arcs)
            if u in index and v in index and u != v]
    succ: Dict[str, List[str]] = {n: [] for n in ids}
    pred: Dict[str, List[str]] = {n: [] for n in ids}
    for u, v in arcs:
        succ[u].append(v)
        pred[v].append(u)

    # 1. symboles adossés au flanc d'une décision
    flanc: Dict[str, Tuple[str, str]] = {}        # sommet -> (décision, côté)
    cotes: Dict[str, Dict[str, str]] = {}         # décision -> {côté: sommet}
    candidats = [n for n in ids if type_de[n] == BKM] + \
                [n for n in ids if type_de[n] == KNOWLEDGE_SOURCE]
    for n in candidats:
        if len(succ[n]) != 1 or pred[n]:
            continue
        cible = succ[n][0]
        if type_de[cible] != DECISION:
            continue
        preferes = ("g", "d") if type_de[n] == BKM else ("d", "g")
        pris = cotes.setdefault(cible, {})
        for c in preferes:
            if c not in pris:
                pris[c] = n
                flanc[n] = (cible, c)
                break
    arcs_flanc = {(n, c) for n, (c, _) in flanc.items()}
    arcs_couches = [a for a in arcs if a not in arcs_flanc]

    # 2. rangs
    rang: Dict[str, int] = {}
    decisions = [n for n in ids if type_de[n] == DECISION]
    req = {d: [u for u in pred[d] if type_de[u] == DECISION] for d in decisions}
    for depart in decisions:
        if depart in rang:
            continue
        pile = [(depart, iter(req[depart]))]
        en_cours = {depart}
        while pile:
            d, it = pile[-1]
            suivant = None
            for r in it:
                if r not in rang and r not in en_cours:
                    suivant = r
                    break
            if suivant is not None:
                en_cours.add(suivant)
                pile.append((suivant, iter(req[suivant])))
                continue
            rang[d] = 1 + max([rang[r] for r in req[d] if r in rang] or [0])
            en_cours.discard(d)
            pile.pop()
    autres = [n for n in ids if type_de[n] != DECISION and n not in flanc
              and n not in dessus]
    for depart in autres:
        if depart in rang:
            continue
        pile = [(depart, iter(succ[depart]))]
        en_cours = {depart}
        while pile:
            n, it = pile[-1]
            suivant = None
            for c in it:
                if c not in rang and c not in en_cours and c not in flanc:
                    suivant = c
                    break
            if suivant is not None:
                en_cours.add(suivant)
                pile.append((suivant, iter(succ[suivant])))
                continue
            cibles = [rang[c] for c in succ[n] if c in rang]
            rang[n] = (min(cibles) - 1) if cibles else 0
            en_cours.discard(n)
            pile.pop()
    for n in ids:
        if n in dessus:
            rang[n] = 1 + max(rang[c] for c in succ[n])
    for n, (c, _) in flanc.items():
        rang[n] = rang[c]
    # garde-fou : une exigence monte toujours d'au moins une couche
    for _ in range(len(ids)):
        change = False
        for u, v in arcs_couches:
            if u in dessus:
                continue
            if rang[v] <= rang[u]:
                if type_de[v] == DECISION or v in flanc:
                    rang[u] = rang[v] - 1
                else:
                    rang[v] = rang[u] + 1
                change = True
        if not change:
            break
    for n, (c, _) in flanc.items():
        rang[n] = rang[c]

    # 3. parties sans lien, disposées côte à côte
    parent = {n: n for n in ids}

    def racine(n):
        while parent[n] != n:
            parent[n] = parent[parent[n]]
            n = parent[n]
        return n
    for u, v in arcs:
        ru, rv = racine(u), racine(v)
        if ru != rv:
            parent[max(ru, rv, key=index.get)] = min(ru, rv, key=index.get)
    composantes: Dict[str, List[str]] = {}
    for n in ids:
        composantes.setdefault(racine(n), []).append(n)
    for membres in composantes.values():
        bas = min(rang[n] for n in membres)
        for n in membres:
            rang[n] -= bas

    rang_max = max(rang.values())
    hauteur_rangee = {r: 0.0 for r in range(rang_max + 1)}
    for n in ids:
        hauteur_rangee[rang[n]] = max(hauteur_rangee[rang[n]], dims[n][1])
    y_haut: Dict[int, float] = {}
    y = float(MARGE)
    for r in range(rang_max, -1, -1):
        y_haut[r] = y
        y += hauteur_rangee[r] + ECART_Y

    pos: Dict[str, Rect] = {}
    routes: Dict[Arc, List[Point]] = {}
    # chaque partie est disposée seule, puis emboîtée à droite des
    # précédentes rangée par rangée (profil des bords droits occupés)
    occupe: Dict[int, float] = {}
    for cle in sorted(composantes, key=index.get):
        membres = composantes[cle]
        pos_c: Dict[str, Rect] = {}
        routes_c: Dict[Arc, List[Point]] = {}
        _disposer_composante(
            membres, set(membres), arcs_couches, flanc, cotes, rang, dims,
            index, y_haut, hauteur_rangee, 0.0, pos_c, routes_c)
        profil: Dict[int, Tuple[float, float]] = {}
        for n, (x, _, w, _) in pos_c.items():
            g, d = profil.get(rang[n], (x, x + w))
            profil[rang[n]] = (min(g, x), max(d, x + w))
        for pts in routes_c.values():
            for (px, py) in pts:
                for r in profil:
                    if y_haut[r] - ECART_Y / 2 <= py <= y_haut[r] + hauteur_rangee[r] + ECART_Y / 2:
                        g, d = profil[r]
                        profil[r] = (min(g, px), max(d, px))
        decal = max([MARGE - min(g for g, _ in profil.values())] +
                    [occupe[r] + ECART_COMPOSANTES - g
                     for r, (g, _) in profil.items() if r in occupe])
        for n, (x, y0, w, h) in pos_c.items():
            pos[n] = (x + decal, y0, w, h)
        for a, pts in routes_c.items():
            routes[a] = [(px + decal, py) for px, py in pts]
        for r, (_, d) in profil.items():
            occupe[r] = max(occupe.get(r, float(MARGE)), d + decal)

    _redresser(pos, routes)

    for n, (c, cote) in flanc.items():
        sx, sy, sw, sh = pos[n]
        tx, ty, tw, th = pos[c]
        yc = ty + th / 2
        if cote == "g":
            routes[(n, c)] = [(sx + sw, yc), (tx, yc)]
        else:
            routes[(n, c)] = [(sx, yc), (tx + tw, yc)]
    return pos, {a: routes[a] for a in arcs if a in routes}


def _redresser(pos: Dict[str, Rect], routes: Dict[Arc, List[Point]]) -> None:
    """Simplifie le tracé des exigences longues : d'abord la ligne droite,
    sinon un seul point d'inflexion au milieu de chaque rangée traversée,
    à condition que le nouveau tracé ne traverse aucun symbole et ne
    croise ni ne recouvre aucun autre tracé ; sinon le tracé garde ses
    points de passage."""
    def admissible(arc, pts):
        u, v = arc
        for a, b in zip(pts, pts[1:]):
            if any(_traverse(a, b, rect, marge=-10.0)
                   for nid, rect in pos.items() if nid not in (u, v)):
                return False
            for autre, q in routes.items():
                if autre == arc:
                    continue
                for c, d in zip(q, q[1:]):
                    if _se_coupent(a, b, c, d) or _se_superposent(a, b, c, d):
                        return False
        return True

    def adoucir(pts):
        return [pts[0]] + [((pts[i][0] + pts[i + 1][0]) / 2,
                            (pts[i][1] + pts[i + 1][1]) / 2)
                           for i in range(1, len(pts) - 1, 2)] + [pts[-1]]

    for arc in sorted(routes):
        pts = routes[arc]
        if len(pts) > 2 and admissible(arc, [pts[0], pts[-1]]):
            routes[arc] = [pts[0], pts[-1]]
    # les tracés encore coudés sont adoucis ensemble (des tracés voisins
    # se gêneraient s'ils l'étaient un à un), si cela ne crée aucun défaut
    def sans_traversee(arc, pts):
        return not any(_traverse(a, b, rect, marge=-10.0)
                       for a, b in zip(pts, pts[1:])
                       for nid, rect in pos.items() if nid not in arc)

    coudes = [a for a in sorted(routes) if len(routes[a]) > 2
              and sans_traversee(a, adoucir(routes[a]))]
    if coudes:
        avant = note(defauts(pos, routes))[0]
        essai = dict(routes)
        for a in coudes:
            essai[a] = adoucir(routes[a])
        if note(defauts(pos, essai))[0] <= avant:
            routes.update({a: essai[a] for a in coudes})
        else:
            for a in coudes:
                if admissible(a, adoucir(routes[a])):
                    routes[a] = adoucir(routes[a])
    # dernier essai, tracé par tracé : le coude à l'entrée ou à la sortie
    # des rangées traversées
    for a in sorted(routes):
        pts = routes[a]
        if len(pts) <= 3 or len(pts) % 2:
            continue
        entree = [pts[0]] + pts[1:-1:2] + [pts[-1]]
        sortie = [pts[0]] + pts[2:-1:2] + [pts[-1]]
        for essai in (entree, sortie):
            if admissible(a, essai):
                routes[a] = essai
                break


def _disposer_composante(membres, ensemble, arcs_couches, flanc, cotes, rang,
                         dims, index, y_haut, hauteur_rangee, x_depart,
                         pos, routes) -> float:
    """Dispose une partie connexe du DRD ; retourne sa largeur."""
    # éléments : symboles (avec leurs flancs) et points de passage
    elements: Dict[str, _Element] = {}
    for n in membres:
        if n in flanc:
            continue
        w, h = dims[n]
        g = d = w / 2
        cote = cotes.get(n, {})
        if "g" in cote:
            g += ECART_FLANC + dims[cote["g"]][0]
            h = max(h, dims[cote["g"]][1])
        if "d" in cote:
            d += ECART_FLANC + dims[cote["d"]][0]
            h = max(h, dims[cote["d"]][1])
        elements[n] = _Element(n, n, None, rang[n], g, d, h, index[n])
    chaines: Dict[Arc, List[str]] = {}
    for u, v in arcs_couches:
        if u not in ensemble:
            continue
        chaine = [u]
        if rang[u] < rang[v]:
            traversees = range(rang[u] + 1, rang[v])
        else:
            traversees = range(rang[u] - 1, rang[v], -1)
        for r in traversees:
            cle = "%s>%s@%d" % (u, v, r)
            elements[cle] = _Element(cle, None, (u, v), r, 0.0, 0.0, 0.0,
                                     index[u] + 0.5)
            chaine.append(cle)
        chaine.append(v)
        chaines[(u, v)] = chaine

    haut: Dict[str, List[str]] = {e: [] for e in elements}
    bas: Dict[str, List[str]] = {e: [] for e in elements}
    for (u, v), chaine in chaines.items():
        suite = chaine if rang[u] < rang[v] else chaine[::-1]
        for a, b in zip(suite, suite[1:]):
            haut[a].append(b)
            bas[b].append(a)

    rangs = sorted({e.rang for e in elements.values()})
    rangees: Dict[int, List[str]] = {r: [] for r in rangs}
    for cle in sorted(elements, key=lambda k: (elements[k].creation, k)):
        rangees[elements[cle].rang].append(cle)

    _ordonner(rangees, rangs, haut, bas)
    x = _abscisses(rangees, rangs, elements, haut, bas)

    gauche = min(x[c] - elements[c].g for c in elements)
    decal = x_depart - gauche
    for c in x:
        x[c] += decal
    droite = max(x[c] + elements[c].d for c in elements)

    # symboles
    for n, e in elements.items():
        if e.noeud is None:
            continue
        w, h = dims[n]
        yc = y_haut[e.rang] + hauteur_rangee[e.rang] / 2
        pos[n] = (x[n] - w / 2, yc - h / 2, w, h)
        cote = cotes.get(n, {})
        if "g" in cote:
            m = cote["g"]
            wm, hm = dims[m]
            pos[m] = (x[n] - w / 2 - ECART_FLANC - wm, yc - hm / 2, wm, hm)
        if "d" in cote:
            m = cote["d"]
            wm, hm = dims[m]
            pos[m] = (x[n] + w / 2 + ECART_FLANC, yc - hm / 2, wm, hm)

    # tracés : une exigence montante part du haut de sa source et arrive
    # par le bas de sa cible, une exigence descendante l'inverse ; elle
    # passe verticalement dans chaque rangée traversée
    milieux: Dict[Arc, List[Point]] = {}
    monte: Dict[Arc, bool] = {}
    for (u, v), chaine in chaines.items():
        monte[(u, v)] = rang[u] < rang[v]
        pts: List[Point] = []
        for cle in chaine[1:-1]:
            r = elements[cle].rang
            haut_r, bas_r = y_haut[r], y_haut[r] + hauteur_rangee[r]
            if monte[(u, v)]:
                pts += [(x[cle], bas_r), (x[cle], haut_r)]
            else:
                pts += [(x[cle], haut_r), (x[cle], bas_r)]
        milieux[(u, v)] = pts

    def repartir(noeud, cles, voisin_x):
        """Points d'appui distincts sur un bord, dans l'ordre des voisins."""
        rx, _, rw, _ = pos[noeud]
        centre = rx + rw / 2
        lo, hi = centre - ZONE_BORD * rw, centre + ZONE_BORD * rw
        tries = sorted(cles, key=lambda a: (voisin_x[a], a))
        k = len(tries)
        pas = PAS_POINTES if k < 2 else min(PAS_POINTES, (hi - lo) / (k - 1))
        desirs = [min(max(voisin_x[a], lo), hi) for a in tries]
        xs = _placer(desirs, [1.0] * k, [pas] * (k - 1))
        exces = max(0.0, xs[-1] - hi) if xs else 0.0
        manque = max(0.0, lo - xs[0]) if xs else 0.0
        xs = [v - exces + manque for v in xs]
        return dict(zip(tries, xs))

    bords: Dict[Tuple[str, str], List[Tuple[Arc, str]]] = {}
    voisin: Dict[Tuple[Arc, str], float] = {}
    for (u, v), chaine in chaines.items():
        m = monte[(u, v)]
        bords.setdefault((u, "haut" if m else "bas"), []).append(((u, v), "depart"))
        bords.setdefault((v, "bas" if m else "haut"), []).append(((u, v), "arrivee"))
        voisin[((u, v), "depart")] = x[chaine[1]]
        voisin[((u, v), "arrivee")] = x[chaine[-2]]
    appui: Dict[Tuple[Arc, str], float] = {}
    for (n, _), cles in bords.items():
        appui.update(repartir(n, cles, voisin))
    for (u, v), m in milieux.items():
        rx, ry, rw, rh = pos[u]
        tx, ty, tw, th = pos[v]
        if monte[(u, v)]:
            depart, arrivee = (appui[((u, v), "depart")], ry),                 (appui[((u, v), "arrivee")], ty + th)
        else:
            depart, arrivee = (appui[((u, v), "depart")], ry + rh),                 (appui[((u, v), "arrivee")], ty)
        routes[(u, v)] = [depart] + m + [arrivee]
    return droite - x_depart


# ----------------------------------------------------------------------
# ordre des rangées
# ----------------------------------------------------------------------
def _croisements_entre(bas_rangee, position, haut) -> int:
    paires = [(position[a], position[b]) for a in bas_rangee for b in haut[a]]
    total = 0
    for i in range(len(paires)):
        a1, b1 = paires[i]
        for a2, b2 in paires[i + 1:]:
            if (a1 - a2) * (b1 - b2) < 0:
                total += 1
    return total


def _total_croisements(rangees, rangs, haut) -> int:
    position = {c: i for r in rangs for i, c in enumerate(rangees[r])}
    return sum(_croisements_entre(rangees[r], position, haut) for r in rangs)


def _ordonner(rangees, rangs, haut, bas) -> None:
    """Réduit les croisements : balayages par barycentres, transpositions,
    essai de tous les ordres sur les rangées courtes ; garde le meilleur
    ordre rencontré (le premier en cas d'égalité : résultat déterministe)."""
    def barycentre(r, voisins):
        position = {c: i for rr in rangs for i, c in enumerate(rangees[rr])}
        cles = {}
        for i, c in enumerate(rangees[r]):
            v = voisins[c]
            cles[c] = ((sum(position[x] for x in v) / len(v)) if v else i, i)
        rangees[r].sort(key=lambda c: cles[c])

    def locaux(r, ordre):
        position = {c: i for rr in rangs for i, c in enumerate(rangees[rr])}
        for i, c in enumerate(ordre):
            position[c] = i
        total = 0
        if r - 1 in rangees:
            total += _croisements_entre(rangees[r - 1], position, haut)
        total += _croisements_entre(ordre, position, haut)
        return total

    def ecart_barycentre(r, ordre):
        position = {c: i for rr in rangs for i, c in enumerate(rangees[rr])}
        s = 0.0
        for i, c in enumerate(ordre):
            v = haut[c] + bas[c]
            if v:
                s += abs(i - sum(position[x] for x in v) / len(v))
        return s

    def affiner(r):
        ordre = rangees[r]
        if len(ordre) < 2:
            return
        if len(ordre) <= ESSAI_COMPLET:
            if locaux(r, ordre) == 0:
                return
            meilleur, cle_m = None, None
            for perm in itertools.permutations(ordre):
                perm = list(perm)
                cle = (locaux(r, perm), ecart_barycentre(r, perm))
                if cle_m is None or cle < cle_m:
                    meilleur, cle_m = perm, cle
            rangees[r] = meilleur
        else:
            ameliore = True
            while ameliore:
                ameliore = False
                for i in range(len(ordre) - 1):
                    essai = ordre[:i] + [ordre[i + 1], ordre[i]] + ordre[i + 2:]
                    if locaux(r, essai) < locaux(r, ordre):
                        ordre = essai
                        ameliore = True
                rangees[r] = ordre

    meilleur = {r: list(rangees[r]) for r in rangs}
    cout_m = _total_croisements(rangees, rangs, haut)
    stagnation = 0
    for _ in range(12):
        if cout_m == 0:
            break
        for r in reversed(rangs[:-1]):
            barycentre(r, haut)
        for r in rangs[1:]:
            barycentre(r, bas)
        for r in rangs:
            affiner(r)
        for r in reversed(rangs):
            affiner(r)
        cout = _total_croisements(rangees, rangs, haut)
        if cout < cout_m:
            meilleur = {r: list(rangees[r]) for r in rangs}
            cout_m = cout
            stagnation = 0
        else:
            stagnation += 1
            if stagnation >= 3:
                break
    for r in rangs:
        rangees[r] = meilleur[r]
    if cout_m > 0:
        _ordre_exact(rangees, rangs, haut, cout_m)


def _ordre_exact(rangees, rangs, haut, borne: int,
                 budget: int = BUDGET_EXACT) -> None:
    """Recherche exacte de l'ordre des rangées qui minimise les croisements,
    par séparation et évaluation : les rangées sont fixées de bas en haut,
    une branche est abandonnée dès que ses croisements atteignent ceux du
    meilleur ordre connu. Le premier ordre essayé est l'ordre courant ; un
    ordre n'est retenu que s'il fait strictement mieux. Le nombre d'ordres
    partiels examinés est borné : sur un grand DRD, l'ordre heuristique
    est gardé tel quel s'il n'a pas été amélioré dans ce budget."""
    if any(len(rangees[r]) > 7 for r in rangs):
        return
    perms = [list(itertools.permutations(rangees[r])) for r in rangs]
    meilleur = {"cout": borne, "ordre": None}
    compte = [0]

    def entre(bas_ordre, haut_ordre):
        pos_h = {c: i for i, c in enumerate(haut_ordre)}
        paires = [(i, pos_h[b]) for i, a in enumerate(bas_ordre)
                  for b in haut[a] if b in pos_h]
        total = 0
        for k in range(len(paires)):
            a1, b1 = paires[k]
            for a2, b2 in paires[k + 1:]:
                if (a1 - a2) * (b1 - b2) < 0:
                    total += 1
        return total

    def explorer(i, choisi, cout):
        if compte[0] > budget or cout >= meilleur["cout"]:
            return
        if i == len(rangs):
            meilleur["cout"], meilleur["ordre"] = cout, list(choisi)
            return
        for p in perms[i]:
            compte[0] += 1
            if compte[0] > budget:
                return
            sup = entre(choisi[-1], p) if i else 0
            if cout + sup < meilleur["cout"]:
                choisi.append(p)
                explorer(i + 1, choisi, cout + sup)
                choisi.pop()
                if meilleur["cout"] == 0:
                    return

    if sum(len(x) for x in perms) > budget:
        return
    explorer(0, [], 0)
    if meilleur["ordre"] is not None:
        for r, p in zip(rangs, meilleur["ordre"]):
            rangees[r] = list(p)


# ----------------------------------------------------------------------
# abscisses
# ----------------------------------------------------------------------
def _ecart_entre(a: _Element, b: _Element) -> float:
    if a.noeud is None and b.noeud is None:
        e = ECART_PASSAGES
    elif a.noeud is None or b.noeud is None:
        e = ECART_PASSAGE
    else:
        e = ECART_X
    return a.d + e + b.g


def _abscisses(rangees, rangs, elements, haut, bas) -> Dict[str, float]:
    """Moindres carrés : chaque élément au plus près de la moyenne de ses
    voisins des rangées adjacentes, l'ordre et les écarts étant respectés.
    Les points de passage pèsent davantage, pour garder droites les
    exigences longues."""
    x: Dict[str, float] = {}
    for r in rangs:
        courant = 0.0
        prec = None
        for c in rangees[r]:
            if prec is not None:
                courant += _ecart_entre(elements[prec], elements[c])
            x[c] = courant
            prec = c
    sens = [rangs, list(reversed(rangs))]
    for it in range(40):
        for r in sens[it % 2]:
            ordre = rangees[r]
            desirs, poids = [], []
            for c in ordre:
                v = haut[c] + bas[c]
                if v:
                    desirs.append(sum(x[n] for n in v) / len(v))
                else:
                    desirs.append(x[c])
                poids.append((4.0 if elements[c].noeud is None else 1.0)
                             * max(1, len(v)))
            seps = [_ecart_entre(elements[a], elements[b])
                    for a, b in zip(ordre, ordre[1:])]
            for c, v in zip(ordre, _placer(desirs, poids, seps)):
                x[c] = v
    return {c: round(v, 1) for c, v in x.items()}
