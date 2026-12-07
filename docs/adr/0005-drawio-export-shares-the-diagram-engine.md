# ADR-0005: The draw.io export is a separate skill that shares the diagram engine

- Status: Accepted
- Date: 2026-12-07
- Deciders: Maintainer
- Related: ADR-0002, ADR-0004

## Context and problem
Enterprise-architecture tools (for example LeanIX) and workshops need editable diagrams, not PNGs. The editable output must look like the PNG figures and must not require a second description of the same architecture.

## Decision drivers
- One source of truth per figure
- Discoverability: EA-tool users search for "draw.io"/"LeanIX", not for "diagram spec"
- Skill size and progressive disclosure (ADR-0002)

## Considered options
1. A `--format drawio` option inside `architecture-diagrams` only
2. A separate skill `architecture-drawio` with its own exporter that imports layout and themes from the sibling skill
3. Copy the engine into the second skill

## Decision
Option 2. The layout function returns its resolved geometry (`layout_architecture`), the exporter converts that model to mxGraph XML and reads colours from `diagram.css`. The new skill carries its own trigger description and EA hand-off guidance (shape data `props`).

## Consequences
- Good: PNG and draw.io always match; one spec; a focused skill description for EA use cases.
- Bad: `architecture-drawio` depends on the sibling folder `architecture-diagrams` (linking must keep both); connectors keep their computed waypoints and are not re-routed when shapes are moved; import into a specific EA tool is untested.
- Follow-up: test an import into LeanIX in a test workspace and document the result.

## Confirmation
The exporter output is opened with the draw.io CLI and compared visually with the PNG (done for the shop example and this repository's figures on 2026-12-07).

## Open points
- Real-tool import behaviour (LeanIX and others).
