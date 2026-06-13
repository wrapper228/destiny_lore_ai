---
name: destiny-lore-grounded
description: Answer Destiny and Destiny 2 lore, story, release-timeline, character, faction, and canon-vs-interpretation questions by using the local destiny_lore_ai repository as a grounded agent. Use when the user asks Codex for Destiny lore answers that must be grounded in the repo baseline plus strict retrieval through Ishtar Collective and Destinypedia. Research mode is temporarily disabled; use ask mode only.
---

# Destiny Lore Grounded

Use the local `destiny_lore_ai` repository as the source-grounded Destiny lore tool. Do not answer Destiny lore questions from model memory when this skill applies.

## Locate The Repository

Prefer the current workspace if it contains `src/destiny_agent` or `pyproject.toml` with `destiny-lore-ai`.

If not in that workspace, use:

```powershell
C:\Users\atama\Documents\GitHub\destiny_lore_ai
```

If that path is missing, ask the user for the repository path.

## Mode Selection

Research mode is temporarily disabled for token control. Always use `ask`, even for broad or ambiguous questions.

Use `ask` for all questions:

- identity or summary: "Who is Oryx?", "What is Monument of Triumph?"
- direct yes/no canon checks: "Did Savathun steal the Light?"
- release date or basic update context
- one entity, event, concept, or claim
- deeper "why/how" explanations, timelines, comparisons, retcons, contradictions, and detailed sourcing requests

If `ask` is insufficient, tell the user the current low-cost mode did not find enough evidence. Do not escalate to `research` unless the user explicitly asks to re-enable research mode.

## Run The Tool

In PowerShell:

```powershell
$env:PYTHONPATH="src"
python -m destiny_agent ask "<question>"
python -m destiny_agent show-trace <trace_id>
```

From another shell:

```bash
PYTHONPATH=src python -m destiny_agent ask "<question>"
```

The repository validates baseline fail-closed before answering. If validation fails, do not answer the lore question; report that the baseline must be fixed.

## Answer The User

Read the command output and relay the grounded answer in the user's language. Preserve source links and the trace id when useful.

You may compress formatting, but do not add factual lore claims that are absent from the tool output, retrieved evidence, or source-checked baseline claims.

If the tool says evidence is insufficient, say that clearly. Do not fill gaps from memory.

## Source Policy

Do not browse arbitrary Destiny lore URLs for this skill. Runtime retrieval must go through the repository pipeline:

- Ishtar search: `https://www.ishtar-collective.net/search/<query>`
- Destinypedia search: `https://www.destinypedia.com/index.php?search=<query>`
- opened pages must be search results, discovered internal links, or bounded source-checked baseline fallback URLs

Do not use general web search for Destiny lore unless the user explicitly asks for work outside this grounded repo flow.

## Useful Follow-Ups

Inspect a saved trace when:

- the user asks "why did you say that?"
- the answer seems surprising
- source coverage looks thin
- you need to see queries, opened pages, evidence snippets, or unsupported claims

Use:

```powershell
$env:PYTHONPATH="src"
python -m destiny_agent show-trace <trace_id>
```
