# COLLECTOR.md — the Klade Collector (spec, post-submission build)

**One line:** an open-source collection kit that customers — or their agents — run inside their own environment to gather metadata-only AI telemetry and export a standardized **Klade Bundle** for audit. The customer sees exactly what leaves; nothing of Klade's persists in their environment.

## Why it exists

1. **Trust, made mechanical.** The engagement's biggest friction is "hand us your telemetry." Inverting it — *you* run the collector, *you* inspect the bundle, *then* you send it — turns the scariest step into the most reassuring one. It is the opposite of client-side surveillance (see README refusals: no capture on employee machines; the Collector runs against org-level admin APIs and systems of record under admin control).
2. **Agents auditing themselves.** Handing an agentic workforce a skill that produces its own efficiency telemetry is both a real workflow (agent-run orgs are a growing audit target — cf. Botanu's thesis) and an unbeatable demo sentence.
3. **The format is a standards play.** If the Klade Bundle becomes the interchange format for AI-efficiency data, the benchmark that reads it stays ours.

## Surfaces (one core, three wrappers)

- **Core: `klade-collect` CLI** (Python or Go, single binary preferred). All logic lives here.
- **Claude Code skill** — SKILL.md wrapper so an agent can run collection end-to-end in a customer repo/environment.
- **MCP server** — same core exposed as tools (`collect_spend`, `collect_outputs`, `build_bundle`, `inspect_bundle`, `export_bundle`) for any MCP-capable agent. Provider-agnostic by design.
- **(Later) intake portal upload** — the bundle is what the portal accepts.

## What it collects (metadata only — enforced in code, not policy)

- Provider admin/usage APIs via customer-created read-only scoped keys: Anthropic Enterprise Analytics, OpenAI per-user consumption, OpenRouter/LiteLLM gateway logs, OpenTelemetry streams (Claude Code emits OTel usage metrics). Fields: tokens, costs, timestamps, model tiers, seat/user IDs (hashed at source).
- Output counts from systems of record via CSV/API adapters: counts, timestamps, task codes. Content fields are dropped at read time; the collector never writes prompt/completion text to the bundle, and the schema has no field that could hold it.
- Copilot/aggregate-only estates: collects what the vendor exposes, tags the bundle `partial_telemetry`.

## The Klade Bundle

Versioned tar/zip: `manifest.json` (schema + methodology version, window, sources, hashes), `spend/*.parquet`, `outputs/*.parquet`, `mapping.yaml` (workflow ↔ spend-stream ↔ output-system map from intake), integrity checksums. `klade-collect inspect` renders a human-readable summary of every field leaving the building. Bundle maps 1:1 onto the `firm_data.json` demo schema (DATA_SPEC.md) — the demo dashboard is already the bundle's renderer.

## Rules inherited from METHODOLOGY.md

Metadata only; workflow mapping, never per-person deliverables (user IDs hashed, used solely for seat-idleness and dedup analysis); open source under the Klade org once the methodology goes public — auditable collection is part of auditable methodology.

## Build order (post Jul 27)

1. CLI core: Anthropic + OpenAI usage adapters, one CSV output adapter, bundle build/inspect (validated against the ingestion spike's parsers)
2. Claude Code skill wrapper
3. MCP server wrapper
4. Ironclad/Affinity/Linear-class output adapters as design partners require
