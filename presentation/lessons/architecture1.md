# 💡 Architecture

Tame the chaos in the design phase with a software catalog written as code. **The Backstage system model.** 

----

## Three kinds

- The system model of Backstage.io is an entity-relationship model
- Entities have different kinds such as:
  - **Component:** a piece of software (service, site, job)
  - **API:** the contract between components (OpenAPI and friends)
  - **Resource:** infrastructure a component needs (DB, topic, bucket, table)

----

## Core system model

<img src="assets/images/software-model-core-entities.drawio.svg" alt="Backstage core system model: Component, API and Resource and how they relate" class="drawing">

<p class="credit">Backstage docs · <a href="https://backstage.io/docs/features/software-catalog/system-model">system model</a> · core entities diagram</p>

----

## Dependencies vs dataflow

- **Dependencies** (`dependsOn`, provides/consumes APIs) are native to the model
- **Dataflow / lineage** added via custom link relations
- Additionally dataflow diagrams can be exported via **Mermaid DFDs**

----

## Micro vs macro

- Micro architecture is:
  - modules
  - packages
  - functions etc.
- Macro architecture is a software catalog: 
  - Components
  - APIs
  - Resources
  - shareable URLs etc.

----

## Backstage.io is a Framework

Backstage.io needs customisation to be useful in your organisation.

Once customised, it serves the software catalog:
- through a UI you control and own
- with REST APIs and MCP Server
- that anyone can navigate including AI in a standardised way
- this facilitates also the creation of documentation in a standardised way

----

## Components as Functions

On a large scale components can be thought of as functions:
- They consume inputs as resources or APIs
- They produce outputs as resources or APIs
- We gain local reasoning same as in pure functional programming
- We only have to focus on the Components direct neighbours
- The AI can subdivide the software landscape into clear responsibilities


----
## Neighbourhood View

Here is an example of the neighbourhood view of an entity:
<img src="presentation/assets/images/backstage-neighbourhood.png" alt="Backstage Neighbourhood View" style="display: block; margin: 0 auto; max-width: 100%;" />

----

## Named Entity Inventory

- The catalog is an inventory for all the entities in your organisation
- Each entity gets a unique name
- This allows everyone to pin point the necessary terminology on a high level
- It is adding to the ubiquitous language of the organisation and defines its domains

----

## Catalog Graph View

Everything is interconnected via the named entities:
<img src="presentation/assets/images/backstage-catalog-graph.png" alt="Backstage Catalog Graph" style="display: block; margin: 0 auto; max-width: 100%;" />

----

## Brownfield Engineering

Perfect match for brownfield engineering:
- Since most companies already have their software landscape there is plenty of documentation
- AI can take that unstructured documentation and turn it into a structured inventory
- You only review the final result on the UI and tweak when needed

----

## Quasi Monorepo

- Use git submodules to create a quasi monorepo
- Add the catalog on the root level as its main repo content layer
- Have it control the submodules and reference their documentation and code
- Craft the common central knowledge base as an overarching documentation layer
- Continue to treat documentation as code and install more quality gates

----

## ⚒️ Backstage setup

- `nix develop .#outer` spawns a shell with pre installed dependencies to run all the outer shell commands
- `just` displays the group of commands valid in the outer shell
- `just architecture-backstage-install` installs npm dependencies 
- `just architecture-backstage-start` starts the Backstage server
- `just architecture-backstage-stop` stops the Backstage server

----

## Backstage Demo

- Home Tab: Kinds filter, Entity viewer
- Entity viewer: Source code link, Documentation link, Shared Links, Graph with direct neighbours
- Catalog Graph view: Kinds filter, quick filters, relationships filter, depth control, mermaid export

----

## The `catalog.yaml` file

- One of the ways to define the catalog is through a file
- In this workshop repo it is located at `third_party/backstage-poc/catalog-entities/catalog.yaml`
- Serves as the entry point and branches into defintions for the sub entites

----

## Desired State

- The catalog describes the desired state
- Once its built you can pick open telemetry to reflect the actual state
- If you store the last known state you can do 3 way merges like in terraform
- Gain: Automated diffs and plan generation

----

## Deterministic Quality Gates

- Check for broken file links in `catalog.yaml`
- Collect ALL links and see if they are valid
- Check named entity references to be valid
- Track regression with the last known state or the desired state
