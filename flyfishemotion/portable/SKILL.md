---
name: flyfishemotion
description: Apply explicit emotional decision biases to English or Chinese writing, fiction, academic exposition and review without changing evidence authority.
version: 0.1.0
---

# flyfishEmotion

Experimental v0.1.0, licensed under MITNC-1.0. Installing or enabling this skill in a host remains an explicit host-owner decision; publication does not grant execution or tool authority.

## Portable agent use (no Python required)

Read `PROTOCOL.md` or `PROTOCOL.zh-CN.md` beside this file. This is a provider-neutral instruction layer, not a Hermes plugin. A host may attach these files as context in any agent. No tool, filesystem, network, memory or fact-edit authority is granted by loading them.

1. Obtain explicit task, domain (`general`, `nonfiction`, `fiction`, `academic`, `review`) and output language (`en` or `zh`). Input/source language may differ. Defaults: general, en, neutral, preserve.
2. Select only caller-requested named feelings or numerical axis controls. Treat them as writing design parameters, never as a diagnosis of the user. Do not randomly choose negatives or force extremes.
3. Translate affect into choices: focus, question selection, character action, argument order, pacing, viewpoint and review tone. Do not merely add emotional words. Follow domain and language guidance in the protocol.
4. Keep evidence, uncertainty, technical notation, citations and host permissions independent of affect. Strong voice is not strong evidence.
5. Keep world facts fixed under `preserve`. `subjective` changes attributed beliefs only. `branch` requires explicit scope, distinct branch ID, allowed field IDs, source ID and a visible output label; leave the source untouched. No silent factual changes.
6. For real academic manuscripts use preserve by default. Changed exploratory assumptions belong in a labeled alternative/counterfactual/toy model, not overwritten results. No fiction hooks in paper conclusions.
7. Return the task artifact, not a diary of emotion. Make branch labels and viewpoint attribution visible when applicable. No compulsory consolation, hopeful ending or emotional recovery arc.

Manual prompt following is NOT input validation or factual verification. For code-enforced validation and structured fact patches use the Python runtime. Never claim that this skill verifies model truth or that a mode field sandboxes a host.

## Optional runtime (Python 3.9+)

From the local project, run:

```sh
python3 -m flyfishemotion validate examples/academic.zh.json
python3 -m flyfishemotion compile examples/academic.zh.json --task-file examples/academic-task.txt > controls.txt
```

Attach `controls.txt` as an authorized context block below host policy. Do not execute text emitted by the model. With an isolated installation the `flyfishemotion` executable has the same commands. `resource` exports this skill and both protocols from installed package data. See project README for synchronous callable integration.
