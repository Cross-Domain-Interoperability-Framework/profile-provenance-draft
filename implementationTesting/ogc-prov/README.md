# The OGC PROV JSON form, with CDIF's typing

The PROV-O hybrid views ([`../prov-o-hybrid/`](../prov-o-hybrid/)) written in the JSON form of the OGC
PROV building block ([ogcincubator/bblock-prov-schema](https://github.com/ogcincubator/bblock-prov-schema)).
They are validated against a variant of OGC's bundled schema that types nodes the way CDIF does. The
variant is the proposal in a comment on
[ogcincubator/bblock-prov-schema#12](https://github.com/ogcincubator/bblock-prov-schema/pull/12), with
its "exactly one of Entity, Activity or Agent" option.

This is a trial, not an OGC publication. OGC's schema and context are pinned at `bebe60b`
(30 November 2026) in [`ogc-bebe60b/`](ogc-bebe60b/).

## The schema: `schema.json`

Written by `tools/ogcProvSchema.py` from OGC's `_sources/prov-bundled/schema.json`.
[SCHEMA_CHANGES.md](SCHEMA_CHANGES.md) lists every change, before and after, and which examples
fail without each. In brief:

- **`provType` (`@type`) is an array that contains the node's PROV-O class.** The class is
  written as the OGC context's term (`Entity`) or a `prov:` CURIE (`prov:Entity`).
  - Other classes may sit beside it, such as the schema.org class that defines the node's properties:
    `["prov:Entity", "schema:Dataset"]`, `["prov:Activity", "schema:Action"]`,
    `["prov:Person", "schema:Person"]`.
  - OGC's schema has a single `const`, so it rejects every one of these records.
- **Each node is exactly one of Entity, Activity or Agent.** Its `provType` contains a class of its own
  kind and none of the other two kinds' classes (`not` / `contains`). So the list form's `oneOf`
  still picks one block per item.
  - Entity: `Entity`, `Bundle`, `Plan`, `Collection`, `EmptyCollection`.
  - Activity: `Activity`.
  - Agent: `Agent`, `Person`, `Organization`, `SoftwareAgent`.

  This rule is stricter than PROV-O, which declares only `prov:Activity` and `prov:Entity` disjoint.
  An agent that is also an entity is valid PROV but fails here.
- **PROV-O subclasses go in `provType`**, so they are `rdf:type`s, as PROV-O §3.1 has it.
  - OGC's `prov:type` properties are removed: `entityType`, `activityType`, `agentType` and
    `influenceType`.
  - A type from another vocabulary, such as a CDIF activity concept, goes in `schema:additionalType`.
    That is an IRI string, or text as `{"@value": ...}`; schema.org's range for it is URL or Text.
  - The Collection and EmptyCollection rules now read `provType`.
- **Qualified influences** (Usage, Association, Generation, ...) take the same array form, with no
  exclusion.
- **Roles, plans and locations may be described inline.** `hadRole`, `hadPlan` and `atLocation`
  accept a described node as well as an IRI.
  - OGC's `atLocation` took only an IRI.
  - Its `hadRole` and `hadPlan` already let any single object through, unchecked.
  - Here a described role, plan or location is checked.
  - The node must carry an `id` and its class (`prov:Role`; an Entity with `prov:Plan`;
    `prov:Location`).
  - Usage gains `hadRole`, which OGC lists only on Association and ActivityInfluence.
- **The CDIF links that hold PROV nodes are checked.** OGC's model has no part-whole relation for
  activities, and no link from a metadata record to the entity it describes. Without these links,
  the schema would never see the steps, the parts, or the laboratory-measurement master's whole
  chain.
  - An activity's `dcterms:hasPart` (its steps) and `dcterms:isPartOf` must be activities.
  - An entity's `schema:hasPart`, `schema:about` and `schema:distribution`, and an agent's
    `schema:affiliation`, are checked by `provType`:
    - a value with a `provType` must be exactly one of Entity, Activity or Agent;
    - any other value is accepted, because these schema.org properties range wider than PROV.

```bash
python tools/ogcProvSchema.py implementationTesting/ogc-prov/ogc-bebe60b/prov-bundled-schema.json implementationTesting/ogc-prov/schema.json
```

## The examples

One for each Turtle file in `../prov-o-hybrid/`, including `simple/`. Each is written by
`tools/provOToOgcProv.py`, starting from the hybrid view's JSON-LD tree so that the key order matches:

```bash
python tools/provOToOgcProv.py implementationTesting/prov-o-hybrid/cdif_provenance_workflow.ttl implementationTesting/ogc-prov/cdif_provenance_workflow.json --tree implementationTesting/prov-o-hybrid/cdif_provenance_workflow.jsonld --schema implementationTesting/ogc-prov/schema.json
python tools/provOToOgcProv.py implementationTesting/prov-o-hybrid/simple/simple_dataset_generation.ttl implementationTesting/ogc-prov/simple/simple_dataset_generation.json --schema implementationTesting/ogc-prov/schema.json
```

**The form**
- `@context` is OGC's published context, followed by the record's own prefixes.
  - The record's prefixes include `schema` as `http://schema.org/`. OGC's context binds `schema` to
    `https://schema.org/`, so the later binding has to win, or every schema.org term changes IRI.
  - `schema:additionalType` and the six CDIF links above are coerced to `@id`.
- PROV nodes write `id` and `provType`. Other nodes, such as a `schema:PropertyValue`, keep `@id`
  and `@type`.
- A `prov:` property is written as OGC's term (`used`, `qualifiedUsage`, `endedAtTime`, ...), with
  references as IRI strings. So are references under the coerced CDIF properties.
- Everything else keeps its CURIE: `schema:name`, `dcterms:hasPart`, ...

**What is added to the hybrid view**
- Every activity is also a `schema:Action`, as in cdifProv. `cdifProvToProvO.py` leaves that class
  out of the PROV-O views.
- The laboratory-measurement master's root, `ex:validationMetadata`, a `schema:Dataset` about the
  product, is also a `prov:Entity`. OGC's schema takes the root as an Entity, Activity or Agent, and
  every other record's root already is one.
- Each entity, activity, agent, plan, role or location that is a blank node gets an id:
  `ex:<record>/<kind>/<slug of its schema:name>`.
  - Only the four locations needed one: two in the field sample and two in the
    laboratory measurement from cdifProv.
  - Every role and plan already had an IRI.
  - Qualified influences stay blank.

**The check.** Each output, read back with the pinned context, must give its source Turtle plus
exactly the added types, with each minted id in place of its blank node. Doubles are compared by
value, because pyld writes `0.78` as `7.800000000000000E-01`.

## Results

| record | triples (source + added types) | ids minted | modified schema | OGC's schema | PROV nodes the schema reaches |
|-|-|-|-|-|-|
| climate_profile_v3 | 508 + 14 | 0 | valid | invalid | 70 of 70 (2) |
| ddi_sogreen | 106 + 2 | 0 | valid | invalid | 19 of 19 (19) |
| field_sample | 189 + 4 | 2 | valid | invalid | 30 of 30 (13) |
| lab_protocol | 268 + 5 | 0 | valid | invalid | 42 of 42 (9) |
| lab_protocol.v2 | 269 + 5 | 0 | valid | invalid | 42 of 42 (9) |
| minimal | 63 + 1 | 0 | valid | invalid | 11 of 11 (11) |
| qualitative | 170 + 5 | 0 | valid | invalid | 34 of 34 (34) |
| quantitative.from-cdifprov | 435 + 9 | 2 | valid | invalid | 71 of 71 (16) |
| quantitative (master) | 220 + 8 | 0 | valid | invalid | 54 of 54 (1) |
| workflow | 355 + 5 | 0 | valid | invalid | 40 of 40 (16) |
| simple/simple_dataset_generation | 103 + 3 | 0 | valid | invalid | 26 of 26 (2) |

Every record round-trips. The last column counts the PROV nodes the schema validates. The
figure in brackets is how many it reaches through OGC's own terms alone, without the CDIF links.

**Planted defects.** I planted each of these in the field sample, and the modified schema rejects
all of them:
- an activity without `prov:Activity`;
- an entity that is also `prov:SoftwareAgent`;
- an activity that is also `prov:Entity`;
- a location without an id;
- a role without `prov:Role`;
- a root without `prov:Entity`;
- a used entity with no PROV class;
- `provType` as a string;
- an activity without an id;
- a malformed `endedAtTime`;
- a plan without `prov:Plan`.

The schema also rejects defects planted only where the CDIF links lead:
- a step typed as an entity (field sample);
- a plan without `prov:Plan` inside a step (field sample);
- a used entity with no PROV class in a step (workflow);
- an activity without an id in the master's `schema:about` chain;
- a dataset part that is both entity and activity (climate profile).

An `activityType` left on a node passes. The schema ignores properties it doesn't define, as OGC's
does.
