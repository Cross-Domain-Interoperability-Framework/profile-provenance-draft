#!/usr/bin/env python3
"""
PROV-O to the OGC PROV JSON form, with CDIF's typing

Writes a PROV-O record (Turtle, normally a prov-o-hybrid view) as JSON in the form of the OGC PROV
building block: OGC's context, its terms for PROV properties (used, qualifiedUsage, endedAtTime,
...), id and provType on PROV nodes, and IRI strings for references. The output is meant for the
CDIF variant of the OGC schema (tools/ogcProvSchema.py), in which provType is an array that
contains the PROV-O class.

Usage:
    python tools/provOToOgcProv.py SRC.ttl OUT.json [--tree TREE.jsonld] [--root IRI] [--schema SCHEMA.json]

    --tree    the record's JSON-LD tree (tools/rdfToJsonLdTree.py) to start from; written from SRC
              when not given, so the key order follows SRC.
    --root    passed to rdfToJsonLdTree.py when the tree is written here.
    --schema  validate the output against this schema (implementationTesting/ogc-prov/schema.json).

What changes, beyond the form:
- A root with no PROV class (the laboratory-measurement master's metadata description, a
  schema:Dataset about its product) is also a prov:Entity, since the OGC schema takes the root as
  an Entity, Activity or Agent. Every other record's root already is one.
- Every prov:Activity is also a schema:Action, the class whose definition gives it schema:name,
  schema:actionStatus and the other schema.org properties it carries (cdifProv types it so;
  cdifProvToProvO.py leaves it out of the PROV-O views).
- Every entity, activity, agent, plan, role and location that is a blank node gets an id:
  ex:<record>/<kind>/<its schema:name as a slug>, or <kind>-<n> when it has no name. Qualified
  influences (Usage, Association, ...) stay blank.
- A PROV node writes id and provType (@id and @type); any other node keeps @id and @type.
- A prov: property becomes the OGC term for it when the term reads its value the same way
  (an IRI, an xsd:dateTime, or a plain value). References under schema:additionalType and the CDIF
  links the schema checks (dcterms:hasPart, dcterms:isPartOf, schema:hasPart, schema:about,
  schema:distribution, schema:affiliation) are IRI strings too: each is coerced to @id in the
  record's context, and a text value is written {"@value": ...}.

The output is checked: read back with OGC's context (the pinned copy in
implementationTesting/ogc-prov/ogc-bebe60b/), it must be the source graph plus exactly the added
schema:Action types, with each minted id in place of its blank node. The script exits 1 if not,
or if --schema is given and the output does not validate.
"""
import sys, os, re, json, argparse, subprocess, tempfile
import rdflib, rdflib.compare
from rdflib import BNode, URIRef
from pyld import jsonld
rdflib.NORMALIZE_LITERALS = False

HERE = os.path.dirname(os.path.abspath(__file__))
PIN = os.path.join(HERE, '..', 'implementationTesting', 'ogc-prov', 'ogc-bebe60b')
OGC_CONTEXT = 'https://ogcincubator.github.io/bblock-prov-schema/build/annotated/ogc-utils/prov-bundled/context.jsonld'
PROV = 'http://www.w3.org/ns/prov#'
REFS = {OGC_CONTEXT: 'context.jsonld',
        'https://opengeospatial.github.io/bblocks/annotated-schemas/ogc-utils/iri-or-curie/schema.json': 'iri-or-curie.json',
        'https://opengeospatial.github.io/bblocks/annotated-schemas/ogc-utils/json-link/schema.json': 'json-link.json'}
def pinned(url): return json.load(open(os.path.join(PIN, REFS[url]), encoding='utf-8'))

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--tree'); ap.add_argument('--root'); ap.add_argument('--schema')
a = ap.parse_args()

if a.tree:
    tree = json.load(open(a.tree, encoding='utf-8'))
else:
    tmp = os.path.join(tempfile.mkdtemp(), 'tree.jsonld')
    cmd = [sys.executable, os.path.join(HERE, 'rdfToJsonLdTree.py'), a.src, tmp, '--no-reverse'] + (['--root', a.root] if a.root else [])
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    tree = json.load(open(tmp, encoding='utf-8'))
ctx = tree.pop('@context')
assert isinstance(ctx, dict), 'expected one inline @context object'
stem = re.sub(r'^cdif_provenance_', '', os.path.basename(a.src).rsplit('.', 1)[0]).replace('.', '_')

KIND = [('activity', {'Activity'}), ('agent', {'Agent', 'Person', 'Organization', 'SoftwareAgent'}),
        ('plan', {'Plan'}), ('entity', {'Entity', 'Bundle', 'Collection', 'EmptyCollection'}),
        ('role', {'Role'}), ('location', {'Location'})]
def prov_types(n): return {t[5:] for t in n.get('@type', []) if t.startswith('prov:')}
def kind(n):
    pt = prov_types(n)
    return next((k for k, cs in KIND if pt & cs), None)
def nodes(x):
    if isinstance(x, list):
        for v in x: yield from nodes(v)
    elif isinstance(x, dict) and '@value' not in x:
        yield x
        for k, v in x.items():
            if k not in ('@context', '@id', '@type'): yield from nodes(v)

# --- additions: schema:Action on activities, ids for blank PROV nodes
added_types, minted, new_ids = [], {}, []
used_ids = {n['@id'] for n in nodes(tree) if '@id' in n}
def slug(n):
    v = n.get('schema:name')
    v = v[0] if isinstance(v, list) else v
    v = v.get('@value') if isinstance(v, dict) else v
    return re.sub(r'[^a-z0-9]+', '-', v.lower()).strip('-')[:60].rstrip('-') if isinstance(v, str) else None
counter = {}
if not prov_types(tree):                      # the root must be an Entity; a schema:Dataset is one
    tree['@type'].insert(0, 'prov:Entity'); added_types.append((tree, 'prov:Entity'))
for n in nodes(tree):
    k = kind(n)
    if k == 'activity' and 'schema:Action' not in n['@type']:
        n['@type'].append('schema:Action'); added_types.append((n, 'schema:Action'))
    if k and (n.get('@id') is None or n['@id'].startswith('_:')):
        base = f'ex:{stem}/{k}/' + (slug(n) or f'{k}-{counter.setdefault(k, 0) + 1}')
        if not slug(n): counter[k] += 1
        new, i = base, 2
        while new in used_ids: new, i = f'{base}-{i}', i + 1
        used_ids.add(new); new_ids.append(new)
        if '@id' in n: minted[n['@id']] = new
        n['@id'] = new
for n in nodes(tree):                         # a blank node referenced twice had a _: id
    if n.get('@id') in minted: n['@id'] = minted[n['@id']]
assert 'ex' in ctx, 'the minted ids need the ex: prefix'

# --- OGC terms for prov: properties
ogc = pinned(OGC_CONTEXT)['@context']
def iri(t, pfx):
    p, _, l = t.partition(':')
    return pfx[p] + l if p in pfx and not l.startswith('//') else t
ogc_pfx = {k: v for k, v in ogc.items() if isinstance(v, str) and v.endswith(('#', '/'))}
term_for = {}                                  # property IRI -> (term, coercion)
for t, v in ogc.items():
    if t.startswith('@') or ':' in t: continue
    pid = v if isinstance(v, str) else v.get('@id') if isinstance(v, dict) else None
    if pid and not pid.startswith('@'):
        full = iri(pid, ogc_pfx)
        if full.startswith(PROV): term_for.setdefault(full, (t, v.get('@type') if isinstance(v, dict) else None))
tree_pfx = {k: v for k, v in ctx.items() if isinstance(v, str)}
def tree_coercion(k): return ctx[k].get('@type') if isinstance(ctx.get(k), dict) else None
def is_ref(v): return isinstance(v, dict) and set(v) == {'@id'}

# CDIF properties the schema reads as IRI strings, as OGC writes its own references
IRI_KEYS = ('schema:additionalType', 'dcterms:hasPart', 'dcterms:isPartOf', 'schema:hasPart', 'schema:about',
            'schema:distribution', 'schema:affiliation')
renamed = set()
def convert(n):
    prov_node = bool(prov_types(n))
    out = {}
    for k, v in n.items():
        vs = v if isinstance(v, list) else [v]
        if k == '@id': out['id' if prov_node else '@id'] = v; continue
        if k == '@type': out['provType' if prov_node else '@type'] = v; continue
        vs = [convert(x) if isinstance(x, dict) and '@value' not in x and not is_ref(x) else x for x in vs]
        key = k
        hit = term_for.get(iri(k, tree_pfx)) if k.startswith('prov:') else None
        if hit:
            term, coerce = hit
            if coerce == '@id' and all(isinstance(x, dict) and '@value' not in x for x in vs):
                key = term; vs = [x['@id'] if is_ref(x) else x for x in vs]
            elif coerce not in (None, '@id') and coerce == tree_coercion(k) and all(isinstance(x, str) for x in vs):
                key = term
            elif coerce is None and tree_coercion(k) is None:
                key = term
            if key != k: renamed.add(k)
        if k in IRI_KEYS:                    # coerced to @id below: an IRI is a string, text a value object
            vs = [x['@id'] if is_ref(x) else {'@value': x} if isinstance(x, str) else x for x in vs]
        out[key] = vs if isinstance(v, list) else vs[0]
    return out
doc_body = convert(tree)
for k in renamed:                              # a coercion only the renamed key used
    if isinstance(ctx.get(k), dict) and k not in json.dumps(doc_body): del ctx[k]
for k in IRI_KEYS:
    if k in json.dumps(doc_body): ctx[k] = {'@type': '@id'}
doc = {'@context': [OGC_CONTEXT, ctx], **doc_body}
with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(doc, f, indent=2, ensure_ascii=False); f.write('\n')

# --- check: the output reads back as the source plus the additions
def loader(url, options=None):
    if url in REFS: return {'contextUrl': None, 'documentUrl': url, 'document': pinned(url)}
    raise jsonld.JsonLdError(f'not pinned: {url}', 'loading document failed')
nq = jsonld.to_rdf(json.loads(json.dumps(doc)), {'format': 'application/n-quads', 'documentLoader': loader})
g_out = rdflib.Graph().parse(data=nq, format='nquads')
g_src = rdflib.Graph().parse(a.src)
def full(c): return URIRef(iri(c, tree_pfx))
back = rdflib.Graph()
minted_iris = {full(i): BNode() for i in new_ids}
added = {(full(n['@id']), full(t)) for n, t in added_types}
dropped = 0
for s_, p_, o_ in g_out:
    if p_ == rdflib.RDF.type and (s_, o_) in added:
        dropped += 1; continue
    back.add((minted_iris.get(s_, s_), p_, minted_iris.get(o_, o_)))
# pyld writes xsd:double in canonical E-notation ("0.78" -> "7.8E-1"), so doubles compare by value
FLOATS = (rdflib.XSD.double, rdflib.XSD.float)
def by_value(gr):
    o = rdflib.Graph()
    for t in gr:
        o.add(t[:2] + (rdflib.Literal(repr(float(t[2])), datatype=t[2].datatype)
                       if isinstance(t[2], rdflib.Literal) and t[2].datatype in FLOATS else t[2],))
    return o
ok = rdflib.compare.isomorphic(by_value(back), by_value(g_src))
print(f'{a.out}: {len(g_out)} triples = {len(g_src)} from the source + {dropped} added types; '
      f'{len(minted_iris)} ids minted; round trip {"ok" if ok else "FAILED"}')
if dropped != len(added_types): print(f'  expected {len(added_types)} added types'); ok = False
if not ok:
    extra, missing = back - g_src, g_src - back
    for t in list(extra)[:5]: print('  extra  ', t)
    for t in list(missing)[:5]: print('  missing', t)

if a.schema:
    import jsonschema, referencing
    from referencing.jsonschema import DRAFT202012
    reg = referencing.Registry().with_resources(
        (u, referencing.Resource.from_contents(pinned(u), default_specification=DRAFT202012)) for u in REFS if u.endswith('.json'))
    schema = json.load(open(a.schema, encoding='utf-8'))
    v = jsonschema.Draft202012Validator(schema, registry=reg)
    body = {k: x for k, x in doc.items() if k != '@context'}
    if v.is_valid(body):
        print('  schema: valid')
    else:
        ok = False
        print('  schema: INVALID')
        for n in nodes(body):                  # judge each PROV node on its own, for a readable error
            k = kind({'@type': n.get('provType', [])})
            d = {'activity': 'Activity', 'agent': 'Agent', 'plan': 'Plan', 'entity': 'Entity',
                 'role': 'Role', 'location': 'Location'}.get(k)
            if not d: continue
            nv = jsonschema.Draft202012Validator({'$ref': '#/$defs/' + d, '$defs': schema['$defs']}, registry=reg)
            e = jsonschema.exceptions.best_match(nv.iter_errors(n))
            if e: print(f'    {n.get("id")} ({d}): {"/".join(map(str, e.absolute_path))}: {e.message[:200]}')
sys.exit(0 if ok else 1)
