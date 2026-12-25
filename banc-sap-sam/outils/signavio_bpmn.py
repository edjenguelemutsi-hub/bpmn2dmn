# -*- coding: utf-8 -*-
"""
Conversion d'un modèle SAP-SAM (JSON Signavio, jeu de formes BPMN 2.0)
en document BPMN 2.0 XML lisible par bpmn2dmn.

Correspondances retenues : celles de l'export BPMN 2.0 de Signavio.
  Task (tasktype)              -> userTask, businessRuleTask, serviceTask, ...
  CollapsedSubprocess          -> subProcess sans contenu (activité)
  Subprocess, EventSubprocess  -> subProcess avec son contenu
  passerelles, événements      -> élément BPMN du même nom
  événement accroché à une     -> boundaryEvent (attachedToRef)
  activité
  DataObject, DataStore        -> dataObject + dataObjectReference,
                                  dataStore + dataStoreReference
  association orientée entre   -> dataInputAssociation ou
  une donnée et une activité      dataOutputAssociation
  autre association            -> association
  TextAnnotation               -> textAnnotation
  Pool, Lane                   -> participant + process, laneSet
  SequenceFlow, MessageFlow    -> sequenceFlow (avec condition), messageFlow
"""
import json
import re
from xml.sax.saxutils import escape, quoteattr

NS = "http://www.omg.org/spec/BPMN/20100524/MODEL"

TYPES_TACHE = {
    "User": "userTask", "Business Rule": "businessRuleTask",
    "Service": "serviceTask", "Send": "sendTask", "Receive": "receiveTask",
    "Manual": "manualTask", "Script": "scriptTask",
}
PASSERELLES = {
    "Exclusive_Databased_Gateway": "exclusiveGateway",
    "ParallelGateway": "parallelGateway",
    "InclusiveGateway": "inclusiveGateway",
    "EventbasedGateway": "eventBasedGateway",
    "ComplexGateway": "complexGateway",
}
DEFINITIONS = [
    ("ParallelMultiple", "multiple"), ("Multiple", "multiple"),
    ("Message", "message"), ("Timer", "timer"), ("Conditional", "conditional"),
    ("Signal", "signal"), ("Escalation", "escalation"), ("Error", "error"),
    ("Link", "link"), ("Compensation", "compensate"), ("Cancel", "cancel"),
    ("Terminate", "terminate"),
]
POOLS = ("Pool", "VerticalPool")
POOLS_FERMES = ("CollapsedPool", "CollapsedVerticalPool")
LANES = ("Lane", "VerticalLane")
ASSOCIATIONS = ("Association_Undirected", "Association_Unidirectional",
                "Association_Bidirectional")


class ModeleIgnore(Exception):
    pass


def _sid(forme):
    return (forme.get("stencil") or {}).get("id") or ""


def _nom(forme):
    p = forme.get("properties") or {}
    v = p.get("name")
    if v is None or isinstance(v, (dict, list)):
        return ""
    return re.sub(r"\s+", " ", _CTRL.sub("", str(v))).strip()


_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")
_ID_OK = re.compile(r"^[A-Za-z_][\w.\-]*$")


def _ident(rid, deja):
    rid = str(rid or "")
    if rid in deja:
        return deja[rid]
    x = rid if _ID_OK.match(rid) else "id_" + re.sub(r"[^\w.\-]", "_", rid)
    while x in deja.values():
        x += "_"
    deja[rid] = x
    return x


def _definition_evenement(sid):
    for cle, d in DEFINITIONS:
        if cle in sid:
            return d
    return None


def table_remplie(forme):
    """Vrai si la tâche porte une table de décision Signavio réellement
    remplie (un en-tête ou une cellule de règle non vide)."""
    v = (forme.get("properties") or {}).get("decision")
    if v in (None, "", "None") or isinstance(v, list):
        return False
    try:
        d = json.loads(v) if isinstance(v, str) else v
    except ValueError:
        return False
    for t in d.get("decisionLogic") or []:
        if not isinstance(t, dict) or t.get("type") != "decisiontable":
            continue
        data = t.get("data") or {}
        champs = ((data.get("metaData") or {}).get("fields")) or []
        if any(str(c.get("header") or "").strip() for c in champs if isinstance(c, dict)):
            return True
        for r in data.get("rules") or []:
            if isinstance(r, dict) and any(str(x).strip() for x in r.values()):
                return True
    return False


def convertir(texte_json):
    """Document BPMN 2.0 XML (str) et statistiques de conversion (dict)."""
    modele = json.loads(texte_json) if isinstance(texte_json, str) else texte_json
    formes = []           # (forme, parent, pool, sous_processus)

    def parcourir(f, parent, pool, sp):
        for c in f.get("childShapes") or []:
            s = _sid(c)
            formes.append((c, parent, pool, sp))
            pool_c = c if s in POOLS else pool
            sp_c = c if s in ("Subprocess", "EventSubprocess") else sp
            parcourir(c, c, pool_c, sp_c)

    parcourir(modele, None, None, None)
    if not formes:
        raise ModeleIgnore("modèle vide")

    ids = {}
    par_id = {}
    for c, parent, pool, sp in formes:
        par_id[c.get("resourceId")] = (c, parent, pool, sp)

    def ident(rid):
        return _ident(rid, ids)

    # sources : un arc (flux, association) est la cible du « outgoing » de sa source
    source_de = {}
    attaches = {}          # événement -> activité porteuse
    for c, _, _, _ in formes:
        for o in c.get("outgoing") or []:
            cible = o.get("resourceId") if isinstance(o, dict) else None
            if cible not in par_id:
                continue
            sc = _sid(par_id[cible][0])
            s = _sid(c)
            if sc in ("SequenceFlow", "MessageFlow") or sc in ASSOCIATIONS:
                source_de.setdefault(cible, c.get("resourceId"))
            elif "Event" in sc and (s == "Task" or "Subprocess" in s):
                attaches[cible] = c.get("resourceId")

    def cible_de(arc):
        for o in arc.get("outgoing") or []:
            if isinstance(o, dict) and o.get("resourceId") in par_id:
                return o.get("resourceId")
        t = arc.get("target")
        if isinstance(t, dict) and t.get("resourceId") in par_id:
            return t.get("resourceId")
        return None

    def est_activite(s):
        return s == "Task" or "Subprocess" in s

    def est_noeud(s):
        return est_activite(s) or s in PASSERELLES or "Event" in s

    def est_donnee(s):
        return s in ("DataObject", "DataStore")

    # contenu de chaque conteneur (pool ou sous-processus), par resourceId
    conteneurs = {}        # rid du conteneur (None = processus par défaut) -> liste
    def conteneur(entree):
        c, parent, pool, sp = entree
        if sp is not None:
            return sp.get("resourceId")
        if pool is not None:
            return pool.get("resourceId")
        return None

    stats = {"activites": 0, "taches_typees": 0, "flux": 0, "associations_donnees": 0,
             "conditions": 0, "ignores": 0}
    elements = {}          # conteneur -> [xml]
    artefacts = {}         # processus -> [xml] (annotations, associations)
    defaut = {}            # passerelle -> flux par défaut
    flux_sortants = {}
    entrees_donnees = {}   # activité -> [xml]

    flux_seq = []
    flux_msg = []
    assoc = []
    for entree in formes:
        c = entree[0]
        s = _sid(c)
        rid = c.get("resourceId")
        if s == "SequenceFlow":
            flux_seq.append(entree)
        elif s == "MessageFlow":
            flux_msg.append(entree)
        elif s in ASSOCIATIONS:
            assoc.append(entree)

    def processus_de(rid):
        """Pool (ou None) d'un nœud, en remontant les sous-processus."""
        e = par_id.get(rid)
        if e is None:
            return None
        return e[2].get("resourceId") if e[2] is not None else None

    for ent in flux_seq:
        c = ent[0]
        rid = c.get("resourceId")
        s, t = source_de.get(rid), cible_de(c)
        if s is None or t is None:
            stats["ignores"] += 1
            continue
        p = c.get("properties") or {}
        expr = p.get("conditionexpression")
        expr = "" if expr in (None, "None") or isinstance(expr, (dict, list)) else str(expr).strip()
        xml = "<sequenceFlow id=%s sourceRef=%s targetRef=%s%s>" % (
            quoteattr(ident(rid)), quoteattr(ident(s)), quoteattr(ident(t)),
            (" name=" + quoteattr(_nom(c))) if _nom(c) else "")
        if expr and str(p.get("conditiontype", "")) != "Default":
            xml += "<conditionExpression>%s</conditionExpression>" % escape(expr)
            stats["conditions"] += 1
        xml += "</sequenceFlow>"
        if str(p.get("conditiontype", "")) == "Default":
            defaut[s] = ident(rid)
        cont = conteneur(par_id[s])
        elements.setdefault(cont, []).append(xml)
        stats["flux"] += 1

    for ent in assoc:
        c = ent[0]
        rid = c.get("resourceId")
        s, t = source_de.get(rid), cible_de(c)
        if s is None or t is None:
            stats["ignores"] += 1
            continue
        ss, st = _sid(par_id[s][0]), _sid(par_id[t][0])
        oriente = _sid(c) == "Association_Unidirectional"
        if oriente and est_donnee(ss) and (est_activite(st) or "Event" in st):
            entrees_donnees.setdefault(t, []).append(
                "<dataInputAssociation id=%s><sourceRef>%s</sourceRef></dataInputAssociation>"
                % (quoteattr(ident(rid)), escape(ident(s) + "_ref")))
            stats["associations_donnees"] += 1
        elif oriente and est_donnee(st) and (est_activite(ss) or "Event" in ss):
            entrees_donnees.setdefault(s, []).append(
                "<dataOutputAssociation id=%s><targetRef>%s</targetRef></dataOutputAssociation>"
                % (quoteattr(ident(rid)), escape(ident(t) + "_ref")))
            stats["associations_donnees"] += 1
        else:
            def ref(x):
                return ident(x) + ("_ref" if est_donnee(_sid(par_id[x][0])) else "")
            cont = processus_de(s) if processus_de(s) is not None else processus_de(t)
            artefacts.setdefault(cont, []).append(
                "<association id=%s sourceRef=%s targetRef=%s/>"
                % (quoteattr(ident(rid)), quoteattr(ref(s)), quoteattr(ref(t))))

    # une donnée ou une annotation dessinée hors de tout pool, quand le
    # modèle a des pools, rejoint le conteneur de l'activité qu'elle relie
    # (l'export Signavio la place de même dans le processus de cette activité)
    a_des_pools = any(_sid(c) in POOLS for c, _, _, _ in formes)
    rattache = {}
    if a_des_pools:
        for ent in assoc:
            c = ent[0]
            s, t = source_de.get(c.get("resourceId")), cible_de(c)
            if s is None or t is None:
                continue
            for x, y in ((s, t), (t, s)):
                ex, ey = par_id[x], par_id[y]
                if ex[2] is None and ex[3] is None and _sid(ex[0]) in ("DataObject", "DataStore", "TextAnnotation") \
                        and est_noeud(_sid(ey[0])) and conteneur(ey) is not None:
                    rattache.setdefault(x, processus_de(y) if _sid(ex[0]) == "TextAnnotation" else conteneur(ey))

    declarations = []
    sous_proc = {}
    for ent in formes:
        c, parent, pool, sp = ent
        s = _sid(c)
        rid = c.get("resourceId")
        i = ident(rid)
        nom = _nom(c)
        attr_nom = (" name=" + quoteattr(nom)) if nom else ""
        cont = rattache.get(rid, conteneur(ent))
        dedans = "".join(entrees_donnees.get(rid, []))
        if s == "Task":
            tt = str((c.get("properties") or {}).get("tasktype", "None"))
            balise = TYPES_TACHE.get(tt, "task")
            if balise != "task":
                stats["taches_typees"] += 1
            if table_remplie(c):
                stats.setdefault("ids_table", []).append(i)
            elements.setdefault(cont, []).append("<%s id=%s%s>%s</%s>" % (balise, quoteattr(i), attr_nom, dedans, balise))
            stats["activites"] += 1
        elif s in ("CollapsedSubprocess", "CollapsedEventSubprocess"):
            trig = ' triggeredByEvent="true"' if "Event" in s else ""
            elements.setdefault(cont, []).append("<subProcess id=%s%s%s>%s</subProcess>" % (quoteattr(i), attr_nom, trig, dedans))
            stats["activites"] += 1
        elif s in ("Subprocess", "EventSubprocess"):
            sous_proc[rid] = (cont, i, attr_nom, ' triggeredByEvent="true"' if "Event" in s else "", dedans)
        elif s in PASSERELLES:
            d = defaut.get(rid)
            elements.setdefault(cont, []).append("<%s id=%s%s%s/>" % (
                PASSERELLES[s], quoteattr(i), attr_nom, (" default=" + quoteattr(d)) if d else ""))
        elif "Event" in s:
            d = _definition_evenement(s)
            corps = ("<%sEventDefinition/>" % d) if d else ""
            if rid in attaches:
                balise = "boundaryEvent"
                cont = conteneur(par_id[attaches[rid]])
                extra = " attachedToRef=%s" % quoteattr(ident(attaches[rid]))
            elif s.startswith("Start"):
                balise, extra = "startEvent", ""
            elif s.startswith("End"):
                balise, extra = "endEvent", ""
            elif "Throwing" in s:
                balise, extra = "intermediateThrowEvent", ""
            else:
                balise, extra = "intermediateCatchEvent", ""
            elements.setdefault(cont, []).append("<%s id=%s%s%s>%s%s</%s>" % (
                balise, quoteattr(i), attr_nom, extra, dedans, corps, balise))
        elif s == "DataObject":
            elements.setdefault(cont, []).append(
                "<dataObject id=%s%s/><dataObjectReference id=%s%s dataObjectRef=%s/>"
                % (quoteattr(i), attr_nom, quoteattr(i + "_ref"), attr_nom, quoteattr(i)))
        elif s == "DataStore":
            declarations.append("<dataStore id=%s%s/>" % (quoteattr(i), attr_nom))
            elements.setdefault(cont, []).append(
                "<dataStoreReference id=%s%s dataStoreRef=%s/>" % (quoteattr(i + "_ref"), attr_nom, quoteattr(i)))
        elif s == "TextAnnotation":
            p = c.get("properties") or {}
            txt = p.get("text") or p.get("name") or ""
            txt = "" if isinstance(txt, (dict, list)) else _CTRL.sub("", str(txt))
            artefacts.setdefault(rattache.get(rid, pool.get("resourceId") if pool is not None else None), []).append(
                "<textAnnotation id=%s><text>%s</text></textAnnotation>" % (quoteattr(i), escape(txt)))

    def contenu(cont):
        morceaux = list(elements.get(cont, []))
        for rid, (parent_cont, i, attr_nom, trig, dedans) in sous_proc.items():
            if parent_cont == cont:
                morceaux.append("<subProcess id=%s%s%s>%s%s</subProcess>" % (
                    quoteattr(i), attr_nom, trig, dedans, contenu(rid)))
        return "".join(morceaux)

    def lanes_de(pool_rid):
        """laneSet : chaque nœud est rattaché à tous les couloirs qui l'englobent."""
        sortie = []
        for c, parent, pool, sp in formes:
            if _sid(c) not in LANES:
                continue
            if (pool.get("resourceId") if pool is not None else None) != pool_rid:
                continue
            refs = []
            def descendre(f):
                for x in f.get("childShapes") or []:
                    if est_noeud(_sid(x)):
                        refs.append(ident(x.get("resourceId")))
                    descendre(x)
            descendre(c)
            sortie.append("<lane id=%s%s>%s</lane>" % (
                quoteattr(ident(c.get("resourceId"))),
                (" name=" + quoteattr(_nom(c))) if _nom(c) else "",
                "".join("<flowNodeRef>%s</flowNodeRef>" % escape(r) for r in refs)))
        return ("<laneSet id=%s>%s</laneSet>" % (quoteattr("ls_" + str(len(ids))), "".join(sortie))) if sortie else ""

    processus = []
    participants = []
    pools = [c for c, _, _, _ in formes if _sid(c) in POOLS]
    n = 0
    for p in pools:
        n += 1
        pid = "Process_%d" % n
        prid = p.get("resourceId")
        processus.append("<process id=%s%s isExecutable=\"false\">%s%s%s</process>" % (
            quoteattr(pid), (" name=" + quoteattr(_nom(p))) if _nom(p) else "",
            lanes_de(prid), contenu(prid), "".join(artefacts.get(prid, []))))
        participants.append("<participant id=%s%s processRef=%s/>" % (
            quoteattr(ident(prid)), (" name=" + quoteattr(_nom(p))) if _nom(p) else "", quoteattr(pid)))
    hors = contenu(None)
    if hors or artefacts.get(None):
        n += 1
        processus.append("<process id=%s isExecutable=\"false\">%s%s%s</process>" % (
            quoteattr("Process_%d" % n), lanes_de(None), hors, "".join(artefacts.get(None, []))))
    for c, _, _, _ in formes:
        if _sid(c) in POOLS_FERMES:
            participants.append("<participant id=%s%s/>" % (
                quoteattr(ident(c.get("resourceId"))), (" name=" + quoteattr(_nom(c))) if _nom(c) else ""))
    messages = []
    for ent in flux_msg:
        c = ent[0]
        s, t = source_de.get(c.get("resourceId")), cible_de(c)
        if s is None or t is None:
            continue
        messages.append("<messageFlow id=%s sourceRef=%s targetRef=%s/>" % (
            quoteattr(ident(c.get("resourceId"))), quoteattr(ident(s)), quoteattr(ident(t))))
    collab = ""
    if participants:
        collab = "<collaboration id=\"Collaboration_1\">%s%s</collaboration>" % ("".join(participants), "".join(messages))
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<definitions xmlns="%s" id="Definitions_1" targetNamespace="http://bpmn.io/schema/bpmn">%s%s%s</definitions>'
           % (NS, "".join(declarations), collab, "".join(processus)))
    return xml, stats
