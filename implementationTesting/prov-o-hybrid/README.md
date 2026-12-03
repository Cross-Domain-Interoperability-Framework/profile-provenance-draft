# PROV-O, hybrid: qualified usage and association, plain generation

Each scenario's PROV-O written a third way, between the qualified files in
[`../prov-o-qualified/`](../prov-o-qualified/) and the plain ones in
[`../prov-o-unqualified/`](../prov-o-unqualified/):

- **What an activity used, and who did it,** stay qualified. The activity's `prov:qualifiedUsage`
  names each thing used with its role (`prov:entity`, `prov:hadRole`). Its
  `prov:qualifiedAssociation` names each agent with its role, and the plan it followed
  (`prov:agent`, `prov:hadRole`, `prov:hadPlan`).
- **What an activity generated** is plain, as in the unqualified files:
  - A product that another activity uses (an intermediate product) states
    `prov:wasGeneratedBy` its activity. The tree therefore walks from the record's dataset back
    through each activity, what it used, and the activity that made that.
  - An output that nothing else uses is stated from its activity (`prov:generated`), and nests
    under it.
  - The root dataset states `prov:wasGeneratedBy` the last activity in the chain.
- **Everything else** is as in the other two forms: the steps in their run's `dcterms:hasPart`, the
  schema.org annotations, and the catalog record, which declares CDIF Core.

Roles survive this form, unlike in plain PROV-O, because roles live on the qualification nodes
that it keeps. Generation has no role in any of the scenarios, so making it plain loses nothing
the records say. The one thing qualified generation would add, a generation time, is never
copied: cdifProv gives a result no time of its own.

## How the files are made

From each cdifProv record in [`../cdifprov-schemaorg/`](../cdifprov-schemaorg/), with
`tools/cdifProvToProvO.py --hybrid`. Each tree is written in the key order of its qualified
counterpart, so the two read side by side. The trees and diagrams take the same root options as
the other forms:

```bash
python tools/cdifProvToProvO.py implementationTesting/cdifprov-schemaorg/cdif_provenance_workflow.json implementationTesting/prov-o-hybrid/cdif_provenance_workflow.ttl --generated --hybrid
python tools/rdfToJsonLdTree.py implementationTesting/prov-o-hybrid/cdif_provenance_workflow.ttl implementationTesting/prov-o-hybrid/cdif_provenance_workflow.jsonld --order-like implementationTesting/prov-o-qualified/cdif_provenance_workflow.jsonld
python tools/rdfToSvg.py implementationTesting/prov-o-hybrid/cdif_provenance_workflow.ttl implementationTesting/prov-o-hybrid/cdif_provenance_workflow.svg --rooted
```

- **Output names:** the laboratory measurement writes `cdif_provenance_quantitative.from-cdifprov`.
- **Root options:** sogreen and the climate profile take `--root` in place of `--rooted`, as in
  [`../README.md`](../README.md).
- **Qualified Turtle:** `--unqualify SRC.ttl OUT.ttl --hybrid` writes the same form from qualified
  PROV-O Turtle.
- **Not included:** the hand-written laboratory-measurement master has no hybrid file.

## Files

| record | triples | qualified usages | qualified associations | `prov:wasGeneratedBy` | `prov:generated` |
|---|---|---|---|---|---|
| climate_profile_v3 | 508 | 33 | 0 | 12 | 4 |
| ddi_sogreen | 106 | 3 | 4 | 2 | 1 |
| field_sample | 189 | 7 | 4 | 3 | 0 |
| lab_protocol | 268 | 12 | 5 | 4 | 1 |
| lab_protocol.v2 | 269 | 12 | 5 | 4 | 1 |
| minimal | 63 | 2 | 1 | 1 | 0 |
| qualitative | 170 | 6 | 5 | 5 | 1 |
| quantitative.from-cdifprov | 435 | 20 | 10 | 7 | 1 |
| workflow | 355 | 14 | 1 | 5 | 4 |

The `prov:wasGeneratedBy` count includes the root's. The climate profile has no association
because its source model names no agent for any activity.

## Checks

- **It is the blend it says it is:**
  - Unqualifying a hybrid file (`unqualify` in `tools/cdifProvToProvO.py`) gives a graph
    isomorphic to the plain file in `../prov-o-unqualified/`.
  - With the generation statements set aside, a hybrid file is isomorphic to its qualified
    file. Its usage and association nodes are therefore the qualified ones, roles and plans
    included.
- **Trees:** every tree is isomorphic to its Turtle under rdflib and pyld, and none uses `@reverse`
  or `@included`.
- **The draft PROV-O profile** ([`../cdifProvORules.shacl`](../cdifProvORules.shacl)): every file
  conforms, with no results.
- **CDIF Core:** every tree passes
  `FrameAndValidate.py <tree> -v --schema ../metadataBuildingBlocks/_sources/profiles/cdifProfile/cdifCore/resolvedSchema.json`,
  and the declared conformance (CDIF Core; for the climate profile, Discovery and Manifest as
  well) matches what is detected.
