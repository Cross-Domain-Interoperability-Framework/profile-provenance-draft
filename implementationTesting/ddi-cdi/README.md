# DDI-CDI: each scenario's provenance in the DDI-CDI 1.0 process model

Each provenance scenario is written here in the DDI-CDI 1.0 process model
(`http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/`, prefix `cdi:`). Each file is wrapped in
its record's CDIF Core metadata: the `schema:Dataset` and its catalog record. The dataset's
`prov:wasGeneratedBy` holds the provenance as one or more `cdi:Activity` nodes.

DRAFT: every `cdi:` term, and every property's domain and range, is checked against the DDI-CDI
1.0 ontology, but no one who works with DDI-CDI has reviewed these files.

## Files

| file | what it is | made by |
|---|---|---|
| `cdif_provenance_quantitative.ttl` | the laboratory-measurement master, in DDI-CDI | hand-written, from the PROV-O master |
| `cdif_provenance_<name>.ttl` | each other scenario, and `quantitative.from-cdifprov`, from its cdifProv record | `tools/cdifProvToDdiCdi.py` |
| `cdif_provenance_minimal.with-entities.ttl`, `cdif_provenance_climate_profile_v3.with-entities.ttl` | two scenarios that also keep the record's descriptions of inputs, outputs, instruments and agents ([below](#keeping-the-information-in-included)) | `tools/cdifProvToDdiCdi.py --keep-entities` |
| each `.jsonld` | the JSON-LD tree of the `.ttl` beside it, rooted on the dataset | `tools/rdfToJsonLdTree.py --no-reverse` |
| `cdif_provenance_quantitative.run-rooted.jsonld` | the master's tree, rooted on the run | `tools/rdfToJsonLdTree.py --root ex:concentrationRun --no-reverse` |

The names follow the other folders (`climate_profile_v3`, `ddi_sogreen`, `field_sample`,
`lab_protocol`, `lab_protocol.v2`, `minimal`, `qualitative`, `workflow`). The commands are in
[`../README.md`](../README.md#ddi-cdi-from-cdifprov).

```bash
python tools/cdifProvToDdiCdi.py implementationTesting/cdifprov-schemaorg/cdif_provenance_minimal.json implementationTesting/ddi-cdi/cdif_provenance_minimal.with-entities.ttl --keep-entities
python tools/rdfToJsonLdTree.py implementationTesting/ddi-cdi/cdif_provenance_minimal.with-entities.ttl implementationTesting/ddi-cdi/cdif_provenance_minimal.with-entities.jsonld --order-like implementationTesting/cdifprov-schemaorg/cdif_provenance_minimal.json --no-reverse
```

## How the provenance is written

- **The wrapper.** The dataset and catalog record are copied from the record unchanged. The one
  exception is the cdifProvenance conformance claim, which is dropped because these files are not
  in the cdifProv form. Each activity in the dataset's `prov:wasGeneratedBy` is typed
  `cdi:Activity` and also `prov:Activity`, because CDIF Core requires that of a
  `prov:wasGeneratedBy` value.
- **Steps and their order.** An activity's plan is its internal control logic
  (`cdi:Activity_hasInternal_ControlLogic`), on the plan's own node. It is a `cdi:Sequence`
  when the plan has steps: each step is a `cdi:Step` (`cdi:Activity_has_Step`, or
  `cdi:Step_hasSubStep_Step` under a step), placed by a `cdi:SequencePosition`.
- **Inputs and outputs** are `cdi:Activity-entityUsed` and `cdi:Activity-entityProduced`, each a
  `cdi:Reference` whose `cdi:Reference-uri` is the entity's IRI.
- **Agents.** A person (`cdi:Individual`), an organization (`cdi:Organization`), and an instrument
  or piece of software (`cdi:Machine`) are each a `cdi:ProcessingAgent` that
  `cdi:ProcessingAgent_performs_Activity` the activity. DDI-CDI defines a machine as a
  "mechanism or computer program used to perform an act".
- **Data flow.** When a step produces what a later step uses, the producing step has a
  `cdi:Parameter` it produces and the using step one it receives. Both are bound to the entity,
  and a `cdi:InformationFlowDefinition` in the control logic joins them.
- **CDIF typing.** Each activity's CDIF activity concept, and each machine's Wikidata kind term with
  its schema.org class, are kept as `schema:additionalType`, as in the master.

### No @reverse

DDI-CDI links an agent to an activity only from the agent's side
(`cdi:ProcessingAgent_performs_Activity`). A tree rooted on the dataset would therefore have to
nest each agent under its activity with `@reverse`.

Instead, the control logic that directs the agents informs them
(`cdi:ControlLogic_informs_ProcessingAgent`), so the tree reaches each agent forward. DDI-CDI's
definition says a processing agent "performs an activity at the direction of control logic". An
agent of a step is informed by the step's own plan, or else by its run's.

An activity without a plan has no control logic, so its agents are reached by nothing. Rather than
invent a control logic, the tree puts them in the root's `@included`:
- the field sample's USGS, which drilled the core;
- the qualitative record's second researcher.

The master's laboratory, which nothing in the master links to, is in `@included` too. No tree uses
`@reverse`.

## What is lost, and why

DDI-CDI describes a process as a design: what an activity is, its steps, their order and the flow of
data between them. cdifProv also records a run: when it happened, how it went, who did it in what
role, and what each input and output is. Most of the loss comes from that difference. Here it is by
cause, with an example of each.

**1. An input or output is a string, not a link.** `cdi:Activity-entityUsed` and
`cdi:Activity-entityProduced` take a `cdi:Reference`, and the entity's IRI goes in
`cdi:Reference-uri` as an `xsd:anyURI` literal. A literal cannot have properties, so the
description of the thing used or produced has nowhere to go. RDF does not join the literal to a
node with the same IRI either.
- The minimal record's input keeps only its IRI, `https://example.org/cdif-prov/line07_raw.segy`.
  Its name, format (`application/octet-stream`) and description ("Raw shot gathers for line 07,
  SEG-Y revision 1.") are lost.
- In the climate profile, 21 described nodes are lost, among them the two input datasets with
  their `schema:variableMeasured`. Those variables were the only evidence for the record's CDIF
  Discovery claim, so the converter drops that claim too. The file declares Core and Manifest.
- A reagent or a tool (an instrument that is neither an instrument nor software by its Wikidata
  kind) is a plain input, so its kind is lost with its description.

**2. An activity has no time or status.** A `cdi:Activity` has a name, description, definition,
display label, identifier, standard-model mapping, used and produced entities, steps and control
logic, but no start, end or outcome.
- The minimal record's processing ran from 2025-01-10 to 2025-03-20; the DDI-CDI file does not
  say when.
- The laboratory measurement's first absorbance attempt failed: "Air bubble in the cuvette gave an
  unstable reading". In DDI-CDI, with no `schema:actionStatus` or `schema:error`, it reads as a
  step like any other.

**3. An agent has no role in an activity.** `cdi:ProcessingAgent_performs_Activity` joins agent and
activity directly. DDI-CDI's `cdi:AgentInRole` gives an agent a role, but nothing links it to an
activity. The qualitative record's `schema:Role` "Data processor" is unwrapped to the researcher,
and the role is lost.

**4. A step's settings have no value.** A `cdi:Parameter` is an input or output of a step, bound
to an entity by a `cdi:Reference`, and it has no value of its own. So a step's settings
(`schema:additionalProperty`) are dropped. The workflow's normalization step loses its input
format (`plaintext`) and its pre-edge range start (-117 eV), among others.

**5. An activity has no place.** The field sample's drilling took place at Kilauea Iki lava lake,
Hawaii (19.414, -155.249). A `cdi:Activity` has no location; DDI-CDI has places for data, not for
activities.

**6. Executed and instruction steps look the same.** A cdifProv plan step that was carried out is
`[schema:HowToStep, schema:Action]`, and one that is only an instruction is a plain
`schema:HowToStep`. Both become `cdi:Step`, so whether a step was carried out is lost. DDI-CDI's
activities are conceptual and make no such distinction.

**Lost by the converter, not by DDI-CDI.** The converter carries over only names: a person's
`cdi:IndividualName`, an organization's and a machine's `cdi:ObjectName`. Following the master, it
does not map the following, although DDI-CDI has places for some of them:
- a person's ORCID (`cdi:Agent-identifier`);
- a person's e-mail (`cdi:Individual-contactInformation`);
- an activity's identifier (`cdi:Activity-identifier`);
- software's version and URL.

Mapping them would mean filling DDI-CDI's structured `cdi:Identifier` and
`cdi:ContactInformation`.

## Keeping the information in @included

`--keep-entities` keeps the record's own schema.org description of every input, output, instrument
and agent, as the record gives it:
- **Inputs and outputs:** nothing in DDI-CDI links to them (cause 1), so in the tree each goes in
  the root's `@included`. There it sits beside the `cdi:Reference` that names it by the same IRI.
  Its `@id` matches the `cdi:Reference-uri`, which is how a reader joins the two.
- **Agents and machines:** these are already nodes in the tree. They keep their schema.org
  properties in place, beside their DDI-CDI ones.

Two examples:

- **`cdif_provenance_minimal.with-entities.*`** (69 triples, against 52):
  - The input `ex:line07_raw.segy`, with its name, format and description, is the one node in
    `@included`.
  - Maria Garcia keeps her ORCID and e-mail.
  - Seismic Unix keeps its version (44R27) and URL.
- **`cdif_provenance_climate_profile_v3.with-entities.*`** (796 triples, against 739):
  - All 21 lost nodes come back, eight in `@included`. Among them are the two input datasets with
    their variables, so the Discovery claim stands again: Core, Discovery and Manifest are all
    declared and detected.
  - The remaining nodes, such as variables and distributions, nest under those eight.

This keeps the descriptions, but it is a blend: inputs and outputs are described in schema.org,
because DDI-CDI cannot describe them as provenance. It does not bring back causes 2 to 6. Those are
properties of the activity itself, not separate nodes, so `@included` has nothing to hold. Putting
them back would mean adding schema.org properties (`schema:startTime`, `schema:actionStatus`,
`schema:location`, ...) to the `cdi:Activity`, and the activity would no longer be described in
DDI-CDI alone.

Framing on the dataset, as FrameAndValidate does, leaves out what is in `@included`. That is the
three unreached agents in the main files, and the input and output descriptions in these two
examples. Nothing links to them, so the frame never reaches them.

## Why DDI-CDI, and not another DDI specification

These files use DDI-CDI rather than DDI Codebook or DDI Lifecycle. Codebook is too thin for
provenance. Lifecycle is richer but built for surveys. The gaps above (times, status, roles,
places) are better filled by PROV-O beside DDI-CDI than by a different DDI specification.

**DDI Codebook (2.5, 2.6)** records provenance as fields of the study and its variables, almost
all of them free text. This was checked against `ddi-toolkit/specifications/codebook_2.6/codebook.xsd`.
- data collection (`dataColl`, with `collDate`, `timeMeth` and `cleanOps`);
- sources (`sources`, `dataSrc`, `srcOrig`);
- production and version statements (`prodStmt`, `verStmt`);
- a variable's `derivation`: a description (`drvdesc`) and a command (`drvcmd`).

It has no activities, no steps, and nothing that links an input to the step that used it. It suits
"how was this survey collected", but none of these scenarios could be written in it as a process.
It would lose more than DDI-CDI does.

**DDI Lifecycle (3.3)** has more of what DDI-CDI lacks, but only for its own kinds of event:
- collection events, with dates and the organization that collected the data;
- processing events: coding, cleaning, appraisal, weighting;
- generation instructions for a derived variable, with command code and the source variables;
- lifecycle events, each with a date, an agency and a description.

It has the times that DDI-CDI lacks (cause 2). But its process structures are built for surveys:
the flow of a questionnaire, and the processing of the responses collected. Drilling a core,
running a spectrophotometer or running a Galaxy workflow would fit awkwardly. It is also XML, with
versioned URN references rather than RDF links, which works against CDIF's JSON-LD. ddi-toolkit
has no copy of Lifecycle, so this summary comes from the 3.3 specification and was not checked
here.

**DDI-CDI (1.0)**, used here, was made for cross-domain data, which is CDIF's purpose, and CDIF
already uses it to describe data. It has:
- a general process model (activity, step, control logic, information flow);
- RDF and JSON-LD encodings;
- a mapping to other process models (`cdi:Activity-standardModelMapping`), which these files use
  to point each top-level activity at `prov:Activity`.

Its gaps are those of a run rather than a design, and they are what PROV-O covers. So the two
complement each other: DDI-CDI for the process and its data flow, PROV-O for the run (as in
[`../prov-o-hybrid/`](../prov-o-hybrid/)).

**SDTL (Structured Data Transformation Language)** is the DDI Alliance's language for how each
variable was computed, recoded or merged. It is produced by parsing SPSS, SAS, Stata or R scripts
(the C2Metadata project). For the provenance of single variables, none of the others goes as deep.
It is not a general activity model, though, and it fits inside DDI-CDI rather than replacing it.
A `cdi:Step` can carry it as its script: `cdi:Step-script`, a `cdi:CommandCode`, with its language
in `cdi:Step-scriptingLanguage`. It matters only if CDIF needs the derivation of single variables.

DDI Lifecycle 4, the model-driven successor still in development, is meant to share DDI-CDI's
process model. If it does, choosing DDI-CDI now strands nothing later.

## Checks

Every file here passes these:

- **Trees:** each tree is isomorphic to its Turtle under rdflib and pyld (`rdfToJsonLdTree.py`
  checks), and none uses `@reverse`.
- **DDI-CDI 1.0:** every `cdi:` term exists in the ontology
  (`ddi-toolkit/specifications/ddi-cdi-1.0/build/encoding/ontology/*.onto.ttl`). Each `cdi:`
  property's subject and object fit its domain and range, with subclasses (a `cdi:Step` is a
  `cdi:Activity`).
- **CDIF Core:** each tree passes
  `FrameAndValidate.py <tree> -v --schema ../metadataBuildingBlocks/_sources/profiles/cdifProfile/cdifCore/resolvedSchema.json`,
  and the declared conformance matches what is detected. The master's run-rooted tree is the
  exception: it is rooted on the run, so it reports an advisory "detected but not declared".
- **Use a frame that doesn't filter.** Check these files with the provenance frame's
  `prov:wasGeneratedBy` sub-frame reduced to `{"@embed": "@always"}`. The default sub-frame keeps
  only activities with `schema:instrument`, `schema:object` or `schema:actionProcess`. A
  `cdi:Activity` has none of these, so the default frame drops it, and Core then passes without
  ever seeing it. With the activity kept, Core checks that it is a `prov:Activity`.
