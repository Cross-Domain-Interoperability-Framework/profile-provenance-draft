# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

This is the **CDIF Provenance profile release repo**: the published artifacts for the `cdifProvenance`
building block (`prov:wasGeneratedBy` as an array of `cdifProvActivity` activities), plus design
notes comparing provenance vocabularies and converters that turn RO-Crates into cdifProv documents.
It is one of the `profile-*` release repos under `C:\GithubC\CDIF\`; the canonical source is
`metadataBuildingBlocks` (mBB).

## Branches

Work targets **`main`**: the repo is a draft, `reviewRevision202606` was merged into it (2026-10-28),
and GitHub Pages serves `main`, so whatever lands there is what the w3id IRIs resolve to. Branch from
`main` and PR into it. (mBB's `sync_release_repos.py` docstring says release repos now use an
`updates` branch; this repo has no such branch, so check what is checked out before syncing.)

## What is generated, and where to fix it

Most of the root is NOT authored here. Edit the source, never the copy:

| file | source | how it gets here |
|---|---|---|
| `cdifProvenanceStructuredSchema.json` | mBB `_sources/profiles/cdifProfile/cdifProvenance/resolvedSchema.json` | `python tools/sync_release_repos.py --apply --repo profile-provenance`, run **in mBB** |
| `provenanceRules.shacl` | mBB `validate_shacl --emit-shapes` over the same block | same sync |
| `examples/exampleCdifProvenance.json`, `examples/exampleEPMAProvenance.json` | mBB block's `example*.json` | same sync |
| `FrameAndValidate.py` | `Cross-Domain-Interoperability-Framework/validation` `tools/FrameAndValidate.py` | `python tools/sync_frameandvalidate.py --apply` in that repo. Carries a DO-NOT-EDIT banner; CI (`check-frameandvalidate.yml`) fails on any body drift from the normative copy |
| `examples/*.cdifprov.json` (Galaxy `*.actions.*`, Bennu) | `examples/ROCRATE/*` | the converters in `tools/` — fix the converter and regenerate, not the output |
| `vocabularies/CDIF_Activities.ttl`, `vocabularies/concepts/**/*.{jsonld,ttl}` | `vocabularies/CDIF_Activities.json` (the CDIF provenance activity vocabulary) | `python tools/buildVocabularyFiles.py vocabularies/CDIF_Activities.json`, committed with the source change; CI (`vocabulary-pages.yml`) fails a PR whose copies are stale |
| `vocabularies/activityTypes.ttl`, `vocabularies/activityType/*.{jsonld,ttl}` | `vocabularies/activityTypes.jsonld` (deprecated v0.1) | `python tools/buildVocabularyFiles.py vocabularies/activityTypes.jsonld`, committed with the source change; CI (`vocabulary-pages.yml`) fails a PR whose copies are stale |
| `vocabularies/docs/` | `vocabularies/CDIF_Activities.ttl`, `vocabularies/activityTypes.ttl` | the iSamples `vocab2mdCacheV2.py` markdown writer plus Quarto, run and committed by `vocabulary-pages.yml` on push to `main`; never by hand |

Authored here:

- `cdifProvenance-frame.jsonld`;
- the converters in `tools/`;
- `examples/ODIS_provExampleJulesVerne.json`, and the PROV-O examples `examples/cdif_provenance_*.jsonld`;
- `examples/Paper_1_Pt3Sn.steps.cdifprov.json`: Paper_1's Galaxy run as one activity whose `schema:actionProcess`
  HowTo has its 27 steps typed `schema:HowToStep` + `schema:Action`, built once from
  `Paper_1_Pt3Sn.actions.cdifprov.json` (same inputs, results, parameters and tools). No converter writes this form;
- the docs: `README.md` and `agents.md` at the root, and in `docs/` the current vocabulary comparison
  (`docs/ProvenanceOptions-2026-10.md`), design proposals (`docs/PROPOSAL_*.md`) and the Word source
  documents. The superseded 2026-03 comparison is `archive/ProvenanceOptions.md`;
- `implementationTesting/cdifProvORules.shacl`, the draft CDIF default profile for PROV-O: SHACL that
  checks only the CDIF typing (activity concepts in `schema:additionalType`, no concept as `rdf:type`,
  one Wikidata kind term with its schema.org class, plans used, generations named, agents a person
  or organization and not software, entities typed), so it passes qualified PROV-O too;
- `vocabularies/PROV_Classes.ttl`, the Dagstuhl provenance classes;
- `vocabularies/CDIF_Activities.json`, the CDIF provenance activity vocabulary
  (`https://w3id.org/cdif/concepts/provenance/activity/`, plus seven GSBPM 5.2 concepts under
  `https://w3id.org/cdif/concepts/GSBPM-5.2/activity/`), all beneath one top concept, `…/activity/activity`.
  It started from `fix_cdif_activities.py`'s output (from the Dagstuhl CDIF_Activities draft) and is
  now edited here, as a nested scheme tree with `skos:` keys (the concept-scheme profile's form):
  keep `skos:broader` on each concept as well as the nesting, and each concept's notation equal to
  its IRI's last segment, which the build checks and the w3id rules map onto
  `vocabularies/concepts/<IRI path>.*`. A concept with a second parent (four sit under GSBPM
  Data or Quality Management as well as Activity) is described once and listed under the other
  parent's `skos:narrower` as a bare `{"@id"}`;
- `vocabularies/activityTypes.jsonld`, the DEPRECATED v0.1 activity types
  (`https://w3id.org/cdif/provenance/activityType/`), kept so its IRIs resolve. Every concept is
  `owl:deprecated` with `dcterms:isReplacedBy` its CDIF replacement, or the geochemistry concept
  (`https://w3id.org/geochem/vocabulary/<name>`, in geochemBuildingBlocks `vocabularies/`) for the
  eight ADA laboratory steps; four have no replacement and `extracting` has only `skos:relatedMatch`.
  Validate a change to either against the CDIF concept-scheme profile: `profile-conceptscheme`'s
  `FrameAndValidate.py -v` plus pyshacl with its `conceptSchemeRules.shacl`.
`CDIFProvenanceImplementationGuide.md` is an auto-generated draft from the StructuredSchema.
Note `agents.md` here is a design analysis of *provenance agents*, not an agent-instructions file.

## Commands

Dependencies (unpinned; no requirements file): `pyld`, `jsonschema`, `rdflib`, `pyshacl`, and
`PyYAML` for the Galaxy converters.

```bash
# Frame + validate one document against the profile schema (schema and frame auto-detected beside the script)
python FrameAndValidate.py examples/exampleCdifProvenance.json -v

# Also detect conformance from content and rewrite dcterms:conformsTo (needs detect_conformance.py from the validation repo)
python FrameAndValidate.py <doc.json> -v --conformance -o framed.json

# SHACL
pyshacl -s provenanceRules.shacl -df json-ld -f human <doc.json>

# Converters (RO-Crate -> cdifProv)
python tools/WRROCToCdifProv.py examples/ROCRATE/<crate>.json -o examples/<name>.cdifprov.json -v
python tools/galaxyROCrateToCDIFActions.py <crate.zip|dir> -o examples/<name>.actions.cdifprov.json -v

# Any RDF (Turtle, flattened JSON-LD) -> compacted tree JSON-LD; exits 1 unless the output is isomorphic
python tools/rdfToJsonLdTree.py <src.ttl|src.json> <out.jsonld> [--base <iri>] [--root <iri>] [--order-like <ref.jsonld>] [--no-reverse]
# a prov-o-unqualified tree is written --order-like its prov-o-qualified counterpart, so the pair reads side by side;
# an ro-crate tree --order-like its cdifprov-schemaorg source (with --base http://rocrate.invalid/crate/)

# Any RDF -> SVG node-link diagram (Graphviz `dot` on the PATH); each prov-o-*/*.ttl and cdifprov-schemaorg record has one beside it
python tools/rdfToSvg.py <src.ttl|src.json> <out.svg> [--base <iri>] [--rankdir LR|RL|TB|BT]
# --rooted (or --root <iri>) lays it out from the record's root, the dataset first; every committed diagram is drawn that way
# an ro-crate/<name>.svg is drawn from its crate with --base http://rocrate.invalid/crate/ --prefix ex=https://example.org/cdif-prov/ --rooted
# every diagram leaves out schema:additionalProperty and a crate step's PropertyValue objects (--parameters keeps them); --omit PREDICATE[@TYPE] drops more; implementationTesting/README.md has every command

# cdifProv -> PROV-O, qualified or plain relations (the mapping is implementationTesting/MAPPING.md);
# --unqualify turns a qualified PROV-O Turtle into plain relations
python tools/cdifProvToProvO.py <cdifProv.json> <out.ttl> [--unqualified]
python tools/cdifProvToProvO.py --unqualify <qualified.ttl> <out.ttl>

# cdifProv -> DDI-CDI 1.0 in the record's CDIF Core dataset (implementationTesting/ddi-cdi/README.md);
# its trees take --no-reverse, and are checked with a frame whose prov:wasGeneratedBy is {"@embed": "@always"}
python tools/cdifProvToDdiCdi.py <cdifProv.json> <out.ttl> [--keep-entities]

# the draft CDIF profile for PROV-O (checks only the CDIF typing; every PROV-O file and view conforms,
# with the warnings implementationTesting/README.md lists)
pyshacl -s implementationTesting/cdifProvORules.shacl -f human <prov-o.ttl>
```

There is no test suite; "the tests" are FrameAndValidate `-v` plus pyshacl over every file in
`examples/`. A sync is judged by both staying where they were (all examples pass the schema; SHACL
violation counts unchanged).

## Traps that report PASS while wrong

- **Framing picks the node matching the frame's root `@type` (`schema:Dataset`).**
  An example whose framed `@id` differs from its source root `@id` means the validator is reporting
  on the wrong node; one with no `schema:Dataset` frames to `{}`, which the JSON Schema passes. Since
  2026-12-02 every example has a `schema:Dataset` root (ODIS and the four PROV-O examples were
  restructured, with CDIF Core placeholder values; README, *Every example is framed on its root
  dataset*), and none is an expected mismatch.
  - The PROV-O examples' activities are not cdifProv activities. ODIS passes the provenance schema
    since 2026-12-04 (named person, instrument as an array of one described instrument).
  - The eight PROV-O examples (`cdif_provenance_core*`, `core-noQaul`, `core-noQual.v2`,
    `qualitative*`, `quantitative*`) declare only CDIF Core and fail the provenance schema by
    design. They are checked against mBB's Core `resolvedSchema.json` (`--schema`), which they
    pass, and against `implementationTesting/cdifProvORules.shacl`, to which they conform.
  - Judge a sync by all these results staying where they were.
  - The selection (`pick_main_entity`) is fixed in the validation repo, never here.
- **An `@id` that is not a valid IRI silently drops the node and its incoming triple** during RDF
  expansion, after the JSON Schema gate has passed. Galaxy crates carry spaces and pipes in `@id`s;
  the converters percent-encode definitions and references together. When adding an example, parse
  it and compare a property's triple count to its key count in the JSON — they must be equal.
- **A sub-frame that names properties also filters.** In `cdifProvenance-frame.jsonld`, a value
  under `"prov:used": {"@embed": …, "schema:instrument": {…}}` is kept only if it has
  `schema:instrument`; everything else is silently left out of the framed output, so the JSON Schema
  never sees it. Until 2026-11-10 the activity sub-frames for `prov:used`, `schema:agent`,
  `schema:participant`, `schema:actionProcess` and `prov:wasAssociatedWith` did this, and most
  inputs, Role agents and stepless procedures were never validated. Until 2026-12-03 the
  dataset-level sub-frames did too (`schema:creator`, `schema:contributor`, `schema:publisher`,
  `schema:distribution`, `prov:wasDerivedFrom`, `schema:subjectOf` with its `@type`, ...): a creator
  without affiliation, identifier or contactPoint was dropped, and so was the dataset's
  `prov:wasDerivedFrom` link in six PROV-O examples (its object has no name, description or url). All are `{"@embed": "@always"}` now, which `@always` passes on to nested
  values, except `prov:wasDerivedFrom`, which is `@never`:
  - CDIF Core takes its items as references, and no Core reference shape accepts a whole
    embedded source entity.
  - A source described only there would drop out of the framed output. The triple-count check
    below catches that; no current example has one. Only `prov:wasGeneratedBy` still names properties, to set `prov:used` to `@once`; it lists
  `schema:instrument`, `schema:object` and `schema:actionProcess`, one of which the schema requires,
  so it drops no valid activity. Keep sub-frames to
  `@embed` only (`@default` does not stop pyld filtering). `prov:used` is `@once`: with `@always`
  the frame copies each earlier step's whole output into the next step's `prov:used`, where it fails
  the `{@id}` and inline-`prov:Entity` branches. A check: parse the framed output (`-o`) and compare
  its triple count with the source's. What is still lost is `schema:result` descriptions, which
  FrameAndValidate's `REFERENCE_ONLY_KEYS` collapses to `{@id}` (validation repo).

The Galaxy converter must also keep `OrganizeAction` (the Galaxy engine run) OUT of
`prov:wasGeneratedBy`; its engine is recorded as a software `schema:instrument` item on the workflow
execution instead. See the README changelog for the evidence.

## archive/

Galaxy runs are modelled one action per workflow step, so techniques, agents, inputs and outputs
attach to the step. The earlier HowTo/step form (steps as a recipe inside one `CreateAction`) is
retired: its converter and outputs are in `archive/`, kept for reference, not maintained, and not
part of "the tests" over `examples/`.

## Modelling conventions the converters and examples follow

- What an activity used goes in `schema:instrument` (instruments, software and reagents) and
  `schema:object` (inputs), not in `prov:used`; CDIF no longer accepts role-keyed `prov:used`
  wrappers (metadataBuildingBlocks #81, design in `docs/PROPOSAL_2026-11-11_activity_used_resources.md`).
  A `schema:instrument` item is an `{@id}` or carries exactly one Wikidata kind term in
  `schema:additionalType`, as the entity IRI: `https://www.wikidata.org/entity/Q3099911`
  (instrument, `@type` ∋ `schema:Product`), `…/Q7397` (software, `schema:SoftwareApplication`) or
  `…/Q2356542` (reagent: `schema:DefinedTerm`, `schema:Product` or `schema:ChemicalSubstance`).
  An activity needs at least one of `schema:instrument`, `schema:object`, `schema:actionProcess`.
  The plan is `schema:actionProcess` `{@id}`; an inline HowTo links it with `schema:isBasedOn`.
  Both converters end with `tools/usedResources.py`'s `migrate()`, which also migrates an existing
  document in place (`python tools/usedResources.py <file>…`).
- FrameAndValidate's conformance detection reads SHACL from `../metadataBuildingBlocks/_sources`
  when that checkout exists. A stale checkout reports false "DECLARED BUT NOT DETECTED" results;
  pull it, or set `CDIF_BB_DIR` to an up-to-date `_sources`.
- Bare reference slots are sealed `{@id}` objects (`additionalProperties: false`, `required: ['@id']`).
- Agents: `schema:agent` for the primary agent, `schema:participant` for the rest, `schema:Role`
  (AgentInRole) for qualified roles; software that runs steps is a `bios:computationalTool`, not an
  agent. Rationale in `agents.md`; the full vocabulary comparison is `docs/ProvenanceOptions-2026-10.md`.
- Bioschemas terms use the `bios:` prefix (`https://bioschemas.org/`).
