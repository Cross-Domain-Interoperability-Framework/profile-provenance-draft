#!/usr/bin/env python3
"""
OGC PROV JSON Schema, with CDIF's typing

Writes a version of the OGC PROV bundled schema (ogcincubator/bblock-prov-schema,
_sources/prov-bundled/schema.json) in which:

- provType (JSON-LD @type) is an array of strings that must contain the node's PROV-O class, written
  as the OGC context's term (Entity) or as a prov: CURIE (prov:Entity). Other classes, such as the
  schema.org class that defines the node's properties, may sit beside it.
- Each item is exactly one of Entity, Activity or Agent: its provType contains a class of its own
  kind and none of the other two. The list form's oneOf keeps working.
- A PROV-O subclass (Plan, Collection, Person, SoftwareAgent, ...) goes in provType too, so it is
  an rdf:type. The prov:type properties (entityType, activityType, agentType, influenceType) are
  removed; a type from another vocabulary goes in schema:additionalType instead.
- A qualified influence's provType contains its class the same way, with no exclusion.
- prov:hadRole, prov:hadPlan and prov:atLocation accept a described role, plan or location, each
  with an id, as well as a reference. Usage gains prov:hadRole, which OGC lists only on Association
  and ActivityInfluence.
- The CDIF links that hold PROV nodes are checked too: an activity's steps (dcterms:hasPart, and
  dcterms:isPartOf) must be activities, and a PROV node under an entity's schema:hasPart,
  schema:about or schema:distribution, or an agent's schema:affiliation, must be exactly one of
  Entity, Activity or Agent. OGC's model has no part-whole relation for activities and no link from
  a metadata record to the entity it describes, so without these the schema would not reach most
  of a CDIF record.

Usage:
    python tools/ogcProvSchema.py OGC_SCHEMA.json OUT.json

The pinned OGC input is implementationTesting/ogc-prov/ogc-bebe60b/prov-bundled-schema.json.
"""
import sys, json, copy

src, out = sys.argv[1], sys.argv[2]
s = json.load(open(src, encoding='utf-8'))
D = s['$defs']

KINDS = {
    'entityClasses': ['Entity', 'Bundle', 'Plan', 'Collection', 'EmptyCollection'],
    'activityClasses': ['Activity'],
    'agentClasses': ['Agent', 'Person', 'Organization', 'SoftwareAgent'],
    'planClasses': ['Plan'],
    'roleClasses': ['Role'],
    'locationClasses': ['Location'],
}
def names(ns): return [v for n in ns for v in (n, 'prov:' + n)]
def cls_ref(k): return {'$ref': '#/$defs/' + k}
def types(contains, description, exclude=()):
    t = {'description': description, 'type': 'array', 'items': {'type': 'string'}, 'minItems': 1,
         'contains': contains}
    if exclude:
        t['not'] = {'contains': {'anyOf': [cls_ref(k) for k in exclude]}}
    t['x-jsonld-id'] = '@type'
    return t

new_defs = {k: {'enum': names(v)} for k, v in KINDS.items()}
text_type = {'type': 'object', 'required': ['@value'], 'additionalProperties': False,
             'properties': {'@value': {'type': 'string'}}}
new_defs['additionalTypes'] = {
    'description': 'Types from vocabularies other than PROV-O, such as concepts: an IRI, or text written {"@value": ...} '
                   '(schema.org\'s range for schema:additionalType is URL or Text, and the context reads a string as an IRI). '
                   'Not a class whose definition says what properties the node has.',
    'oneOf': [{'$ref': '#/$defs/objectref'}, text_type,
              {'type': 'array', 'items': {'anyOf': [{'$ref': '#/$defs/objectref'}, text_type]}}]}
ADDITIONAL = {'$ref': '#/$defs/additionalTypes', 'x-jsonld-id': 'http://schema.org/additionalType',
              'x-jsonld-type': '@id'}
def described(name, classes, description):
    return {'type': 'object', 'description': description, 'required': ['id', 'provType'],
            'properties': {'id': {'$ref': '#/$defs/objectref', 'x-jsonld-id': '@id'},
                           'provType': types(cls_ref(classes), f'The types of this object. Must include prov:{name}; other types may sit beside it.'),
                           'schema:additionalType': ADDITIONAL}}
new_defs['Role'] = described('Role', 'roleClasses', 'A role, described where it is first used.')
new_defs['Location'] = described('Location', 'locationClasses', 'A location, described where it is first used.')
new_defs['Plan'] = {'description': 'A plan: an Entity whose provType includes prov:Plan.',
                    'allOf': [{'$ref': '#/$defs/Entity'},
                              {'properties': {'provType': {'contains': cls_ref('planClasses')}}}]}
def one_or_more(d):
    return {'oneOf': [{'$ref': '#/$defs/objectref'}, {'$ref': '#/$defs/' + d},
                      {'type': 'array', 'items': {'anyOf': [{'$ref': '#/$defs/objectref'}, {'$ref': '#/$defs/' + d}]}}]}
for d in ('Role', 'Plan', 'Location'):
    new_defs[f'oneOrMore{d}sOrRefIds'] = one_or_more(d)
locref = {'oneOf': [{'$ref': '#/$defs/objectref'}, {'$ref': '#/$defs/Location'}]}

# Entity, Activity, Agent: exactly one of the three
MAIN = {'Entity': ('entityClasses', ('activityClasses', 'agentClasses'), 'a PROV-O entity class and no activity or agent class'),
        'Activity': ('activityClasses', ('entityClasses', 'agentClasses'), 'prov:Activity and no entity or agent class'),
        'Agent': ('agentClasses', ('entityClasses', 'activityClasses'), 'a PROV-O agent class and no entity or activity class')}
for name, (own, others, what) in MAIN.items():
    p = D[name]['properties']
    p['provType'] = types(cls_ref(own), f'The types of this object. Must include {what}; other types may sit beside it.', others)
    del p[name.lower() + 'Type']
    p['schema:additionalType'] = ADDITIONAL
    if 'atLocation' in p:
        p['atLocation'] = dict(locref, **{k: v for k, v in p['atLocation'].items() if k.startswith('x-')})

# the collection rules read provType instead of entityType
for rule in D['Entity']['allOf']:
    cond = rule.get('if', {}).get('properties', {}).pop('entityType', None)
    if cond is not None:
        c = next(a['contains']['const'] for a in cond['anyOf'] if 'contains' in a)
        rule['if'] = {'properties': {'provType': {'contains': {'enum': names([c])}}}, 'required': ['provType']}

# qualified influences: provType contains the class; influenceType becomes schema:additionalType
for name, d in D.items():
    for part in [d] + d.get('allOf', []):
        p = part.get('properties', {})
        pt = p.get('provType')
        if pt is None or name in MAIN:
            continue
        cs = [pt['const']] if 'const' in pt else pt['enum']
        p['provType'] = types({'enum': names(cs)}, f'The types of this object. Must include {" or ".join("prov:" + c for c in cs)}; other types may sit beside it.')
        if p.pop('influenceType', None) is not None:
            p['schema:additionalType'] = ADDITIONAL
    p = d.get('properties', {})
    if 'influenceType' in p:          # StartOrEnd has no provType of its own
        del p['influenceType']; p['schema:additionalType'] = ADDITIONAL
    for key, target in (('hadRole', 'Role'), ('hadPlan', 'Plan')):
        if key in p:
            p[key] = dict({'$ref': f'#/$defs/oneOrMore{target}sOrRefIds'}, **{k: v for k, v in p[key].items() if k.startswith('x-')})
D['Usage']['properties']['hadRole'] = dict(D['Association']['properties']['hadRole'])

# the CDIF links that hold PROV nodes, so the schema reaches them: an activity's steps, a dataset's
# parts, distributions and subject, an agent's affiliation. A schema.org value is checked only if it
# is a PROV node (has provType); the range of these properties is wider than PROV.
new_defs['provNodeOrOther'] = {
    'description': 'A value of a schema.org property: a reference, a PROV node (exactly one of Entity, Activity or Agent), or any other object.',
    'anyOf': [{'$ref': '#/$defs/objectref'},
              {'type': 'object', 'if': {'required': ['provType']},
               'then': {'oneOf': [{'$ref': '#/$defs/Entity'}, {'$ref': '#/$defs/Activity'}, {'$ref': '#/$defs/Agent'}]}}]}
new_defs['oneOrMoreProvNodesOrOther'] = {'oneOf': [{'$ref': '#/$defs/provNodeOrOther'},
                                                   {'type': 'array', 'items': {'$ref': '#/$defs/provNodeOrOther'}}]}
def link(ref, iri): return {'$ref': '#/$defs/' + ref, 'x-jsonld-id': iri, 'x-jsonld-type': '@id'}
D['Activity']['properties']['dcterms:hasPart'] = link('oneOrMoreActivitiesOrRefIds', 'http://purl.org/dc/terms/hasPart')
D['Activity']['properties']['dcterms:isPartOf'] = link('oneOrMoreActivitiesOrRefIds', 'http://purl.org/dc/terms/isPartOf')
for prop in ('hasPart', 'about', 'distribution'):
    D['Entity']['properties']['schema:' + prop] = link('oneOrMoreProvNodesOrOther', 'http://schema.org/' + prop)
D['Agent']['properties']['schema:affiliation'] = link('oneOrMoreProvNodesOrOther', 'http://schema.org/affiliation')

D.update(new_defs)
s['description'] = ('Provenance Chain using PROV-O core model supporting both an ID based object graph and nesting. '
                    'CDIF variant: provType is an array that contains the PROV-O class, and each item is exactly one of '
                    'Entity, Activity or Agent; types from other vocabularies go in schema:additionalType.')
s['$comment'] = ('Written by profile-provenance tools/ogcProvSchema.py from ogcincubator/bblock-prov-schema '
                 '_sources/prov-bundled/schema.json at bebe60b. Not an OGC publication.')
s = {k: s[k] for k in ['$schema', 'description', '$comment'] + [k for k in s if k not in ('$schema', 'description', '$comment')]}
json.dump(s, open(out, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)
open(out, 'a', encoding='utf-8', newline='\n').write('\n')

left = [k for k in json.dumps(s).split('"') if k in ('entityType', 'activityType', 'agentType', 'influenceType')]
print(f'wrote {out}; {len(D)} $defs; prov:type properties left: {len(left)}')
