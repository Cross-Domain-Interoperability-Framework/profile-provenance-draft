# Changes to the OGC PROV schema

[`schema.json`](schema.json) is OGC's bundled PROV schema with the changes below. The original is
`_sources/prov-bundled/schema.json` in
[ogcincubator/bblock-prov-schema](https://github.com/ogcincubator/bblock-prov-schema) at `bebe60b`
(30 November 2026), pinned in [`ogc-bebe60b/prov-bundled-schema.json`](ogc-bebe60b/prov-bundled-schema.json).
`tools/ogcProvSchema.py` applies the changes; rerun it rather than editing `schema.json`:

```bash
python tools/ogcProvSchema.py implementationTesting/ogc-prov/ogc-bebe60b/prov-bundled-schema.json implementationTesting/ogc-prov/schema.json
```

The changes fall into three groups:

- **Changes the examples need.** Without them, examples fail. Each was tested by undoing it alone
  and revalidating the 11 examples.
- **Changes that make the schema check more.** The examples pass without them, but parts of each
  record then go unchecked.
- **Tidying** that follows from the first two.

## Summary

| # | change | OGC at `bebe60b` | this schema | examples that fail without it |
|-|-|-|-|-|
| 1 | `provType` is an array that contains the PROV class | a single `const` (`"Entity"`, `"Usage"`, ...) | an array of strings, `minItems` 1, that `contains` the class | all 11 |
| 2 | `prov:` CURIEs accepted | the plain term only | `Entity` or `prov:Entity`, and so on | all 11 |
| 3 | PROV subclasses in `provType` | `Agent`, `Entity` and `Activity` only | adds `Person`, `Organization`, `SoftwareAgent`, `Plan`, `Bundle`, `Collection`, `EmptyCollection` | 10 (all but climate_profile_v3) |
| 4 | exactly one of Entity, Activity or Agent | given by the `const` | `not` / `contains` the other two kinds' classes | none: it only tightens |
| 5 | `prov:type` properties replaced | `entityType`, `activityType`, `agentType`, `influenceType` (`prov:type`) | removed; `schema:additionalType` added | none: an unknown key passes unchecked |
| 6 | text in `schema:additionalType` | (new property) | an IRI, or text as `{"@value": ...}` | quantitative.from-cdifprov |
| 7 | the Collection rules read `provType` | `if entityType` contains `Collection` / `EmptyCollection` | `if provType` contains it | none: no example is a collection |
| 8 | a described location under `atLocation` | an IRI or CURIE only | also a `Location` with `id` and `prov:Location` | field_sample, quantitative.from-cdifprov |
| 9 | a described role or plan, checked | any object passes unchecked (`MultipleOrObject`), and arrays hold IRIs only | a `Role` or `Plan` with `id` and its class, singly or in an array | none: it only tightens |
| 10 | `hadRole` on `Usage` | not defined, so its value passes unchecked | defined as on `Association` | none: it only tightens |
| 11 | the CDIF links that hold PROV nodes | not defined, so their values pass unchecked | `dcterms:hasPart` / `isPartOf` on Activity; `schema:hasPart`, `about`, `distribution` on Entity; `schema:affiliation` on Agent | none; without it the schema reaches only part of eight records |
| 12 | description and `$comment` | OGC's | say this is the CDIF variant and where it comes from | none |

Nothing is removed from `$defs`. Nine definitions are unchanged:
- `objectref`, `oneOrMoreObjectref`, `externalLink`, `dateTime`;
- `oneOrMoreActivitiesOrRefIds`, `oneOrMoreEntitiesOrRefIds`, `oneOrMoreAgentsOrRefIds`;
- `influenced`;
- `Prov`, the list form, which keeps its `oneOf`.

Nothing else changes either:
- the `required` lists: Entity and Activity require `id` and `provType`, and Agent requires
  `provType` and either `name` or `id`;
- the top-level `anyOf`;
- `x-jsonld-extra-terms`;
- OGC's context.

## 1-3. `provType`: an array that contains the PROV class

OGC (Entity):

```json
"provType": { "const": "Entity", "x-jsonld-id": "@type" }
```

This schema (Entity):

```json
"provType": {
  "description": "The types of this object. Must include a PROV-O entity class and no activity or agent class; other types may sit beside it.",
  "type": "array",
  "items": { "type": "string" },
  "minItems": 1,
  "contains": { "$ref": "#/$defs/entityClasses" },
  "not": { "contains": { "anyOf": [ { "$ref": "#/$defs/activityClasses" }, { "$ref": "#/$defs/agentClasses" } ] } },
  "x-jsonld-id": "@type"
}
```

The class lists are new `$defs`. Each lists every class both as a plain term and as a `prov:` CURIE:

| `$defs` | classes |
|-|-|
| `entityClasses` | `Entity`, `Bundle`, `Plan`, `Collection`, `EmptyCollection` |
| `activityClasses` | `Activity` |
| `agentClasses` | `Agent`, `Person`, `Organization`, `SoftwareAgent` |
| `planClasses` | `Plan` |
| `roleClasses` | `Role` |
| `locationClasses` | `Location` |

**Why.** CDIF types each node with its PROV class and the schema.org class that defines its
properties. Some examples:

| node | `provType` |
|-|-|
| a dataset | `["prov:Entity", "schema:Dataset"]` |
| an activity | `["prov:Activity", "schema:Action"]` |
| a person | `["prov:Person", "schema:Person"]` |
| a plan | `["prov:Entity", "prov:Plan"]` |

A `const` allows only one value. JSON-LD compaction writes PROV classes as CURIEs, and the agents
and plans carry PROV subclasses. The `bebe60b` schema rejects all three.

A string `provType` is not accepted. JSON-LD writes one type as a string, so a producer must write
an array.

## 4. Exactly one of Entity, Activity or Agent

The `not` / `contains` in each of the three blocks forbids the other two kinds' classes. Under
`const` the blocks could never overlap, so `Prov`'s `oneOf` (and the nested
`oneOrMore…OrRefIds`) always picked exactly one. With `contains`, a node typed
`["prov:Entity", "prov:SoftwareAgent"]` would match two blocks and fail every `oneOf`. The
exclusion keeps the three disjoint.

This is stricter than PROV-O, which declares only `prov:Activity` and `prov:Entity` disjoint. An
agent that is also an entity is valid PROV but is rejected here. The comment on
[ogcincubator/bblock-prov-schema#12](https://github.com/ogcincubator/bblock-prov-schema/pull/12)
asks whether OGC needs the rule.

## 5-6. `prov:type` replaced by `schema:additionalType`

Removed:
- `entityType` (Entity);
- `activityType` (Activity);
- `agentType` (Agent);
- `influenceType` (Usage, ActivityInfluence, StartOrEnd, Derivation, Delegation, Attribution,
  Association, Influence).

All of them map to `prov:type`, which PROV-O does not define. PROV-O §3.1 expresses PROV-DM's
`prov:type` as `rdf:type`, so a PROV subclass goes in `provType` (change 3).

Added to each of those definitions:

```json
"schema:additionalType": {
  "$ref": "#/$defs/additionalTypes",
  "x-jsonld-id": "http://schema.org/additionalType",
  "x-jsonld-type": "@id"
}
```

`additionalTypes` accepts an IRI or CURIE, or text written `{"@value": ...}`, singly or in an array.
It holds types from other vocabularies, such as CDIF's activity concepts, which are not classes
that define a node's properties.

Text is allowed because schema.org's range for `schema:additionalType` is URL or Text. The
laboratory measurement from cdifProv gives two locations text types ("river bank sampling point",
"analytical laboratory"). Because `schema:additionalType` is coerced to `@id`, a bare string would
read as an IRI, so text is written as a value object.

## 7. The Collection rules

Entity's two `if` / `then` rules once tested `entityType`. They now test `provType`:

```json
{ "if": { "properties": { "provType": { "contains": { "enum": ["Collection", "prov:Collection"] } } }, "required": ["provType"] },
  "then": { "required": ["hadMember"], "properties": { "hadMember": { "type": "array" } } } }
```

The `EmptyCollection` rule is the same, with `"maxItems": 0` on `hadMember`.

## Qualified influences

Every influence `provType` takes the array form of change 1, with its class and its `prov:` CURIE,
and no exclusion:

| definition | OGC `provType` | `contains` |
|-|-|-|
| Usage, Association, Influence, Delegation, Attribution | `const` | that class |
| Generation, Invalidation, Communication, Start, End, PrimarySource, Quotation, Revision (each `allOf` its parent) | `const` | that class |
| ActivityInfluence | `enum` `ActivityInfluence`, `Generation`, `Invalidation`, `Communication` | any of them |
| Derivation | `enum` `Derivation`, `PrimarySource`, `Quotation`, `Revision` | any of them |

`StartOrEnd` has no `provType` of its own; only its `influenceType` is replaced.

## 8-9. Described roles, plans and locations

The changed properties:

| property | on | OGC | this schema |
|-|-|-|-|
| `atLocation` | Entity, Activity, Agent | `objectref`: an IRI or CURIE | `oneOf` `objectref` or `Location` |
| `hadRole` | Association, ActivityInfluence, Usage (change 10) | `oneOrMoreObjectref` | `oneOrMoreRolesOrRefIds` |
| `hadPlan` | Association | `oneOrMoreObjectref` | `oneOrMorePlansOrRefIds` |

The new definitions:
- `Role` and `Location` are objects that require `id` and a `provType` containing their class,
  with an optional `schema:additionalType`.
- `Plan` is an `Entity` whose `provType` also contains `Plan`.
- `oneOrMoreRolesOrRefIds`, `oneOrMorePlansOrRefIds` and `oneOrMoreLocationsOrRefIds` each take a
  reference, a described node, or an array of either, like OGC's `oneOrMore…OrRefIds`.

OGC's `oneOrMoreObjectref` is `iri-or-curie#/$defs/MultipleOrObject`, so it already let any single
object through without checking it. For `hadRole` and `hadPlan`, the change adds checking: a
described role or plan must have an `id` and its class. `atLocation` took only an IRI, so the field
sample and the laboratory measurement from cdifProv need the change: each describes two locations
inline.

## 10. `hadRole` on Usage

PROV-O gives `prov:hadRole` to every influence. OGC defines it only on Association and
ActivityInfluence. The qualified usages in all 11 records carry a role. Without the definition,
those roles would pass unchecked.

## 11. The CDIF links that hold PROV nodes

OGC's model has no part-whole relation for activities, and no link from a metadata record to the
entity it describes. In eight of the 11 records, most PROV nodes sit under such a link:
- steps under an activity's `dcterms:hasPart`;
- dataset parts under `schema:hasPart`;
- in the laboratory-measurement master, the whole chain under the root's `schema:about`.

Without these properties the schema reaches as few as 1 of 54 PROV nodes (the master) or 2 of 70
(the climate profile). With them, it reaches every PROV node in every record.

| property | on | value |
|-|-|-|
| `dcterms:hasPart`, `dcterms:isPartOf` | Activity | `oneOrMoreActivitiesOrRefIds`: activities or references |
| `schema:hasPart`, `schema:about`, `schema:distribution` | Entity | `oneOrMoreProvNodesOrOther` |
| `schema:affiliation` | Agent | `oneOrMoreProvNodesOrOther` |

`provNodeOrOther` accepts three kinds of value:
- a reference;
- an object with a `provType`, which must be exactly one of Entity, Activity or Agent;
- any other object, because these schema.org properties range wider than PROV (a dataset may be
  about a place).

```json
"provNodeOrOther": {
  "anyOf": [
    { "$ref": "#/$defs/objectref" },
    { "type": "object", "if": { "required": ["provType"] },
      "then": { "oneOf": [ { "$ref": "#/$defs/Entity" }, { "$ref": "#/$defs/Activity" }, { "$ref": "#/$defs/Agent" } ] } }
  ]
}
```

Each new property carries `x-jsonld-id`, its full IRI, and `x-jsonld-type` `@id`.

## Limits

- **Literal keys.** The schema matches `schema:additionalType`, `dcterms:hasPart` and the other
  CDIF properties by their literal keys. A record that binds those namespaces to other prefixes
  would not be checked there. OGC's own properties are terms in its context, so they don't have
  this problem.
- **Nothing in the context.** `ogcProvSchema.py` changes no context. Each record's own context,
  after OGC's, supplies what the schema assumes:
  - its prefixes;
  - `"schema": "http://schema.org/"`, which replaces OGC's `https://schema.org/`;
  - an `@id` coercion for `schema:additionalType` and the six CDIF links.

  `tools/provOToOgcProv.py` writes it.
- **No checks on the CDIF content.** The schema checks only typing and PROV structure. Names,
  identifiers, parameters and the rest of a node's schema.org description are not checked.
- **Unknown properties pass.** As in OGC's schema, a property the schema does not define passes
  unchecked. For example, an `activityType` left on a node is ignored.

The results for each record, and the planted-defect checks, are in [README.md](README.md#results).
