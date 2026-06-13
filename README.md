# Destiny Lore Grounded Agent

This repository is a compact, source-grounded Destiny lore agent prototype. It is built around one invariant:

> No factual lore claim should appear in a final answer unless it is backed by retrieved evidence, backed by a source-checked baseline claim, or explicitly marked as uncertain.

The runtime lore retrieval layer is intentionally narrow:

- Ishtar search: `https://www.ishtar-collective.net/search/<query>`
- Destinypedia search: `https://www.destinypedia.com/index.php?search=<query>`

The baseline also has a small `bungie_official` source type for release/update chronology. That exception exists only for current release metadata such as 2025-2026 updates, not for unrestricted lore browsing.

If Destinypedia's public search endpoint returns an HTTP error, the runtime may use a bounded fallback over Destinypedia URLs already present in source-checked baseline evidence. It must not invent or open arbitrary wiki URLs.

## Current 2026 Context

The project timeline is current as of 2026-06-13. The baseline includes:

- Episode: Heresy, launched 2025-02-04.
- Moments of Triumph 2024, returned 2025-03-04.
- Rite of the Nine, launched 2025-05-06.
- The Edge of Fate and the Year of Prophecy, launched 2025-07-15.
- Ash & Iron, launched 2025-09-09.
- Renegades, launched 2025-12-02.
- Shadow and Order, delayed and renamed for a 2026-06-09 update.
- Monument of Triumph, available 2026-06-09 as Destiny 2's final live-service content update.

## Quick Start

```powershell
$env:PYTHONPATH="src"
python -m destiny_agent validate-baseline
python -m destiny_agent ask "Did Savathun steal the Light?"
python -m destiny_agent research "What changed in The Edge of Fate?"
python -m destiny_agent show-trace <trace_id>
```

## Repository Layout

- `configs/`: source policy, retrieval limits, release timeline, and agent defaults.
- `baseline_lore/`: compact source-backed orientation files.
- `source_maps/`: aliases, release names, source type maps, and search seeds.
- `src/destiny_agent/`: package code for models, retrieval, grounding, research, CLI, and MCP stubs.
- `cache/`: bounded search/page/snippet/trace cache for reproducibility.
- `evals/`: golden grounded-answer checks.
- `scripts/`: thin developer wrappers around the package commands.

## Status

This is an MVP skeleton with deterministic retrieval and verification. It does not use an LLM to invent prose from memory; when live retrieval is thin, answers are explicit about that and fall back only to baseline orientation.
