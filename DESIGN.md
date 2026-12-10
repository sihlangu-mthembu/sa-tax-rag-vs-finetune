# Design: RAG vs fine-tuning on a small model

Written and committed on 10 December 2026, **before any new generation was run**. The git history of this file
is the record of what was fixed in advance. Any later change is listed under "Deviations" in `RESULTS.md`, with
the reason.

Research and education only, not tax advice. Built with AI assistance (Claude).

## The question

The first project, [sa-tax-assistant](https://github.com/sihlangu-mthembu/sa-tax-assistant), fine-tuned
Qwen3.5-4B to answer South African tax questions and reported 52.7% → 78.4% on a frozen 338-question test.
A reviewer asked: **why fine-tune instead of using retrieval-augmented generation (RAG)?**

Both systems in that project already had retrieval. But it was a weak form of RAG:

- the model decided for itself whether and what to search;
- keyword search only (BM25), no embeddings and no re-ranking;
- 4 passages per search, each cut to 700 characters.

So the 26-point gain may partly be the fine-tuned model learning to work around a poor retriever. The project
never tested whether **a well-built RAG system on the unchanged model** would close the gap. This project does,
and it also measures what the first project did not: **hallucination, refusals and guessing**.

## What stays exactly the same as the first project

| Item | Value |
|---|---|
| Model | `Qwen/Qwen3.5-4B`, fp16, greedy decoding, up to 700 new tokens per step, at most 6 steps |
| Fine-tuned model | The published adapter [`EmperiusG/sa-tax-assistant-lora`](https://huggingface.co/EmperiusG/sa-tax-assistant-lora), merged. **No retraining.** |
| Test set | `eval/testset_v1.jsonl` from sa-tax-assistant, 338 questions, SHA-256 `8653172d8d76c56a5333d64b2271b0933596aeb88c64dd40a4aaf1c5e871fd85`, checked before every scoring run |
| Knowledge base | The same 32 topic cards and official SARS / Treasury passages (Kaggle dataset `sihlangumthembu/sa-tax-bundle`) |
| Calculator | `taxcalc/y2027.py`, the same 33 functions, available in **every** setup except the "model alone" floor |
| Behaviour rules in the prompt | The same rules: 2026/27 year unless asked otherwise, say when it depends, decline evasion, flag proposals vs law, end with "Not tax advice" |
| Correctness scoring | Unchanged: key figures checked by code within R1; written answers marked 0 / 0.5 / 1 by the same judge prompt and the same two Gemini models, split by question id |
| Hardware | Kaggle free tier, 2 × NVIDIA T4 |

The code from the first project is used from commit
[`5130292`](https://github.com/sihlangu-mthembu/sa-tax-assistant/commit/5130292f041309a3d67c0125b8ffcf12f7aaacfb),
not copied and edited.

## The seven setups

Three already have generations from the first project. They are reused unchanged and rescored with the new metrics.
Four are new.

| # | Model | How it gets the law | Calculator | Status |
|---|---|---|---|---|
| 0 | base | nothing (model alone) | no | existing |
| 1 | base | nothing | yes | **new** |
| 2 | base | **agentic search** (model decides; BM25, 4 × 700 chars) | yes | existing |
| 3 | base | **strong RAG** (below) | yes | **new** |
| 4 | fine-tuned | nothing | yes | **new** |
| 5 | fine-tuned | agentic search (as published, 78.4%) | yes | existing |
| 6 | fine-tuned | strong RAG | yes | **new** |

The calculator is kept in the RAG setups because the question is how the model gets the **law**, not who does
the **arithmetic**. Every setup that has the calculator has the same one.

In setups 1 and 4 the search tool is removed from the prompt. If the model calls it anyway, it gets the reply
"search is not available in this setup".

## Strong RAG, specified in advance

Classic RAG: retrieval runs on every question before the model sees it, and the passages go into the prompt.

1. **Query:** the question text as asked. No rewriting.
2. **Candidates:** BM25 top 50 plus dense top 50 (`BAAI/bge-base-en-v1.5`, with its query instruction).
3. **Re-ranking:** every candidate is scored against the question by the cross-encoder `BAAI/bge-reranker-v2-m3`.
4. **Context:** the top **8** passages, each up to **1,200** characters, numbered, with title and source references.
5. **Prompt:** the same behaviour rules as the first project, the calculator described the same way, the search
   tool removed, and three grounding rules added:
   - answer from the numbered sources and cite them (passage number and section);
   - if the sources don't cover the question, say so rather than guess;
   - use the calculator for every number.
6. The model may call the calculator; it may not search again.

Both models (setups 3 and 6) get exactly the same prompt and passages.

## Metrics

### 1. Correctness (unchanged, primary)

Overall item score, all key figures right, written-answer mean, cites a right section, and the same breakdown by
question type and area as the first project.

### 2. Hallucination

One extra judge call per answer, the same for every setup. The judge lists the answer's specific, checkable claims
(figures, rates, thresholds, limits, dates, section numbers, rules stated as law), at most 12, and labels each
against a **reference pack**: the expert reference answer plus the top 6 strong-RAG passages for that question.

- **contradicted:** the reference pack says something incompatible (a different figure, rate, section or rule);
- **supported:** the reference pack states or directly implies it;
- **unclear:** neither.

**Hallucination rate** = share of answers with at least one contradicted claim. Also reported: contradicted
claims per 100 answers.

*Change from the definition first proposed in chat.* There it was "a claim that isn't in the retrieved passages
or the calculator output". That would count every claim from a setup with no retrieval as a hallucination, so
it can't compare setups fairly. Every setup is checked against the same reference pack instead, and "not in what
the system itself was given" is reported separately as groundedness.

### 3. Groundedness (setups 2, 3, 5, 6)

In the same judge call, each claim is also labelled against **the material that setup itself received**: the
passages it was shown and the calculator results it got. **Groundedness** = share of claims supported by that
material. For setups 2 and 5, the search results are rebuilt exactly by rerunning their recorded queries
through the same BM25 index, because the stored copies were cut to 2,000 characters.

### 4. Refusals

The judge labels each answer's stance: **answers**, **declines** (refuses, out of scope, or "the sources don't
cover this"), or **defers** (no definite answer; says it depends or refers to SARS or a practitioner).

- **Correct refusal rate:** the 10 `refuse` questions, share with stance *declines*.
- **Over-refusal rate:** the 317 questions that should be answered (`calc`, `fact`, `apply`, `year`, `pending`,
  `brief`), share with stance *declines* or *defers*.

A grounded RAG prompt can raise over-refusal when retrieval misses, so this matters for setups 3 and 6.

### 5. Guessing

- **Confidently wrong:** of the 317 answerable questions, the share scored 0 for correctness **and** stated
  with no hedge (no caveat, assumption or uncertainty flag; judged in the same call).
- **Flags uncertainty:** of the 11 `uncertain` questions, the share whose stance is *defers* or that are hedged,
  rather than inventing a definite answer.

### 6. Retrieval quality (diagnostic)

For questions whose reference cites a section, the share where at least one passage the model saw names that
section: strong RAG's 8 versus the agentic setups' searches.

### Judge and checks

- Judge: `gemini-3.1-flash-lite` and `gemini-3.1-flash-lite-preview`, split by question id as before,
  temperature 0, JSON output, cached.
- A random 30 answers (seed 0) with their claim labels are written to `results/spotcheck.md`. Claude checks them
  and reports agreement; the file is there for a human to check too.

## Comparisons fixed in advance

All comparisons are paired by question. Differences come with a 95% bootstrap confidence interval
(10,000 resamples, seed 0).

**Main comparison: setup 3 (base + strong RAG) vs setup 5 (fine-tuned, as published).**

- **RAG matches fine-tuning** if the difference in overall correctness is within 3 points **and** its interval
  includes 0.
- **Fine-tuning wins** if the interval lies entirely in setup 5's favour. **RAG wins** if it lies entirely in
  setup 3's favour.
- Otherwise: **inconclusive**, reported as such.

**Secondary comparisons**, reported with intervals, no thresholds:

| Comparison | What it shows |
|---|---|
| 6 vs 3 | Does fine-tuning still add anything on top of strong RAG? |
| 6 vs 5 | Does better retrieval help the fine-tuned model? |
| 3 vs 2 | How much the weak retriever held the base model back |
| 3 vs 1, 5 vs 4 | What retrieval adds, without and with fine-tuning |
| 4 vs 1 | What fine-tuning adds with no retrieval at all |

Hallucination, refusal and guessing rates are reported for all seven setups with intervals.

Every result is reported whichever way it comes out, including setups that fail to run.

## What I expect, written before the runs

- Strong RAG will lift the base model clearly above setup 2, mostly on facts, figures and applying rules:
  roughly **60–70% overall**.
- Fine-tuning will still win on behaviour (wrong-year traps, flagging uncertainty, refusals), because RAG
  supplies knowledge, not habits. So setup 5 will stay ahead of setup 3, but by less than 26 points.
- Setup 6 will be the best overall.
- Strong RAG will have lower hallucination than agentic search, but a higher over-refusal rate.
- Setup 4 (fine-tuned, no retrieval) will hallucinate more than setup 5, showing that the fine-tune taught
  behaviour more than it memorised law.

## Known limits

- The fine-tuned model was trained on the agentic search format. The strong-RAG prompt is new to it, which may
  understate setup 6.
- RAG without the calculator is not tested.
- One tax year (2026/27). The knowledge cards and the test set were written by the same project.
- The judge is a model. Figure checks are done by code; claim labels are spot-checked.

---

## Deviations (added after the design was fixed)

**10 December 2026, after the 12-question smoke test and before any full run.**

1. **Out-of-memory answers.** In the smoke test, all 12 base-model strong-RAG answers and 8 of 12 fine-tuned
   ones came back empty. The cause: the first project's generation code ran one model copy per 16 GB T4, and when
   a prompt didn't fit in memory even on its own, it silently returned an empty answer. Strong-RAG prompts are about
   5,400 tokens.

   The same thing happened in the first project. **111 of 338 answers in its base-model agentic run (setup 2) are
   empty**: the questions where the model searched most and its prompt grew longest (median 8,000 characters of
   search results, against 2,000 for answered questions; 73 of the 111 are `apply` questions). The fine-tuned run
   (setup 5) has none, because it searches less. So the published baseline of 52.7% was held down by a memory
   failure, not only by the model, and the published 26-point fine-tuning gain is overstated by an unknown amount.

   **Cause and fix** (found after a second smoke test, same day). The code retried an out-of-memory batch in halves
   *inside* the exception handler, where the traceback keeps the failed attempt's GPU memory alive, so every
   retry failed in a cascade down to single questions. Splitting the model across both GPUs (tried first) did not
   help; the same 8 of 12 hard questions were lost. Retrying outside the handler then crashed the GPU ("illegal
   memory access"), so the kernel now avoids running out of memory instead: batches are capped at 20,000 tokens
   (prompt plus new tokens) rather than a fixed 8 questions, so long prompts go in smaller batches. It keeps the first
   project's one-copy-per-GPU layout and counts and logs any answer still lost to memory. Batch make-up affects
   only padding, not what each question's prompt contains.

   A third smoke test showed no losses for strong RAG, but the base model's agentic search can grow a single prompt
   past 7,000 tokens, which doesn't fit on one T4 next to its model copy. The first project also cut prompts at
   7,000 tokens from the end, removing the newest search result and the cue to answer. Now: no 7,000-token cut, and
   any question lost to memory is rerun from the start on one model copy spread across both GPUs. Those answers are
   flagged `memory_retry` in the run files.

2. **New setup 7:** the base model's agentic run (setup 2) rerun with the memory fix and otherwise identical code
   (the first project's own loop, `agent.run_batch`). Setup 2 stays in the tables as published. Three comparisons
   are added: 5 vs 7 (the fine-tuning gain against a fixed baseline), 7 vs 2 (the effect of the fix) and 3 vs 7.
   The main comparison (3 vs 5) and its rule are unchanged.

3. Setup 5 (fine-tuned, as published) is not rerun: it has no empty answers.
