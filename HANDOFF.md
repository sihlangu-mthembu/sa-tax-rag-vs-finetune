# Handoff: SA tax model and RAG vs fine-tuning

For the next agent picking this up. Written 16 December 2026. Read this first, then [RESULTS.md](RESULTS.md) and
[DESIGN.md](DESIGN.md).

## Where things stand

**Settled:**
- The published fine-tuning result (52.7% → 78.4%) is inflated. 111 of 338 baseline answers are blank because of
  an out-of-memory retry bug, and they account for **20.0 of the 25.7 points**. On the 227 questions the baseline
  answered, the gap is 8.6 points (78.4% vs 87.0%), but those questions are probably the easier ones.

**Not settled:**
- The true fine-tuning gain. It needs the baseline rerun without the bug.
- RAG vs fine-tuning. None of the new setups has been run on the full test.

**Recommended focus, in order.** Accurate reporting comes before making the model better, and most of it is the
same runs as the comparison. Improving the model before the baseline is fixed means measuring gains against a
broken yardstick.

1. **Correct the record** (no compute). Add a short note to the
   [sa-tax-assistant README](https://github.com/sihlangu-mthembu/sa-tax-assistant) and the
   [Hugging Face model card](https://huggingface.co/EmperiusG/sa-tax-assistant-lora): the baseline has 111 blank
   answers from a memory bug, the gap is overstated, and a link to RESULTS.md here. Also fix the README's
   retrieval table, which marks hybrid search as "used": every evaluation run calls `Search()` with no dense
   model, so it is BM25 only.
2. **Get the true fine-tuning gain.** Rerun the base model and the fine-tuned model with agentic search on the
   **same engine**, without the bug. The easiest route is the vLLM kernel added on 11 December in sa-tax-assistant
   (`kaggle/vllm/vllm_eval.py`): it ran all 338 questions with no blanks, 2.4× faster than transformers. It
   currently serves only the fine-tuned adapter; add a base-model run. Score both with this repo's scorer.
3. **Run the RAG comparison**: the four new setups in DESIGN.md. Either use this repo's kernel as is (one test
   step left, below) or port its strong-RAG and calculator-only modes to the vLLM kernel. Record whichever you
   choose under "Deviations" in DESIGN.md, with the date, **before** running.
4. **Score** with this repo's `eval` workflow: correctness exactly as before, plus hallucination, refusals,
   guessing and groundedness.
5. **Only then improve the model**, aimed at where it fails. Likely candidates: `apply` questions, the weakest
   category; retrieval (hybrid search won the 35-question benchmark, but the model never uses it); prompts
   that grow long.

## Links

| What | Where |
|---|---|
| This repo (RAG vs fine-tuning) | https://github.com/sihlangu-mthembu/sa-tax-rag-vs-finetune |
| The model project | https://github.com/sihlangu-mthembu/sa-tax-assistant (this repo pins commit `5130292`; main has moved on, adding vLLM, a retrieval benchmark and MLflow on 11 Dec) |
| Fine-tuned adapter (public) | https://huggingface.co/EmperiusG/sa-tax-assistant-lora, on base `Qwen/Qwen3.5-4B` |
| Kaggle account | `sihlangumthembu`: 2 × T4, 30 GPU hours a week; one GPU job at a time |
| Kaggle dataset (private) | `sihlangumthembu/sa-tax-bundle`: harness code, frozen test set, knowledge cards and 1,126 official SARS/Treasury passages. Built by sa-tax-assistant's `bundle` workflow |
| Kaggle kernels | `sa-tax-evalbase`, `sa-tax-train`, `sa-tax-probe` (sa-tax-assistant); `sa-tax-ragcmp[-suffix]` (this repo) |

## Secrets and access

| Repo | GitHub Actions secrets |
|---|---|
| sa-tax-assistant | `KAGGLE_API_TOKEN`, `GEMINI_API_KEY`, `HF_TOKEN` |
| sa-tax-rag-vs-finetune | `KAGGLE_API_TOKEN`, `GEMINI_API_KEY` |

- All GPU work runs on Kaggle, launched by GitHub Actions. Start workflows from the repo's Actions tab
  (**Run workflow**) or with `gh workflow run` and a token that has `workflow` scope. An agent's sandbox usually
  can't reach kaggle.com or Google's API directly.
- The Gemini judge is on the free tier, with a daily limit. Scoring resumes from `results/gemini_cache`.
- Commit as `Sihlangu Mthembu <Sihlangu.Mthembu@gmail.com>` so the work counts toward his GitHub contributions.
  Credit the agent with a `Co-Authored-By` line.

## How to run this repo

| Step | Workflow | Inputs |
|---|---|---|
| Check the memory-retry step (never tested) | `kaggle` | config `{"ids": ["apply-03", "apply-04"], "runs": [["base", "agentic"]]}`, suffix `check` |
| Full generation, all 5 new setups | `kaggle` | config `{}`, no suffix, timeout `345`. If Actions times out first, rerun with `attach` = `true` to collect the output |
| Scoring and tables | `eval` | setups `3 5 6 7 2 4 1 0`, runs_dir `runs` |
| Smoke scoring | `eval` | runs_dir `runs/smoke4` |

Outputs: generations go to `runs/`; scores and tables to `results/` (`TABLES.md`, `summary.json`, `spotcheck.md`).

## Known issues in sa-tax-assistant

| Issue | Where | Effect |
|---|---|---|
| Out-of-memory retry inside the `except` block | `kaggle/evalbase/evalbase.py:100`, `kaggle/train/train.py:184` | Long prompts come back blank. Caused the 111 blanks. Fixed in this repo's kernel; vLLM avoids it |
| Prompts cut at 7,000 tokens from the end | same files, `max_length=7000` (lines 95 and 179) | Drops the newest search result and the cue to answer |
| Tool results stored cut to 2,000 characters | `harness/agent.py:91` | What the model saw can't be fully audited; this repo's scorer rebuilds it from the index |
| Retrieval is BM25 only, 4 passages × 700 characters | `Search()` calls with no dense model | Weak retrieval for every published result |
| Base "model alone" run scored on figures only | `results/qwen3.5-4b-base__plain.json` | No written-answer score for that row |
| Nothing flags empty answers | `eval/score_runs.py` | Blanks were scored as wrong answers without any warning |
| Headline numbers out of date | README, model card | See focus item 1 |

## Rules this work follows

- The test set is frozen (SHA-256 `8653172d…fd85`); the scorer checks this before every run. Never train on it
  or change it.
- The design is fixed in advance. Any change goes in DESIGN.md's Deviations section, with the date and the
  reason, before the run it affects.
- Report results whichever way they come out, including runs that fail.
- One open conflict to resolve when running: DESIGN.md fixes a re-ranker (`bge-reranker-v2-m3`) for strong RAG,
  but sa-tax-assistant's retrieval benchmark found a re-ranker (`bge-reranker-base`) made results worse on 35
  questions. The sample is small. Either keep the design and report it, or log a deviation before running.

Research and education only, not tax advice.
