# Scenario: from a field sample to a data product

A dataset whose provenance runs back to a sample taken in the field. It is recorded as a chain of
two activities in `prov:wasGeneratedBy`: the drilling, whose core is the input to a laboratory
session, and the session, whose HowTo has the sample preparation and the analysis as steps. This is
the fourth way of recording a procedure. The other three are one activity with a plan by reference
(the minimal scenario), an inline HowTo of actions (the workflow), and actions with sub-procedures
(the lab protocol). It is written first in cdifProv and mapped from there; [MAPPING.md](MAPPING.md) has the
construct-by-construct table.

## The story

1. **Drilling.** In 1981 the U.S. Geological Survey drilled core KI81-1 through the crust of the
   Kilauea Iki lava lake, which ponded in Kilauea Iki crater in the 1959 eruption.
2. **Sample preparation.** On 1–3 June 2024, Wei Chen picked olivine grains from the crushed core,
   mounted them in epoxy, ground and polished the mount, and carbon-coated it.
3. **EPMA analysis.** On 10 June 2024, Wei Chen analysed the mount on a JEOL JXA-8530F Plus
   microprobe, following a registered method, and made 142 point analyses. The analyses are the
   dataset the record describes.

The record:

- **The chain:** the activities are chained by `@id`:
  - the lava lake (a `schema:Place`) is the drilling's `schema:object`;
  - the core is the drilling's `schema:result`, and it is the `schema:object` of both the session
    and its preparation step;
  - the polished mount is the preparation step's `schema:result` and the analysis step's
    `schema:object`.
- **The session:** the preparation and the analysis are steps of one EPMA session
  (`ex:EPMASession`). Each step is a `[schema:HowToStep, schema:Action]` in the `schema:step` of
  the session's HowTo, with its position. The preparation made the mount that was analysed, not
  the dataset, so it is a part of the session rather than a second activity that generated the
  root.
- **The output:** the dataset (the root) is the session's output. As in the minimal scenario, it
  needs no `schema:result`.
- **Places:** the drilling and the analysis step each have a `schema:location`. The drilling's has
  coordinates (`schema:geo`).
- **Agents:** an organization did the drilling, and a person did the laboratory work. The person
  is the session's agent and is named again, by `@id`, as the agent of each step.
- **Procedures:** both laboratory steps have an inline HowTo of text-only steps. The
  analysis's HowTo names the registered method it followed in `schema:isBasedOn`.
- **Kinds:** the vacuum evaporator and the microprobe are instruments. Probe for EPMA, the
  quantification program, is software.

## Where it comes from, and what is illustrative

It is based on [`../examples/exampleEPMAProvenance.json`](../examples/exampleEPMAProvenance.json).
These are that file's: the dataset, its DOI, the analyst, both laboratory steps with their
times, steps, descriptions and parameter values, the microprobe and the laboratory. That file has
four problems, changed here:

- **The analysis listed an activity as its input.** Its `schema:object` included the
  preparation activity itself as well as the mount. Only the mount is kept.
- **The method was the procedure.** The analysis's HowTo had the method's registry IRI as its
  `@id`. Here the HowTo is the procedure as performed, with the method in `schema:isBasedOn`, as in
  the other scenarios. The method's documentation URL (`schema:url`) has nowhere to go, because a
  plan is a reference only, so it is dropped.
- **The analyst's ORCID** is a `schema:PropertyValue`, not a bare string. They are given once, on
  the session, and referenced by `@id` from both steps.
- **The activity types** are CDIF activity-vocabulary terms (`cdifact:Measurement`), in place of
  `schema:CreateAction`.

**Added from the step text:** the vacuum evaporator and Probe for EPMA, as instruments.

**Invented:** the drilling activity. Everything about it comes only from the core's name (KI81-1,
from Kilauea Iki in 1981):

- the U.S. Geological Survey as its agent;
- its place, with coordinates near the lava lake's centre;
- `cdifact:Sampling` as its type.

It has no start or end time; the description gives the year.

**Added:** the session that holds the two laboratory steps. Its name, description and HowTo are
new. Its times run from the preparation's start to the analysis's end. Until 2026-12-03 the
preparation and the analysis were two more activities in the chain. That said the preparation
generated the dataset, when it made the mount.

## Files

| approach | file | how it was made | checked with |
|---|---|---|---|
| **cdifProv** (master) | [cdifprov-schemaorg/cdif\_provenance\_field\_sample.json](cdifprov-schemaorg/cdif_provenance_field_sample.json) | hand-written | `FrameAndValidate.py -v` against cdifProvenance 1.0: passes; conformance consistent (core 2.0, provenance 1.0); 199 triples, all kept by framing; `provenanceRules.shacl` (advanced): conforms, no results; key counts = triple counts |
| **PROV-O, qualified** | [prov-o-qualified/cdif\_provenance\_field\_sample.ttl](prov-o-qualified/cdif_provenance_field_sample.ttl), [.jsonld](prov-o-qualified/cdif_provenance_field_sample.jsonld) | generated: `python tools/cdifProvToProvO.py <cdifProv> <out.ttl> --generated` | 197 triples: 4 activities (the drilling, the session, and the session's 2 steps in its `dcterms:hasPart`), 3 generations (the core by the drilling, the mount by the preparation step, the dataset by the session), 7 usages, 4 associations (one with the method as its plan), 2 `prov:atLocation`; 2 `prov:generated`, each activity to what it generates; the tree is isomorphic under rdflib and pyld |
| **PROV-O, plain** | [prov-o-unqualified/cdif\_provenance\_field\_sample.ttl](prov-o-unqualified/cdif_provenance_field_sample.ttl), [.jsonld](prov-o-unqualified/cdif_provenance_field_sample.jsonld) | generated: the same with `--unqualified` | 157 triples; the roles are lost, and the plan is a `prov:used` of its activity. Each of the 3 generations is stated from its product (`prov:wasGeneratedBy`). The tree runs from the dataset to the session. From the session it runs to the core and the drilling, and to the two steps in `dcterms:hasPart`. The analysis step leads on to the mount it used, and the mount to the preparation step that made it. The tree is isomorphic, with no `@reverse` |
| **RO-Crate 1.1** | [ro-crate/cdif\_provenance\_field\_sample/ro-crate-metadata.json](ro-crate/cdif_provenance_field_sample/ro-crate-metadata.json), [tree](ro-crate/cdif_provenance_field_sample.jsonld) | written from the cdifProv file | 39 entities; 195 triples; the tree is isomorphic. `rocrate-validator` 0.14.0, `-p ro-crate-1.1 -m` (metadata only): every REQUIRED check passes; 5 RECOMMENDED checks fail, listed below |

The crate is plain RO-Crate 1.1, as in the lab-protocol scenario: the laboratory steps use
physical instruments, and Process Run Crate requires every action's instrument to be software.

- **Nodes:** every node the cdifProv file holds in place is a separate entity, as RO-Crate
  requires: the places, the coordinates, the steps and the parameter values. A node with no `@id`
  gets one made from its parent's.
- **The plan:** the method is a `HowTo` entity with no properties.
- **The session:** a `CreateAction` whose `HowTo` lists the preparation and the analysis as its
  steps. Each step is a `[HowToStep, CreateAction]`, and the root's `mentions` lists the drilling,
  the session and both steps.
- **The output:** the dataset is the session's `result`.

The 5 RECOMMENDED failures, none filled in with invented values:

- **The crate's `author` and `publisher`:** the cdifProv record names neither.
- **A `url` for JEOL**, the microprobe's manufacturer: the source gives only its name.
- **A trailing `/` on the dataset's IRI:** RO-Crate recommends it for a `Dataset`. The IRI is kept.
- **The `example.org` dataset:** it is flagged as unavailable.

## Findings

- **Derivation is implicit.** That the dataset comes from core KI81-1, and the core from the lava
  lake, follows only from the chain of inputs and outputs. cdifProvenance has no
  `prov:wasDerivedFrom`, and PROV-O does not infer a derivation from a usage and a generation, so
  none of the three forms says it directly. A record that wants to say "derived from this sample"
  in one statement cannot.
- **In a chain, only the last activity generates the record's dataset.** Until this scenario,
  `tools/cdifProvToProvO.py` gave the root a generation by every activity in
  `prov:wasGeneratedBy`. That is wrong for a chain, since PROV allows an entity one generation. The
  root is now generated only by an activity whose results no other listed activity takes as input.
- **Places map to PROV-O.** `schema:location` becomes `prov:atLocation`, and the place a
  `prov:Location` that keeps its name and coordinates. The tool used to copy it as an annotation.
- **Dates without times become midnight.** PROV-O times are `xsd:dateTime`, so the preparation's
  dates (`2024-06-01` to `2024-06-03`) become midnight. Its end therefore comes out as the start of
  its last day.
- **A sampled feature is just an input.** The lava lake is the drilling's `schema:object`, so in
  PROV-O it is used with the role `ex:InputData`. Nothing says the core is a sample of it.
