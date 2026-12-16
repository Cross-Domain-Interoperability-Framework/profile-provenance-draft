# CDIF Provenance profile (draft)

Properties for describing the origin of data, the situation of its creation, and assessment of data quality to inform use.

This repository publishes the CDIF Provenance profile, the `cdifProvenance` building block: `prov:wasGeneratedBy` as an array of `cdifProvActivity` activities. The schema, SHACL rules, frame and synced examples come from [metadataBuildingBlocks](https://github.com/usgin/metadataBuildingBlocks), and `FrameAndValidate.py` comes from the [validation](https://github.com/Cross-Domain-Interoperability-Framework/validation) repository. Edit those sources, not the copies here. The repository also has design notes comparing provenance vocabularies, converters to and from cdifProv, and the provenance scenarios in [implementationTesting/](implementationTesting/).

There is a related [Google drive](https://drive.google.com/drive/folders/1TGToyv72qedgMB5vr8ZImSdn79hH0TMc?usp=drive_link) that contains meeting notes and some other documents.

## The pattern at a glance

A dataset `prov:wasGeneratedBy` a run whose steps are its `dcterms:hasPart`, in `schema:position` order. Each step uses an input, an instrument, software and a reagent (`prov:qualifiedUsage`, each with its role), and `prov:generated` its output. The first step follows a plan, a TAPP (`prov:hadPlan`). Agents act in roles (`prov:qualifiedAssociation`). The record is [implementationTesting/prov-o-hybrid/simple/simple_dataset_generation.ttl](implementationTesting/prov-o-hybrid/simple/simple_dataset_generation.ttl). It is written in hybrid PROV-O: usage and association are qualified, and generation is plain.

![The simplest dataset generation: a dataset, the run that generated it, and the run's two ordered steps with their inputs, outputs, instruments, software, reagents, plan and agents in roles](implementationTesting/prov-o-hybrid/simple/simple_dataset_generation.svg)

## Contents

### Documentation

- **[CDIFProvenanceImplementationGuide.md](CDIFProvenanceImplementationGuide.md)** — Implementation guide (auto-generated draft from the StructuredSchema; hand-curated content pending). Properties, classes, and conformance.
- **[ProvenanceOptions-2026-10.md](docs/ProvenanceOptions-2026-10.md)** — Comprehensive comparison of provenance approaches available in CDIF: the three native building blocks (cdifProv, provActivity, ddicdiProv) and external RO-Crate-based profiles (WRROC, ARC). Covers property mappings, multi-step provenance patterns, and guidance for implementing ARC profile support in CDIF.
- **[agents.md](agents.md)** — Analysis of how agents (people, organizations, software) are represented across provenance vocabularies used in CDIF, with recommendations for consistent implementation.

### Semantic Resources

- **[PROV_Classes.ttl](vocabularies/PROV_Classes.ttl)** — PROV-based provenance classes as discussed at the Dagstuhl Workshop (November 2025), mapping DDI-CDI provenance activity types to W3C PROV-O. Includes editorial commentary on class naming conventions and agent modeling approaches.
- **[vocabularies/CDIF_Activities.json](vocabularies/CDIF_Activities.json)** — The CDIF provenance activity vocabulary (SKOS), scheme `https://w3id.org/cdif/concepts/provenance/activity/conceptScheme`: one top concept, Activity (`…/provenance/activity/activity`), with 33 activity concepts under `https://w3id.org/cdif/concepts/provenance/activity/` and seven GSBPM 5.2 overarching activities under `https://w3id.org/cdif/concepts/GSBPM-5.2/activity/` beneath it. Archiving, Cataloguing and Digital Preservation also have GSBPM Data Management as a broader concept, and Quality Control has Quality Management; each is described once, under Activity, and its GSBPM parent lists it by `{"@id"}`. The file is a nested scheme in the form the [CDIF concept-scheme profile](https://github.com/Cross-Domain-Interoperability-Framework/profile-conceptscheme) checks, and passes its JSON Schema and SHACL. A step is typed with one of these through `schema:additionalType`. `tools/buildVocabularyFiles.py` writes [CDIF_Activities.ttl](vocabularies/CDIF_Activities.ttl) and one JSON-LD and Turtle file per concept under [vocabularies/concepts/](vocabularies/concepts/) (mirroring the IRI path); `vocabulary-pages.yml` renders the HTML view, `vocabularies/docs/CDIF_Activities.html`.
  - **HTML view:** [CDIF provenance activity vocabulary](https://cross-domain-interoperability-framework.github.io/profile-provenance-draft/vocabularies/docs/CDIF_Activities.html), served by GitHub Pages; each concept has an anchor named by its notation, for example [Archiving](https://cross-domain-interoperability-framework.github.io/profile-provenance-draft/vocabularies/docs/CDIF_Activities.html#Archiving).
  - **Resolving the IRIs:** the scheme IRI and each concept IRI resolve through w3id by content negotiation, as for the deprecated vocabulary below: Turtle to `CDIF_Activities.ttl` / `concepts/<path>.ttl`, JSON-LD to `CDIF_Activities.json` / `concepts/<path>.jsonld`, anything else to the HTML view (at the concept's anchor).
  - **Laboratory steps** used in ADA TAPP plans (sample preparation, digestion, ion milling, instrument tuning and calibration, data acquisition and processing, quality control) are not CDIF concepts; they are in the geochemistry vocabulary, `https://w3id.org/geochem/vocabulary/activityTypes` (geochemBuildingBlocks `vocabularies/`), each with `skos:broadMatch` to the CDIF activity it specialises.
- **DEPRECATED (2026-11-11):** **[vocabularies/activityTypes.jsonld](vocabularies/activityTypes.jsonld)** — Draft SKOS vocabulary of activity types for workflow steps. The top layer is the 23 activity classes from the Dagstuhl workshop's ProvWork2025 Activity sheet (sampling, observing / measuring, data transforming, calibrating, archiving, ...), each a `skos:exactMatch` to its class in `PROV_Classes.ttl`. Under them sit the laboratory steps used in ADA TAPP plans: sample preparation (narrower: sample digestion, ion milling) under conditioning (intentional), instrument tuning under configuring, instrument calibration under calibrating, data acquisition under observing / measuring, data processing under data transforming, and quality control under quality controlling. A step is typed with one of these concepts through `schema:additionalType`, while its `schema:name` stays free to say what it specifically did (for example, a step named "Laser calibration" has type `at:instrumentCalibration`). Validates against the CDIF concept-scheme profile (JSON Schema and SHACL). Published as a Turtle copy ([activityTypes.ttl](vocabularies/activityTypes.ttl)), one JSON-LD and Turtle file per concept ([vocabularies/activityType/](vocabularies/activityType/)), and an HTML page rendered with the [iSamples vocabulary tooling](https://github.com/isamplesorg/vocabularies) and Quarto, all generated from the JSON-LD.
  - **HTML view:** [activity-type vocabulary](https://cross-domain-interoperability-framework.github.io/profile-provenance-draft/vocabularies/docs/activityTypes.html), served by GitHub Pages; each concept has an anchor named by its notation, for example [sample preparation](https://cross-domain-interoperability-framework.github.io/profile-provenance-draft/vocabularies/docs/activityTypes.html#samplePreparation).
  - **Resolving the IRIs:** the scheme IRI `https://w3id.org/cdif/provenance/activityType` and each concept IRI `https://w3id.org/cdif/provenance/activityType/<notation>` resolve through w3id.org by content negotiation. w3id answers with a 303 redirect into the GitHub Pages copy of this repo, chosen by the request's `Accept` header:

    | Accept | scheme IRI redirects to | concept IRI redirects to |
    |---|---|---|
    | `text/turtle` | `vocabularies/activityTypes.ttl` | `vocabularies/activityType/<notation>.ttl` |
    | `application/ld+json` or `application/json` | `vocabularies/activityTypes.jsonld` | `vocabularies/activityType/<notation>.jsonld` |
    | anything else (a browser) | `vocabularies/docs/activityTypes.html` | `vocabularies/docs/activityTypes.html#<notation>` |

    So a browser following a concept IRI lands on that concept in the HTML view, and an RDF client gets the concept's own SKOS description. The rules are in [ids/cdif/.htaccess](https://github.com/perma-id/w3id.org/blob/master/ids/cdif/.htaccess) of the w3id repo; they map the last IRI segment straight onto a file name, which is why a concept's local name must equal its `skos:notation`. For example, `curl -L -H "Accept: text/turtle" https://w3id.org/cdif/provenance/activityType/samplePreparation` returns that concept in Turtle.

### Tools

- **[tools/WRROCToCdifProv.py](tools/WRROCToCdifProv.py)** — Converts Workflow Run RO-Crate (WRROC) and ARC Workflow Run RO-Crate files into CDIF cdifProv-compatible `@graph` documents. Supports standard WRROC profiles (Process Run Crate, Workflow Run Crate, Provenance Run Crate) and the ARC profile (LabProcess, LabProtocol, parameterValue, labEquipment, executesLabProtocol). Output uses `bios:` namespace prefix (`https://bioschemas.org/`) for all Bioschemas types and properties.

```bash
# Convert and save
python tools/WRROCToCdifProv.py input-rocrate.json -o output.cdifprov.json

# Verbose output
python tools/WRROCToCdifProv.py input-rocrate.json -o output.cdifprov.json -v

# Print to stdout
python tools/WRROCToCdifProv.py input-rocrate.json
```

- **[tools/galaxyROCrateToCDIFActions.py](tools/galaxyROCrateToCDIFActions.py)** — Converts Galaxy RO-Crate archives (zip or directory) into cdifProv documents in which each workflow step is its own `[schema:Action, prov:Activity]`, so techniques, agents, inputs and outputs attach to the step that used or produced them. A step's inputs are its `schema:object` (an upstream step's `schema:result`, or a workflow input), which is what orders the steps; its tool is its `schema:instrument`. Data flow is reconstructed from CWL step declarations when available, falling back to Galaxy job dataset mappings. Produces `.actions.cdifprov.json` files. Requires PyYAML. (The earlier HowTo/step converter, which described the steps as a recipe inside one `CreateAction`, is in [archive/](archive/).)

```bash
# Convert Galaxy RO-Crate zip (multi-activity output)
python tools/galaxyROCrateToCDIFActions.py crate.rocrate.zip -o output.actions.cdifprov.json

# Convert extracted directory
python tools/galaxyROCrateToCDIFActions.py crate-directory/ -o output.actions.cdifprov.json -v
```

- **[tools/usedResources.py](tools/usedResources.py)** — Moves what an activity used out of role-keyed `prov:used` wrappers, into `schema:instrument` (instruments, software and reagents, each with a Wikidata kind term) and `schema:object` (inputs). Both converters end with it, and `python tools/usedResources.py <file>…` migrates an existing document in place.
- **[tools/cdifProvToProvO.py](tools/cdifProvToProvO.py)** — Converts a cdifProv record to PROV-O Turtle, qualified or, with `--unqualified`, as plain relations. `--generated` also states `prov:generated` from each activity to what it generates, so a JSON-LD tree can nest each product under its activity. In plain relations an intermediate product (one another activity uses) keeps `prov:wasGeneratedBy` instead, so the tree walks back through the chain. `--hybrid` writes plain relations except usage and association, which stay qualified ([implementationTesting/prov-o-hybrid/](implementationTesting/prov-o-hybrid/README.md)). The mapping is [implementationTesting/MAPPING.md](implementationTesting/MAPPING.md).
- **[tools/cdifProvToDdiCdi.py](tools/cdifProvToDdiCdi.py)** — Converts a cdifProv record to DDI-CDI 1.0 Turtle: the record's CDIF Core dataset, whose `prov:wasGeneratedBy` holds the activities as `cdi:Activity`. `--keep-entities` also keeps the record's descriptions of inputs, outputs, instruments and agents. What DDI-CDI loses, and why, is in [implementationTesting/ddi-cdi/README.md](implementationTesting/ddi-cdi/README.md).
- **[tools/rdfToJsonLdTree.py](tools/rdfToJsonLdTree.py)** — Turns any RDF (Turtle, or flattened JSON-LD) into one compacted JSON-LD tree, rooted on the record's dataset or on `--root`. `--no-reverse` puts a node that would need `@reverse` in `@included` instead. It exits 1 unless the tree is isomorphic to its source.
- **[tools/rdfToSvg.py](tools/rdfToSvg.py)** — Draws any RDF as an SVG node-link diagram with Graphviz (`dot` on the PATH). With `--rooted` or `--root`, the diagram is laid out from the record's root.
- **[tools/buildVocabularyFiles.py](tools/buildVocabularyFiles.py)** — Writes the Turtle copy of a SKOS vocabulary and one JSON-LD and Turtle file per concept (see Semantic Resources).

The commands for every generated file in `implementationTesting/` are in [implementationTesting/README.md](implementationTesting/README.md).

### Examples

The [examples/](examples/) folder contains provenance instance documents in various formats. Source RO-Crate files are in the [examples/ROCRATE/](examples/ROCRATE/) subfolder.

| File | Description |
|---|---|
| `exampleCdifProvenance.json`, `exampleEPMAProvenance.json` | The building block's examples, synced from metadataBuildingBlocks: processed seismic survey data, and olivine compositions from the Kilauea Iki lava lake |
| `ODIS_provExampleJulesVerne.json` | ODIS/OIH provenance example: the 3D-scan dataset as the root, generated (`prov:wasGeneratedBy`) by a schema.org Action. Until 2026-12-02 the Action was the root and the dataset its `schema:result`; the root now carries CDIF Core placeholder values (below) |
| `Bennu-py-GC-MS*.json` | Bennu asteroid py-GC-MS/MS analytical workflow — standard WRROC and ARC profile versions, with source RO-Crates and cdifProv conversions |
| `FeS2-Analysis.actions.cdifprov.json` | Galaxy FeS2 workflow |
| `Paper_1_Pt3Sn.actions.cdifprov.json` | Galaxy Pt3Sn catalyst workflow |
| `Paper_1_Pt3Sn.steps.cdifprov.json` | The same run as one activity whose `schema:actionProcess` HowTo has its 27 steps typed `schema:HowToStep` and `schema:Action`; written once, by hand, from the `.actions` file |
| `Paper_2_Diphosphine*.actions.cdifprov.json` | Galaxy Diphosphine workflow |
| `Paper_3-Au-colloids.actions.cdifprov.json` | Galaxy Au colloids workflow |
| `Paper_5-LaMnO3*.actions.cdifprov.json` | Galaxy LaMnO3 catalytic behaviour workflow |
| `Paper_8-EXAFS-fitting.actions.cdifprov.json` | Galaxy EXAFS fitting workflow |
| `cdif_provenance_*.jsonld` | PROV-O examples: core (a derived dataset; the `-noQaul` version qualifies only the association and the derivation), and qualitative and quantitative assessments. Each root `prov:Entity` is also a `schema:Dataset`, the subject of `prov:wasGeneratedBy` or `prov:qualifiedGeneration`, with CDIF Core placeholder values (below) |
| `ddi/` | Two DDI-CDI workflow descriptions (climate profile, sogreen weather data), with a review of the climate-profile model; their cdifProv records are in `implementationTesting/` |

### Implementation testing

[implementationTesting/](implementationTesting/) holds the provenance scenarios: a laboratory measurement, a computational workflow, a minimal record, a laboratory protocol, a field sample, a qualitative assessment, and two records rendered from the DDI-CDI models. Each is a hand-written cdifProv record. The generated renderings beside each record are qualified and plain PROV-O, an RO-Crate 1.1 crate, JSON-LD trees and SVG diagrams. Each is also written in DDI-CDI, wrapped in its CDIF Core dataset. The laboratory measurement is also written in P-Plan, ProvONE, SOSA/SSN and PROV-JSON. Start with [implementationTesting/README.md](implementationTesting/README.md), which says how every file is made. [APPROACHES.md](implementationTesting/APPROACHES.md) compares the approaches, and [MAPPING.md](implementationTesting/MAPPING.md) maps cdifProv to PROV-O and RO-Crate.

Galaxy workflow RO-Crates originate from [Zenodo record 13842780](https://zenodo.org/records/13842780). Galaxy `.actions.cdifprov.json` files were generated using [tools/galaxyROCrateToCDIFActions.py](tools/galaxyROCrateToCDIFActions.py) (one action per step). The HowTo/step conversions of the same crates are in [archive/examples/](archive/examples/). Bennu ARC examples were generated using [tools/WRROCToCdifProv.py](tools/WRROCToCdifProv.py).

#### Every example is framed on its root dataset

Framing selects the node matching the frame's root `@type`, which in `cdifProvenance-frame.jsonld` is `schema:Dataset`, so every example's root is a `schema:Dataset`, and a useful sanity check is to frame each one and compare the framed `@id` with the source's root `@id`. A mismatch means the validator is reporting on something other than the document it was given, **and reporting PASS while doing so**. That selection lives in `pick_main_entity`, which is generated from the normative source in the [validation](https://github.com/Cross-Domain-Interoperability-Framework/validation) repo — fix it there, never in this copy, which carries a DO-NOT-EDIT banner and a drift hash that CI checks.

Until 2026-12-02 five examples did not meet this. `ODIS_provExampleJulesVerne.json` had an Action root, so the frame picked its result dataset instead; the four PROV-O examples had no `schema:Dataset` at all, so they framed to an empty document, which the JSON Schema passed with nothing to check. All five now have a `schema:Dataset` root. Where the source gives no value for a property CDIF Core requires, the root carries a placeholder: `schema:name` `"missing"` (the OGC nil term; the PROV-O examples only), a `schema:identifier` PropertyValue whose value, and the `schema:url`, is `http://www.opengis.net/def/nil/OGC/0/missing`, a `schema:conditionsOfAccess` saying none are stated, `schema:dateModified` the day of the generating activities, and a catalog record in `schema:subjectOf` declaring CDIF Core 2.0 and Provenance 1.0.

Being checked now shows what the frame used to hide: their activities are plain PROV-O (or, for ODIS, a string instrument and an unnamed person), not CDIF provenance activities, so they cannot pass the provenance schema. ODIS was fixed on 2026-12-04: the person is named (`schema:name` "Aronnax, Pierre") and the instrument is an array holding a `schema:Product` with the Wikidata measuring-instrument term in `schema:additionalType`. It now passes the provenance schema, its declared Core 2.0 and Provenance 1.0 match detected conformance, and `provenanceRules.shacl` reports one Info (the person has no contactPoint).

The eight PROV-O examples (`cdif_provenance_core`, `core-noQaul`, `qualitative` and `quantitative`, each with its `.v2`) stay PROV-O, so since 2026-12-03 they are checked by the rules that fit them:

- **What they declare:** CDIF Core 2.0 only, which is what conformance detection finds.
- **CDIF Core's schema:** each passes (`FrameAndValidate.py <file> -v --schema ../metadataBuildingBlocks/_sources/profiles/cdifProfile/cdifCore/resolvedSchema.json`) and frames with no triples lost.
- **The draft CDIF profile for PROV-O, [`implementationTesting/cdifProvORules.shacl`](implementationTesting/cdifProvORules.shacl):** all eight conform. The one warning left is on `sourceData01` in the four `core` examples (`core` and `core-noQaul`, each with its `.v2`), which has a generation time but no generating activity.
- **The provenance schema:** they fail it by design. Until then the `cdif_provenance_core` pair passed it only because the schema does not look inside `prov:qualifiedGeneration`.

To get there:

- Each activity gained a CDIF activity concept in `schema:additionalType`, beside its `ex:` types.
- Software that was an agent (`ex:software01`, `ex:analysisSoftware`) is now a used `schema:SoftwareApplication` with the Wikidata software term.
- `-noQual`'s role-qualified `prov:used` entry, which had no `@id`, is now a plain reference.
- The frame no longer embeds `prov:wasDerivedFrom` (`@never`), because CDIF Core takes its items as references.

#### An `@id` that is not a valid IRI silently loses the triple

Galaxy writes RO-Crate `@id`s containing spaces and pipes (`#input-Sn Foil`,
`…/output-plot_collection|0_flat`). A JSON-LD parser cannot turn those into a usable
IRI, so it drops the node **and the incoming triple with it**. In
`Paper_1_Pt3Sn.actions.cdifprov.json` 28 `prov:used` keys collapsed to 6 subjects in
the graph: 22 activities that do name their inputs looked like activities naming none.

**Nothing warned.** The JSON Schema gate sees the key present and is satisfied, which
is why this survived a clean 17/17 schema run while 12 examples failed conformance —
the loss happens after the gate, during RDF expansion. The converters now
percent-encode `@id`s, applied to definitions and references alike so the two stay in
step; a rename that touched only one side would break the join instead.

When adding an example, check `@id`s against the graph rather than the file: parse it
and compare the triple count for a property against the number of keys in the JSON.
Equal counts are the invariant; a shortfall means a node was dropped.

## Related Repositories

- [usgin/metadataBuildingBlocks](https://github.com/usgin/metadataBuildingBlocks) — CDIF metadata building blocks (cdifProv, provActivity, ddicdiProv schemas and SHACL shapes)
- [Cross-Domain-Interoperability-Framework/packaging](https://github.com/Cross-Domain-Interoperability-Framework/packaging) — CDIF packaging tools including RO-Crate and WRROC converters
- [Cross-Domain-Interoperability-Framework/validation](https://github.com/Cross-Domain-Interoperability-Framework/validation) — CDIF validation schemas and SHACL shapes

## Changelog

### Since the review revision was merged (November 2026)

The pull requests merged into `main` have the details.

- **Every cdifProv example declares CDIF Core 2.0 (2026-12-16)** — checked against
  metadataBuildingBlocks `snapshot-2026-12-16`, eleven examples declared only `provenance/1.0`
  though their content also meets CDIF Core 2.0, which conformance detection finds:
  `exampleCdifProvenance.json` and `exampleEPMAProvenance.json` (fixed in metadataBuildingBlocks
  and synced), the two Bennu examples, FeS2 and the six Galaxy Paper examples. Each now declares
  `core/2.0` and `provenance/1.0`, as ODIS and the scenario records already did.
- **The conformance URI is `https://w3id.org/cdif/provenance/1.0` (2026-12-08)** — the provenance
  building block has never been released, so its URI anticipates its first release, 1.0. Every
  record, schema, SHACL shape, example and diagram here that declared `provenance/2.0` or
  `provenance/1.1` now declares `provenance/1.0`, as do metadataBuildingBlocks (the source),
  validation, converters and the other CDIF repos. The conformance detector still recognises
  `2.0` and `1.1` as superseded spellings and rewrites them to `1.0`. Changelog entries below keep
  the version they named at the time.

- **The pattern at a glance (2026-12-04)** — a hand-written record of the simplest dataset generation,
  `implementationTesting/prov-o-hybrid/simple/`, and its diagram, now at the top of this README.
  `tools/rdfToSvg.py` has two opt-in options for it: `--row PREDICATE` draws a predicate's values as
  rows in the subject's box (`--row prov:hadRole` keeps the diagram to one page), and `--fontsize`
  sets the box text size. The committed SVG was laid out by hand in Inkscape.

- **ODIS passes the provenance schema (2026-12-04)** — `ODIS_provExampleJulesVerne.json`, which declares
  Provenance 2.0, failed it on an unnamed person and a string instrument. The person now has a
  `schema:name`, and the instrument is an array of one `schema:Product` typed by the Wikidata
  measuring-instrument term.

- **The eight PROV-O examples are checked as PROV-O (2026-12-03)** — `cdif_provenance_core`,
  `core-noQaul`, `qualitative` and `quantitative` (each with its `.v2`) declare CDIF Core 2.0 only, pass Core's
  schema and conform to the draft PROV-O profile `implementationTesting/cdifProvORules.shacl`:
  CDIF activity concepts in `schema:additionalType`, software used rather than an agent, and a
  `prov:used` entry without `@id` made a reference. The frame no longer embeds
  `prov:wasDerivedFrom`. The profile counts a qualified usage of a plan as using it, and a
  qualified generation's activity as naming the generator. See
  *Every example is framed on its root dataset*.

- **Activity vocabulary: four activities under GSBPM overarching activities (2026-12-02)** —
  Archiving, Cataloguing and Digital Preservation gain `gsbpm:DataManagement` as a second
  `skos:broader`, and Quality Control gains `gsbpm:QualityManagement`; each keeps Activity as its
  other parent. The GSBPM parent's `skos:narrower` lists them as `{"@id"}` references, which
  `buildVocabularyFiles.py` now skips when it walks the tree.

- **Activity vocabulary: one top concept, CDIF concept-scheme profile form (2026-12-01)** —
  `vocabularies/CDIF_Activities.json` merges the hierarchy from `CDIF_ActivitiesHierarchy.ttl`
  (now in `archive/vocabularies/`): a new top concept Activity
  (`https://w3id.org/cdif/concepts/provenance/activity/activity`),
  with the 31 former top concepts (Overarching Activities included) as its narrower concepts.
  The file is now a nested `skos:ConceptScheme` tree with `skos:` keys, so it passes the CDIF
  concept-scheme profile's JSON Schema as well as its SHACL. The concept IRIs are unchanged.

- **CDIF 2.0 (2026-11-18)** — schema, SHACL and `FrameAndValidate.py` synced to CDIF 2.0, and the
  examples moved to the 2.0 conformance URIs.
- **What an activity used: `schema:instrument` / `schema:object` (2026-11)** — CDIF
  no longer accepts role-keyed `prov:used` wrappers (metadataBuildingBlocks #81, #82).
  Instruments, software and reagents are `schema:instrument` items, each with a Wikidata
  kind term (entity IRI) in `schema:additionalType`; inputs are `schema:object`; the plan
  is `schema:actionProcess`. Both converters end with `tools/usedResources.py`, which
  migrated the Galaxy, Bennu and implementation-testing examples; the ARC converter no
  longer puts the lab protocol in `schema:instrument` (it is the `actionProcess`). See
  [docs/PROPOSAL_2026-11-11_activity_used_resources.md](docs/PROPOSAL_2026-11-11_activity_used_resources.md).
- **Frame no longer filters (2026-11-10)** — the activity sub-frames in
  `cdifProvenance-frame.jsonld` named nested properties, so inputs, Role agents and stepless
  procedures were silently left out of the framed output and never validated. They are now
  `@embed` only.
- **Activity vocabulary (2026-11-12)** — steps are typed with the CDIF provenance activity
  vocabulary, `vocabularies/CDIF_Activities.json`; `activityTypes.jsonld` (v0.1) is deprecated,
  each concept pointing at its replacement. The earlier vocabulary drafts are archived.
- **Galaxy runs one action per step** — the HowTo/step converter and its outputs are in
  [archive/](archive/). `Paper_1_Pt3Sn.steps.cdifprov.json` shows the HowTo-step form for one run.
- **Implementation testing** — the provenance scenarios in [implementationTesting/](implementationTesting/),
  each as a hand-written cdifProv record. From each record come qualified and plain PROV-O
  (`tools/cdifProvToProvO.py`), an RO-Crate 1.1 crate, JSON-LD trees (`tools/rdfToJsonLdTree.py`)
  and SVG diagrams (`tools/rdfToSvg.py`). Two more records come from DDI-CDI workflow models.
- **PROV-O conventions** — the run, not its last step, generates the results it lists; a run lists
  its steps in `dcterms:hasPart`; and every cdifProv record's PROV-O is written with `--generated`, so
  its trees nest each product under its activity, with no `@reverse` (2026-11-29). In plain
  relations an intermediate product keeps `prov:wasGeneratedBy`, so a chain reads from the dataset
  back through each activity. Before, the field-sample tree reached the sample preparation only by
  `@reverse` through its operator. The field sample's preparation and analysis are now steps of
  one EPMA session: the preparation made the mount that was analysed, not the dataset (2026-12-03).
- **Diagrams (2026-11-30)** — one diagram per record, `<name>.svg`, laid out from the record's root.
- **Records meet CDIF Core (2026-11-29)** — the cdifProv records in `implementationTesting/` were
  given the properties CDIF Core requires. Where a record's root `@id` was also its data product's,
  the root `@id` now names the metadata (the target of the catalog record's `schema:about`), and
  the product is identified by the dataset's `schema:identifier`, as in `exampleEPMAProvenance.json`.
  `cdif_provenance_lab_protocol.v2.json` does the same for the laboratory protocol.
- **Property spreadsheet** — `cdifProvenanceStructuredSchema_properties.xlsx`, the release
  schema's property tree.

### 2026-06 review revision (merged into `main` 2026-10-28)

The `reviewRevision202606` branch made these updates, synced from the CDIF
**metadataBuildingBlocks** source:

- **Populated from metadataBuildingBlocks** — `*StructuredSchema.json`, merged SHACL,
  JSON-LD frame, examples, and the normative `FrameAndValidate.py` generated from the
  building-block source; `Examples/` renamed to `examples/`.
- **CDIF v1.1** — profile conformance URIs migrated `/1.0` → `/1.1`.
- **License** standardized on CC-BY-4.0.
- **`@id`-reference tightening** — bare `{@id}` reference slots sealed
  (`additionalProperties: false` + `required: ['@id']`); a canonical `objectReference`
  building block introduced as the strict node reference.
- **`prov:used` wrapper reconciliation** — the base `generatedBy.prov:used` accepts
  role-keyed wrappers (`schema:instrument` / `bios:computationalTool` / `prov:reagent`)
  alongside string / `{@id}` / inline `prov:Entity`; profiles pin a wrapper's shape via
  a constraint-only `if/then` (never a narrowed `anyOf`).
- **`skos:notation` → single string** at concept level (consistent with the codelist
  single-notation design).
- **`FrameAndValidate.py`** (normative, drift-checked against
  `Cross-Domain-Interoperability-Framework/validation`) — two-frame root-`@type`
  selection, context-aware `schema:about`, `--conformance` detection, `cdif:`-`@id`
  re-expansion, and (2026-08) reference-collapse on all document types + blank-node
  dedupe + agent `schema:identifier` unwrap, so `@embed:@always`-framed documents
  validate against the tightened schemas.
- **Examples** conformed to the tightened schemas throughout (PrimaryKey →
  `cdi:ComponentPosition`, reference slots → `{@id}`, CVE `hasIntendedDataType` →
  string, `skos:notation` → string, `schema:additionalType` URI → `{@id}`).
- **Galaxy converter corrections (2026-10-01)** — two defects that together failed
  conformance on all 12 Galaxy-derived examples, both fixed in the converters as
  well as the generated files:
  - An `OrganizeAction` is **not** a generator. Both converters swept
    `{CreateAction, OrganizeAction}` into the activity list, so "Run of Galaxy
    workflow engine" became an object of `prov:wasGeneratedBy`. The crate does not
    say that — across all eight source crates the root's `mentions` names the
    `CreateAction` every time and the `OrganizeAction` never. It is also the one
    action with no `object` and no `result` to map, so the `cdifProvActivity`
    `prov:used` Violation was reporting the mis-mapping rather than a missing value.
    The engine is preserved as a software item on the workflow execution, where it is
    true (a `bios:computationalTool` role entry until 2026-11; now a `schema:instrument`
    item, see below).
  - `@id` values carried IRI-illegal characters through from the crate — 170 spaces
    and 31 pipes across 96 distinct `@id`s in 6 files, e.g. `#input-Sn Foil`. See
    the note below; now percent-encoded.


## Development branch

Work happens on `main`: this repo is a draft, and the 2026-06 review branch (`reviewRevision202606`) has been merged into it. GitHub Pages serves `main`, so the HTML view and the w3id IRIs reflect whatever is merged there. New changes should be PRs against `main`.

