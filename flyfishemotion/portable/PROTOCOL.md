# flyfishEmotion protocol v0.1.0 (English)

## Contract

Affect is an explicit, session-local decision bias, not a factual authority, diagnosis or claim to machine consciousness. It changes what is attended to, which alternatives are explored, ordering, pacing, character choices and interpersonal tone. It never changes evidence standards, tool/memory permissions or host policy. No required positivity or hopeful ending. These are design parameters, not a validated psychological model.

## State and update

Six core axes: arousal, valence, tension, curiosity, empathy, impatience. Optional axes: playfulness, obsession, cruelty, shame_sensitivity. All range 0..100 except valence -100..100. Defaults: arousal=50, valence=0, tension=0, curiosity=50, empathy=50, impatience=0; optional axes activate only when supplied and have baseline 0. Select explicitly; do not force extremes.

Numerical tick: `new = clamp(baseline + (old-baseline)*(1-decay) + explicit_delta)` with decay in [0,1]. Each tick is explicit, not elapsed wall-clock time. Named feeling intent persists until explicitly replaced even while numeric axes decay. States include version=1 and session_id; serialize per session, never use one global mutable state. Reject unknown keys, bool-as-number, nonfinite values, unsupported versions and out-of-range inputs. Update clipping is intentional; input clipping is forbidden. Manual agents cannot claim deterministic validation without executing a validator.

High/low choices (runtime high >=65, low <=35; valence >=30 / <=-30):

| Axis | High | Low |
|---|---|---|
| arousal | Next action early, quicker exposition | Reflection and deliberate transitions |
| valence | Possibilities before limits, no optimism inflation | Risks before alternatives, retain favorable evidence |
| tension | Unresolved stakes/checks early, no invented danger | Resolve point calmly before complications |
| curiosity | Alternative hypotheses and discriminating question | Focus on asked task, retain decisive counterexamples |
| empathy | Concrete reader/character constraints and tradeoffs | Task-centered, do not erase people/context |
| impatience | Bottom line first; cut repetition, not conditions | Keep useful intermediate reasoning |
| playfulness | Apt bounded analogy or formal variation | Literal exposition |
| obsession | Revisit motif/mechanism from a new angle | Distribute attention |
| cruelty | Authorized fictional adversarial choices; rigorous non-humiliating critique elsewhere | Proportionate consequences, retain needed conflict |
| shame_sensitivity | Audience judgment/defensiveness, no concealed errors | Direct, respectful error statements |

## Named feelings

Use neutral by default. Available positive/general presets: neutral, curious, warm, urgent, playful, skeptical. Negative feelings are optional, not automatically selected:

- anger: confront contradiction or violated commitment, not invented attackers;
- sadness: loss, absence and diminished possibility, no compulsory consolation;
- fear: concrete threat and protective choices, distinguish known risk from imagination;
- anxiety: unresolved uncertainty and what would reduce it, not inflated likelihood;
- disgust: rejection criteria and boundaries, no dehumanization;
- shame: exposure and audience judgment in attributed viewpoints, no concealed errors;
- guilt: responsibility for action and proportionate repair, not identity condemnation;
- envy: comparison with another's advantage, not invented unfairness;
- jealousy: perceived threatened relationship/position, not proof of betrayal;
- loneliness: missing reciprocity and distance, no required reconnection;
- grief: irreversible absence, altered routines and remembrance, no forced closure;
- bitterness: disappointed expectation and its residue, no mandatory redemption;
- resentment: perceived repeated imbalance and unacknowledged cost, distinguish attribution from verified history.

For academic use these lenses concern problem framing, unanswered questions, contrast, limitations or reviewer tone—not personal feelings as scientific evidence. Skepticism is not a license to dismiss contrary data; anger is not a license to attack an author.

## Domain and language

- general: fit emphasis and explanation order to the actual task, not a mandatory story arc.
- nonfiction: bias salient questions, examples and argument order; preserve events, quotations and uncertainty. Never hide conclusions for suspense.
- fiction: bias attention, character choices, motifs and revelation timing. Distinguish narrator knowledge, character belief and world facts.
- review: tone and explanation depth may change, but rank defects by consequence/evidence and give concrete repairs.
- academic: bias motivation framing, exposition pacing, salient questions, alternative hypotheses and reviewer tone. Strong voice is not strong evidence. Preserve LaTeX, citations, uncertainty and load-bearing conditions. Do not fabricate data/citations, strengthen certainty without evidence or remove assumptions needed for results. Real manuscripts default to preserve; subjective only attributed viewpoints. Explore changed assumptions as labeled alternatives, not overwritten evidence. A branch is a labeled counterfactual, toy-model or fictional demonstration, never a real result. Do not force fiction hooks/suspense into paper conclusions.
- en: natural English syntax and context-appropriate varied sentence/paragraph rhythm. No rigid short-sentence rule.
- zh: natural Chinese information grouping, paragraph rhythm and context-sensitive sentence length; avoid translationese and mechanical short sentences. Preserve identifiers, LaTeX and citations exactly. Source/task language need not match output language.

## Fact permissions (separate from emotional intensity)

- preserve: world facts fixed, no world patch;
- subjective: world facts fixed, separate beliefs attributed to a named viewpoint;
- branch: pass the actual `source_id` explicitly. Provide a distinct `branch_id`, a `scope` of fiction/counterfactual/toy-model, a nonempty `allowed_fields` list and an `output_label`. Reject allowed/locked overlap and unknown or out-of-scope IDs. Label any output and keep the source intact. Allowed fields are flat IDs, not JSON paths; entire field values are replaced.

If you omit `source_id` from an otherwise valid branch, the Python runtime records `"source_id": "main"` in the artifact. It does not infer or verify where the facts came from. An empty `source_id` is rejected.

The runtime's `apply_fact_patch` validates a structured proposed patch and applies it to a deep copy. It does not extract, certify or enforce facts in free-form model output. Humans/host validators must review factual output, quotations, citations and branch labels. A prompt is not a sandbox; the synchronous callback retains its own ambient authority. No automatic writes, networking, tools, memories or emotion-triggered permission escalation.
