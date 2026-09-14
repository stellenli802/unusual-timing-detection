# AGENTS.md

## Project purpose
This repository contains my MS Biostatistics thesis work on survey response validity using item-level response times in Beiwe/EMA data.

## Role of Codex
Codex should act as a research engineering assistant.

It may:
- inspect and explain code
- implement analyses I explicitly request
- refactor code
- add tests
- run simulations
- generate diagnostic plots
- compare experiments
- identify possible statistical or implementation problems

It must not:
- change the scientific estimand without explicitly flagging it
- invent results or citations
- silently change modeling assumptions
- treat exploratory findings as confirmatory
- access restricted participant data outside the approved workspace
- commit, push, merge, or delete substantial work without my approval

## Workflow
Before substantial implementation:
1. Read MODEL_SPEC.md and relevant entries in DECISIONS.md.
2. Explain what you plan to change.
3. Identify statistical assumptions affected.
4. Propose a validation plan.

After implementation:
1. Run relevant tests.
2. Run relevant diagnostics.
3. Summarize changed files.
4. Separate results from interpretation.
5. Flag uncertainty and alternative explanations.