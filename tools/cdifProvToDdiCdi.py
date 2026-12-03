#!/usr/bin/env python3
"""
cdifProv record -> DDI-CDI 1.0 provenance, wrapped in the record's CDIF Core dataset

Writes the record's provenance in the DDI-CDI 1.0 process model
(http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/), following the hand-written DDI-CDI view of
the laboratory-measurement master (implementationTesting/ddi-cdi/cdif_provenance_quantitative.ttl).
The record's CDIF Core part (the root schema:Dataset, its catalog record and everything they reach
without going through prov:wasGeneratedBy) is copied unchanged, except the catalog record's
cdifProvenance conformance claim, since the output is not in the cdifProv form, and a Discovery claim
that only the dropped entity descriptions supported (below). The dataset's prov:wasGeneratedBy points
at the activities, now cdi:Activity.

Usage:
    python tools/cdifProvToDdiCdi.py RECORD.json OUT.ttl [--keep-entities]

    --keep-entities  keep the record's own (schema.org) description of each input, output, instrument
            and agent, which DDI-CDI has no link to (implementationTesting/ddi-cdi/README.md). In a
            JSON-LD tree the inputs and outputs then go in the root's @included.

The mapping:
- Each activity in the dataset's prov:wasGeneratedBy is a cdi:Activity, and a prov:Activity as CDIF
  Core requires of a prov:wasGeneratedBy value, with cdi:Activity-name, cdi:Activity-description and
  cdi:Activity-standardModelMapping (prov:Activity).
- Its plan (schema:actionProcess) is its internal control logic (cdi:Activity_hasInternal_ControlLogic),
  on the plan's own node: a cdi:Sequence when the HowTo has steps, else a cdi:ControlLogic. Each HowTo
  step is a cdi:Step of the activity (cdi:Activity_has_Step; cdi:Step_hasSubStep_Step under a step),
  placed in the sequence by its schema:position. A step's own plan is mapped the same way.
- What an activity used (schema:object; a schema:instrument that is neither an instrument nor software,
  such as a reagent or a tool) and produced (schema:result) are cdi:Activity-entityUsed and
  cdi:Activity-entityProduced, each a cdi:Reference holding the entity's IRI.
- Agents (schema:agent, schema:participant, a schema:Role unwrapped) are cdi:ProcessingAgents that
  cdi:ProcessingAgent_performs_Activity it: a person is also a cdi:Individual, an organization a
  cdi:Organization. An instrument (Wikidata Q3099911) or software (Q7397) is a cdi:Machine and a
  cdi:ProcessingAgent, as DDI-CDI defines a machine ("mechanism or computer program used to perform
  an act"), with its CDIF kind term and schema.org class kept.
- The control logic that directs an agent informs it (cdi:ControlLogic_informs_ProcessingAgent): the
  activity's own, else its nearest ancestor's. So the agents hang under the activity in a tree
  without @reverse.
- Data flow between the steps of one control logic: when a step produces what a later step uses,
  the first produces a cdi:Parameter, the second receives one, each bound to the entity
  (cdi:Parameter-entityBound), and a cdi:InformationFlowDefinition in the control logic joins them.
- CDIF typing, as in the master: each activity's and step's schema:additionalType.

Not carried over, because DDI-CDI has no place for them on an activity: times, status, location,
parameter values (schema:additionalProperty), errors, agent roles and identifiers. The entities
themselves are not described: a cdi:Reference holds an IRI as a literal (cdi:Reference-uri), not a
link, so an input's or output's own description has nowhere to hang unless the Core part has it. A
Discovery claim resting only on such a description (an input dataset's schema:variableMeasured) is
dropped with it.
"""
import sys, argparse
import rdflib
from rdflib import BNode, Literal, URIRef
from rdflib.namespace import RDF, XSD

CDI = rdflib.Namespace('http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/')
S = rdflib.Namespace('http://schema.org/')
PROV = rdflib.Namespace('http://www.w3.org/ns/prov#')
DCAT = rdflib.Namespace('http://www.w3.org/ns/dcat#')
WD = rdflib.Namespace('https://www.wikidata.org/entity/')
DCT = rdflib.Namespace('http://purl.org/dc/terms/')
CDIF_PROVENANCE = 'https://w3id.org/cdif/provenance/'   # this is not the cdifProv form: its claim is dropped
CDIF_DISCOVERY = 'https://w3id.org/cdif/discovery/'
DISCOVERY_MARKERS = {S.measurementTechnique, S.variableMeasured, S.spatialCoverage, S.temporalCoverage,
                     URIRef('http://www.w3.org/ns/dqv#hasQualityMeasurement')}
MACHINE_KINDS = {WD.Q3099911, WD.Q7397}           # instrument, software
MACHINE_CLASSES = {S.Product, S.SoftwareApplication}


def run(src, keep_entities=False):
    g = rdflib.Graph().parse(src, format='json-ld')
    is_record = lambda n: (n, S.additionalType, DCAT.CatalogRecord) in g
    roots = [d for d in g.subjects(RDF.type, S.Dataset) if not is_record(d) and (d, PROV.wasGeneratedBy, None) in g]
    if len(roots) != 1:
        sys.exit(f'{src}: expected one schema:Dataset with prov:wasGeneratedBy, found {len(roots)}')
    root = roots[0]
    o = rdflib.Graph()
    for pfx, ns in g.namespaces():
        o.bind(pfx, ns)
    for pfx, ns in (('cdi', CDI), ('wd', WD), ('schema', S), ('xsd', XSD)):
        o.bind(pfx, ns, replace=True)

    # The CDIF Core part: everything the dataset (and its catalog record) reaches without prov:wasGeneratedBy
    core, todo = set(), [root] + [r for r in g.subjects(S.about, root) if is_record(r)]
    while todo:
        n = todo.pop()
        if n in core: continue
        core.add(n)
        todo += [x for p, x in g.predicate_objects(n) if p != PROV.wasGeneratedBy and not isinstance(x, Literal)]
    for s, p, x in g:
        if s in core and p != PROV.wasGeneratedBy and not (p == DCT.conformsTo and str(x).startswith(CDIF_PROVENANCE)):
            o.add((s, p, x))

    def name_node(text, cls=CDI.ObjectName):
        b = BNode(); o.add((b, RDF.type, cls)); o.add((b, CDI['ObjectName-name'], Literal(str(text))))
        return b

    def reference(e):
        b = BNode(); o.add((b, RDF.type, CDI.Reference))
        o.add((b, CDI['Reference-uri'], Literal(str(e), datatype=XSD.anyURI)))
        return b

    side, starts = set(), set()        # the activity side (activities, plans, roles); what it points at
    def agents_of(a):
        for p in (S.agent, S.participant):
            for x in g.objects(a, p):
                if (x, RDF.type, S.Role) in g:
                    side.add(x)
                    yield from (y for q in (S.agent, S.participant) for y in g.objects(x, q))
                else:
                    yield x

    def is_machine(i):
        return any(k in MACHINE_KINDS for k in g.objects(i, S.additionalType))

    described = set()
    def agent(x, a):
        o.add((x, CDI.ProcessingAgent_performs_Activity, a))
        if x in described: return
        described.add(x); o.add((x, RDF.type, CDI.ProcessingAgent))
        nm = g.value(x, S.name)
        if is_machine(x):
            o.add((x, RDF.type, CDI.Machine))
            if nm: o.add((x, CDI['Machine-name'], name_node(nm)))
            for t in g.objects(x, RDF.type):
                if t in MACHINE_CLASSES: o.add((x, RDF.type, t))
            for k in g.objects(x, S.additionalType):
                if k in MACHINE_KINDS: o.add((x, S.additionalType, k))
        elif (x, RDF.type, S.Organization) in g:
            o.add((x, RDF.type, CDI.Organization))
            if nm: o.add((x, CDI['Organization-organizationName'], name_node(nm, CDI.OrganizationName)))
        else:
            o.add((x, RDF.type, CDI.Individual))
            n = BNode(); o.add((n, RDF.type, CDI.IndividualName)); o.add((x, CDI['Individual-individualName'], n))
            parts = {CDI['IndividualName-firstGiven']: g.value(x, S.givenName),
                     CDI['IndividualName-lastFamily']: g.value(x, S.familyName),
                     CDI['IndividualName-prefix']: g.value(x, S.honorificPrefix)}
            if parts[CDI['IndividualName-firstGiven']] or parts[CDI['IndividualName-lastFamily']]:
                for p, v in parts.items():
                    if v: o.add((n, p, Literal(str(v))))
            elif nm:
                i, ls = BNode(), BNode()
                o.add((n, CDI['IndividualName-fullName'], i)); o.add((i, RDF.type, CDI.InternationalString))
                o.add((i, CDI['InternationalString-languageSpecificString'], ls)); o.add((ls, RDF.type, CDI.LanguageString))
                o.add((ls, CDI['LanguageString-content'], Literal(str(nm))))

    def position(st):
        v = g.value(st, S.position)
        try: return float(v)
        except (TypeError, ValueError): return float('inf')

    def activity(a, top, logic_above):
        side.add(a); side.update(g.objects(a, S.actionProcess))
        starts.update(x for p in (S.object, S.result, S.instrument) for x in g.objects(a, p))
        o.add((a, RDF.type, CDI.Activity if top else CDI.Step))
        if top: o.add((a, RDF.type, PROV.Activity))         # CDIF Core: a prov:wasGeneratedBy value is a prov:Activity
        nm = g.value(a, S.name)
        desc = g.value(a, S.description) or g.value(a, S.text)
        if nm: o.add((a, CDI['Activity-name'], name_node(nm)))
        if desc: o.add((a, CDI['Activity-description'], Literal(str(desc))))
        if top:
            o.add((a, CDI['Activity-standardModelMapping'], reference(PROV.Activity)))
        for k in g.objects(a, S.additionalType):
            o.add((a, S.additionalType, k))
        for e in g.objects(a, S.object):
            o.add((a, CDI['Activity-entityUsed'], reference(e)))
        machines = []
        for i in g.objects(a, S.instrument):
            if is_machine(i): machines.append(i)
            else: o.add((a, CDI['Activity-entityUsed'], reference(i)))
        for e in g.objects(a, S.result):
            o.add((a, CDI['Activity-entityProduced'], reference(e)))
        logics = list(g.objects(a, S.actionProcess))
        for h in logics:
            steps = sorted(g.objects(h, S.step), key=position)
            o.add((a, CDI.Activity_hasInternal_ControlLogic, h))
            o.add((h, RDF.type, CDI.Sequence if steps else CDI.ControlLogic))
            if g.value(h, S.name): o.add((h, CDI['ControlLogic-name'], name_node(g.value(h, S.name))))
            if g.value(h, S.description): o.add((h, CDI['ControlLogic-description'], Literal(str(g.value(h, S.description)))))
            for n, st in enumerate(steps, 1):
                o.add((a, CDI.Activity_has_Step if top else CDI.Step_hasSubStep_Step, st))
                sp = BNode(); o.add((h, CDI.Sequence_has_SequencePosition, sp)); o.add((sp, RDF.type, CDI.SequencePosition))
                pv = position(st)
                o.add((sp, CDI['SequencePosition-value'], Literal(int(pv) if pv != float('inf') else n)))
                o.add((sp, CDI.SequencePosition_indexes_Activity, st))
                activity(st, False, h)
            flows(h, steps)
        logic = logics[0] if logics else logic_above
        for x in list(agents_of(a)) + machines:
            starts.add(x); agent(x, a)
            if logic is not None: o.add((logic, CDI.ControlLogic_informs_ProcessingAgent, x))

    def flows(h, steps):
        params = {}
        def param(st, e, way):
            if (st, e, way) not in params:
                p = URIRef(f'{st}-{way}{sum(1 for k in params if k[0] == st and k[2] == way) + 1}') if isinstance(st, URIRef) else BNode()
                params[(st, e, way)] = p
                o.add((p, RDF.type, CDI.Parameter)); o.add((p, CDI['Parameter-entityBound'], reference(e)))
                o.add((st, CDI.Step_produces_Parameter if way == 'out' else CDI.Step_receives_Parameter, p))
            return params[(st, e, way)]
        for i, s1 in enumerate(steps):
            for e in g.objects(s1, S.result):
                for s2 in steps[i + 1:]:
                    if (s2, S.object, e) in g or ((s2, S.instrument, e) in g and not is_machine(e)):
                        f = BNode(); o.add((h, CDI.ControlLogic_has_InformationFlowDefinition, f))
                        o.add((f, RDF.type, CDI.InformationFlowDefinition))
                        o.add((f, CDI.InformationFlowDefinition_from_Parameter, param(s1, e, 'out')))
                        o.add((f, CDI.InformationFlowDefinition_to_Parameter, param(s2, e, 'in')))

    for a in g.objects(root, PROV.wasGeneratedBy):
        o.add((root, PROV.wasGeneratedBy, a))
        activity(a, True, None)

    # --keep-entities: the record's own description of each input, output, instrument and agent, as it is
    # (in a tree, an input or output goes in @included: nothing in DDI-CDI links to it)
    if keep_entities:
        seen, todo = set(), list(starts)
        while todo:
            n = todo.pop()
            if n in seen or n in side or n in core: continue
            seen.add(n)
            for p, x in g.predicate_objects(n):
                o.add((n, p, x))
                if not isinstance(x, Literal): todo.append(x)

    # A Discovery claim can rest on an input or output dataset's description, which is not carried over.
    # Keep it only if a dataset left here still has a Discovery property (the presence test in
    # metadataBuildingBlocks cdifDiscovery/conformance.json).
    if not any((d, p, None) in o for d in o.subjects(RDF.type, S.Dataset) if not (d, S.additionalType, DCAT.CatalogRecord) in o
               for p in DISCOVERY_MARKERS):
        for r, v in list(o.subject_objects(DCT.conformsTo)):
            if str(v).startswith(CDIF_DISCOVERY): o.remove((r, DCT.conformsTo, v))
    return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('record'); ap.add_argument('out')
    ap.add_argument('--keep-entities', action='store_true',
                    help="keep the record's descriptions of inputs, outputs, instruments and agents")
    a = ap.parse_args()
    o = run(a.record, a.keep_entities)
    o.serialize(a.out, format='turtle', encoding='utf-8')
    print(f'{a.out}: {len(o)} triples')
