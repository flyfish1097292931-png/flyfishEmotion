# flyfishEmotion 0.1.0

Product name: **flyfishEmotion**. Python import, CLI command and skill machine ID remain `flyfishemotion`.

**Experimental v0.1.0 · licensed under MITNC-1.0 · no generation-quality claims.**

[GitHub](https://github.com/flyfish1097292931-png/flyfishEmotion) · [CI](https://github.com/flyfish1097292931-png/flyfishEmotion/actions)

An agent-portable emotional **decision-bias layer**, not an emotion-word decorator. It changes attention, alternatives, pacing, character choices and review tone while leaving evidence and authority independent. Covers ordinary/nonfiction writing, literary fiction and academic exposition/review in **Chinese and English**. No runtime dependencies beyond Python 3.9+ stdlib. No provider SDK, network client, automatic persistence or global session state.

[中文快速上手](QUICKSTART.zh-CN.md) · [Standalone agent skill](flyfishemotion/portable/SKILL.md) · [Protocol](flyfishemotion/portable/PROTOCOL.md) · [中文协议](flyfishemotion/portable/PROTOCOL.zh-CN.md)

## Try locally (no installation)

Run from this directory:

```sh
python3 -m flyfishemotion --version
python3 -m flyfishemotion validate examples/academic.en.json
python3 -m flyfishemotion compile examples/academic.en.json --task-file examples/academic-task.txt > academic-controls.txt
python3 -m flyfishemotion compile examples/academic.zh.json --task-file examples/academic-task.txt > academic-controls.zh.txt
python3 -m examples.callback_demo
python3 -m unittest discover -s tests -v
```

Attach the resulting control prompt as an authorized context block in **any** agent, below its host policy. The task is already included; do not execute generated text as code. The compiled controls themselves are localized, not merely an output-language tag. Task/source language may differ from output language; technical identifiers, LaTeX and citations stay intact.

For a protocol-only host, provide `SKILL.md` and its two neighboring protocol files as context. No Python is required for manual use, but manual prompt following does not provide code validation. Nothing has been installed in Hermes or another agent; no real Hermes plugin compatibility is claimed.

### Optional isolated installation

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/flyfishemotion --help
.venv/bin/flyfishemotion resource SKILL.md
```

This installs only into the project venv, not global skills. Building may need setuptools from your configured package index; the installed runtime requires no third-party packages. For a prepared build environment: `python -m pip wheel . --no-deps --no-build-isolation -w dist`. This project is distributed as experimental source; it has not been published to PyPI.

## Python API

```python
from flyfishemotion import Config, State, preset, compile_prompt, run

state = preset("curious", session_id="draft-17")
next_state = state.update({"tension": 10, "curiosity": -5}, decay=0.2)
config = Config(state=next_state, adapter="academic", language="en",
                facts={"assumption": "Coefficient is constant", "evidence": "Toy algebra only"})
prompt = compile_prompt(config, "Explain $y=ax$ and its limitations.")

# Your synchronous adapter owns provider/model/credentials and any side effects.
# It must accept one prompt string and return a string. No SDK is required here.
def host_call(prompt: str) -> str:
    return "callback reached"  # smoke only; replace with YOUR actual model call

result = run(config, "Explain $y=ax$ and its limitations.", host_call)
```

`run` executes the callback exactly once, rejects async/non-string results and propagates callback exceptions. No retries or automatic state writes. **A callback smoke test is not an LLM quality test**, and the callback retains ambient host permissions.

Public interfaces:

- `State.from_dict(...)`, `State.to_dict()`, `State.update(deltas, decay=...)`: immutable, serializable session state.
- `preset(name, session_id=...)`, `list_presets()`: fresh state per call, explicit selection.
- `Config.from_dict(...)`, `Config.to_dict()`: strict versioned config; direct constructor expects State/FactPolicy objects.
- `compile_prompt(config, task) -> str`: deterministic bilingual provider-neutral controls.
- `run(config, task, callback) -> str`: synchronous callable integration.
- `FactPolicy.from_dict(...)`, `FactPolicy.to_dict()`, `apply_fact_patch(facts, patch, policy, beliefs=...)`: structured, copy-only patch path.
- `loads(text)`: strict JSON, rejects duplicate keys and nonfinite constants.
- `resource_text(name)`: installed-package access to allowlisted portable resources.
- `ValidationError`: public validation failure type.

Config top-level keys: `version`, `state`, `adapter`, `language`, `fact_policy`, `facts`. Defaults: version=1, general, en, neutral state, preserve, empty facts. Unknown fields at every schema level and unsupported versions are rejected; flat fact IDs are caller-defined. Config owns a detached fact copy but its `facts` dict is not a concurrent store; prefer new Config objects rather than mutating shared config. No hidden persistence.

## Bias controls

Six-axis core: `arousal`, `valence`, `tension`, `curiosity`, `empathy`, `impatience`. Optional: `playfulness`, `obsession`, `cruelty`, `shame_sensitivity`. Numbers are finite, bool is rejected, ranges 0..100 except valence -100..100. Defaults and high/low decision mappings are in the protocol.

Each explicit tick is `clamp(baseline + (old-baseline)*(1-decay) + delta)`. Decay in [0,1], default 0.1, not elapsed time. Inputs are validated, never silently dropped/clipped; only update results clamp to the axis range. Omitted baseline uses neutral defaults; optional axes have baseline 0. Deltas are finite numeric values bounded to ±1e100 for arithmetic safety. Updates retain session ID and the explicitly chosen feeling intent; numeric decay does **not** automatically replace a named feeling. Set `feeling="neutral"` explicitly through a fresh State/from_dict when that semantic lens should stop. Setting a feeling label alone does not apply preset axis overrides; use `preset(name)` for both.

Presets: neutral, curious, warm, urgent, playful, skeptical; optional negatives **anger, sadness, fear, anxiety, disgust, shame, guilt, envy, jealousy, loneliness, grief, bitterness, resentment**. These have distinct semantic intent, not just negative valence: e.g. shame attends to exposure/audience judgment, guilt to action/responsibility/repair, grief to irreversible absence, bitterness to disappointed expectation. No random negative default, forced extremes, positivity or hopeful ending. They are design parameters, **not a validated psychological model or clinical inference about a user**.

```sh
python3 -m flyfishemotion preset
python3 -m flyfishemotion preset anger --session-id draft-1 > state.json
python3 -m flyfishemotion update state.json --deltas examples/feedback.json --decay 0.2 > next-state.json
```

State files are not whole config files. Put a serialized state under a config's `state` key before compiling. CLI commands emit stdout and never overwrite input files; callers choose persistence locations.

## Domain adapters

| Adapter | What affect changes | What it must not change |
|---|---|---|
| general | Focus, order, directness | Host authority or factual standard |
| nonfiction | Salient questions, examples, argument order | Events, quotations, uncertainty; no hidden conclusion for suspense |
| fiction | Character choices, motif, attention, revelation timing | World facts unless explicitly branched |
| academic | Motivation framing, exposition pacing, alternative hypotheses, reviewer tone | Data/citations, certainty, LaTeX, load-bearing conditions |
| review | Tone, prioritization presentation, explanation depth | Evidence-based severity or necessary defects |

**Strong voice is not strong evidence.** Real manuscripts default to preserve. Subjective permits attributed viewpoints only. Exploratory assumption changes are welcome as labeled alternatives/counterfactuals/toy models, never an overwrite of evidence. Do not force fiction hooks into paper conclusions. Negative affect can foreground limits or neglected questions without fabricating risk or requiring optimism. This is not a full paper-authoring system or journal-quality guarantee.

## Optional fact mutability

| Mode | World changes | Required boundary |
|---|---|---|
| preserve (default) | Rejected | World facts fixed |
| subjective | Rejected | Separate, attributed beliefs only |
| branch | Allowed only for explicit flat IDs | Distinct branch ID, scope, label, allowlist; source unchanged |

`branch` scopes are `fiction`, `counterfactual`, `toy-model`, **not real-results**. Unknown/out-of-scope/locked fields and missing labels/scope are rejected; allowed/locked overlap is invalid. Keys such as `meeting.time` are literal IDs, not traversed paths. Patches replace whole JSON field values. Nested values are deep-copied.

```sh
python3 -m flyfishemotion facts examples/branch.json --patch examples/branch-patch.json > branch-artifact.json
python3 -m flyfishemotion facts examples/fiction.zh.json --patch examples/empty-patch.json --beliefs examples/beliefs.json
```

To compile with a **validated changed branch world**, explicitly construct a new config from the copied result:

```python
from pathlib import Path
from dataclasses import replace
from flyfishemotion import Config, loads, apply_fact_patch, compile_prompt

cfg = Config.from_dict(loads(Path("examples/branch.json").read_text(encoding="utf-8")))
patch = loads(Path("examples/branch-patch.json").read_text(encoding="utf-8"))
branch = apply_fact_patch(cfg.facts, patch, cfg.fact_policy)
branch_cfg = replace(cfg, facts=branch["facts"])
prompt = compile_prompt(branch_cfg, "写一段虚构场景，保留分支标签。")
# cfg and its source facts are untouched. Retain branch artifact for the proposed-change record.
```

The structured validator is **not** a free-text truth detector. Compiled prompt prose cannot guarantee factual faithfulness, correct citations, branch labels or instruction adherence in model output. Host/human validation remains necessary. High emotion never escalates fact/tool/memory permissions; mode fields do not sandbox the host.

## Examples and evidence

`examples/{nonfiction,fiction,academic}.{en,zh}.json` cover the three writing domains in both languages. Meeting material and toy algebra premises are original synthetic examples, not private user records or real scientific findings. No external citations are fabricated.

Tests use stdlib unittest and real compiler/CLI/callback paths. They cover invalid numbers/NaN/bools/unknowns/versions, decay, serialization, Unicode, scoped branches/source isolation/locks, bilingual compile controls including academic caveats, negative semantic intent and packaged resource reads. Installed-wheel validation is a separate release check; source-tree resource access alone is not proof of packaging. No real LLM generation-quality or bilingual quality evaluation is claimed. No external SDK/provider/Hermes plugin integration has been tested.

## License and provenance

[MIT + NO CLAUDE (MITNC-1.0) License](LICENSE), copyright 2026 Feiyu Deng. The implementation, documentation and synthetic fixtures were developed with AI assistance from Hermes Agent, under author direction. The design grew from a personal writing workflow; no private memory, credentials or unpublished research are included. Runtime dependencies: Python standard library only; build dependency: setuptools (MIT). No third-party code, fonts or datasets are vendored.

## Install from GitHub

```sh
python3 -m pip install "git+https://github.com/flyfish1097292931-png/flyfishEmotion.git"
flyfishemotion --help
```

For reproducibility, replace the floating Git URL with a specific audited commit. This is a steering layer, not an autonomous agent, clinical model or factual verifier.
