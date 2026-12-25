# -*- coding: utf-8 -*-
"""
Ajoute au document BPMN 2.0 produit par signavio_bpmn.convertir la partie
graphique (BPMNDiagram) : positions et tailles des formes, tracés des
flux, repris du modèle Signavio. Le document peut alors être affiché par un
outil de dessin BPMN, dont l'interface de bpmn2dmn.

    from signavio_dessin import convertir_avec_dessin
    xml, stats = convertir_avec_dessin(texte_json)
"""
import json
import re
from xml.sax.saxutils import quoteattr

from signavio_bpmn import (ASSOCIATIONS, LANES, PASSERELLES, POOLS, POOLS_FERMES,
                           _ID_OK, _sid, convertir)

DI = ('xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" '
      'xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
      'xmlns:di="http://www.omg.org/spec/DD/20100524/DI"')
ARCS = ("SequenceFlow", "MessageFlow") + ASSOCIATIONS


def _nombre(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def _bornes(forme):
    b = forme.get("bounds") or {}
    ul, lr = b.get("upperLeft") or {}, b.get("lowerRight") or {}
    return _nombre(ul.get("x")), _nombre(ul.get("y")), _nombre(lr.get("x")), _nombre(lr.get("y"))


def _bord(rect, p, voisin):
    """Point où le segment p -> voisin sort du rectangle rect (x, y, l, h),
    quand p est à l'intérieur et voisin à l'extérieur ; sinon p."""
    x, y, w, h = rect
    (px, py), (vx, vy) = p, voisin
    def dedans(a, b):
        return x <= a <= x + w and y <= b <= y + h
    if not dedans(px, py) or dedans(vx, vy):
        return p
    dx, dy = vx - px, vy - py
    t = 1.0
    for d, a, lo, hi in ((dx, px, x, x + w), (dy, py, y, y + h)):
        if d > 0:
            t = min(t, (hi - a) / d)
        elif d < 0:
            t = min(t, (lo - a) / d)
    return px + t * dx, py + t * dy


def convertir_avec_dessin(texte_json):
    modele = json.loads(texte_json) if isinstance(texte_json, str) else texte_json
    xml, stats = convertir(modele)
    ids = set(re.findall(r'\bid="([^"]+)"', xml))
    procs = re.findall(r'<process id="([^"]+)"', xml)

    def ident(rid):
        rid = str(rid or "")
        x = rid if _ID_OK.match(rid) else "id_" + re.sub(r"[^\w.\-]", "_", rid)
        return x if x in ids else None

    # coordonnées absolues : les bornes Signavio sont relatives au parent
    absolu = {}
    formes = {}

    def parcourir(f, ox, oy):
        for c in f.get("childShapes") or []:
            x1, y1, x2, y2 = _bornes(c)
            ax, ay = ox + x1, oy + y1
            absolu[c.get("resourceId")] = (ax, ay, x2 - x1, y2 - y1)
            formes[c.get("resourceId")] = c
            parcourir(c, ax, ay)

    parcourir(modele, 0.0, 0.0)

    source = {}
    for rid, c in formes.items():
        for o in c.get("outgoing") or []:
            r = o.get("resourceId") if isinstance(o, dict) else None
            if r in formes and _sid(formes[r]) in ARCS:
                source.setdefault(r, rid)

    def cible(arc):
        for o in arc.get("outgoing") or []:
            if isinstance(o, dict) and o.get("resourceId") in formes:
                return o.get("resourceId")
        t = arc.get("target")
        return t.get("resourceId") if isinstance(t, dict) and t.get("resourceId") in formes else None

    def centre(rid):
        x, y, w, h = absolu[rid]
        return x + w / 2, y + h / 2

    dessins = []
    for rid, c in formes.items():
        s = _sid(c)
        x, y, w, h = absolu[rid]
        if s in ARCS:
            i = ident(rid)
            if i is None:
                continue
            src, dst = source.get(rid), cible(c)
            d = c.get("dockers") or []
            pts = []
            for k, p in enumerate(d):
                px, py = _nombre(p.get("x")), _nombre(p.get("y"))
                if k == 0 and src in absolu:
                    px, py = absolu[src][0] + px, absolu[src][1] + py
                elif k == len(d) - 1 and dst in absolu:
                    px, py = absolu[dst][0] + px, absolu[dst][1] + py
                pts.append((px, py))
            if len(pts) < 2:
                if src in absolu and dst in absolu:
                    pts = [centre(src), centre(dst)]
                else:
                    continue
            # Signavio accroche les extrémités au centre des formes : on les
            # ramène sur le bord, comme le fait un outil de dessin BPMN
            if src in absolu:
                pts[0] = _bord(absolu[src], pts[0], pts[1])
            if dst in absolu:
                pts[-1] = _bord(absolu[dst], pts[-1], pts[-2])
            dessins.append('<bpmndi:BPMNEdge id=%s bpmnElement=%s>%s</bpmndi:BPMNEdge>' % (
                quoteattr(i + "_di"), quoteattr(i),
                "".join('<di:waypoint x="%.0f" y="%.0f"/>' % p for p in pts)))
            continue
        i = ident(rid)
        if i is None:
            continue
        cible_id = i + "_ref" if s in ("DataObject", "DataStore") else i
        if cible_id not in ids:
            continue
        attrs = ""
        if s in POOLS + POOLS_FERMES + LANES:
            attrs = ' isHorizontal="%s"' % ("false" if "Vertical" in s else "true")
        elif s in ("Subprocess", "EventSubprocess"):
            attrs = ' isExpanded="true"'
        elif s in ("CollapsedSubprocess", "CollapsedEventSubprocess"):
            attrs = ' isExpanded="false"'
        elif s in PASSERELLES and s == "Exclusive_Databased_Gateway":
            attrs = ' isMarkerVisible="true"'
        dessins.append('<bpmndi:BPMNShape id=%s bpmnElement=%s%s>'
                       '<dc:Bounds x="%.0f" y="%.0f" width="%.0f" height="%.0f"/></bpmndi:BPMNShape>' % (
                           quoteattr(cible_id + "_di"), quoteattr(cible_id), attrs, x, y, max(w, 1), max(h, 1)))

    plan = "Collaboration_1" if 'id="Collaboration_1"' in xml else (procs[0] if procs else None)
    if plan is None:
        return xml, stats
    diag = ('<bpmndi:BPMNDiagram id="BPMNDiagram_1"><bpmndi:BPMNPlane id="BPMNPlane_1" bpmnElement=%s>'
            '%s</bpmndi:BPMNPlane></bpmndi:BPMNDiagram>' % (quoteattr(plan), "".join(dessins)))
    xml = xml.replace('targetNamespace="http://bpmn.io/schema/bpmn">',
                      'targetNamespace="http://bpmn.io/schema/bpmn" %s>' % DI, 1)
    xml = xml[: xml.rindex("</definitions>")] + diag + "</definitions>"
    return xml, stats
