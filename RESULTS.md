# Results so far

Research and education only, not tax advice. Built with AI assistance (Claude).

## Main finding: most of the published fine-tuning gain came from a memory bug

The first project reported that fine-tuning took Qwen3.5-4B from **52.7% to 78.4%** on the frozen 338-question
test. Checking its baseline run before comparing it with RAG showed that **111 of the 338 baseline answers are
empty**. The model didn't get them wrong; it never produced them.

| | Base model | Fine-tuned | Gap |
|---|---|---|---|
| Published (old transformers, 111 OOM blanks), all 338 questions | 52.7% | 78.4% | **25.7 pts** *(inflated)* |
| **Clean rerun on same vLLM engine (0 OOM blanks), all 338 questions** | **72.9%** | **78.6%** | **+5.6 pts** *(true gain)* |
| The 227 questions the old baseline answered | 78.4% | 87.0% | 8.6 pts |
| The 111 empty answers in the old baseline, scored as 0 | 0% | 60.8% | 20.0 pts of the 25.7 |

### Settled fine-tuning gain (16 December 2026)

Rerunning both the base model (`qwen35-4b-base-vllm__tools`, `max_model_len=16384`, 0 OOM blanks; 7 answers empty because the base model exhausted all 5 search steps) and the fine-tuned adapter (`qwen35-4b-sa-tax-ft-vllm__tools`, 0 blanks) on the exact same vLLM engine and scoring both with the frozen 338-question judge (`sa-tax-assistant` commit `1cb8e6c`) settles the true fine-tuning gain:

| Metric | Clean Base (vLLM) | Fine-Tuned (vLLM) | Delta |
|---|---:|---:|---:|
| **Overall** | **72.9%** | **78.6%** | **+5.6 pts** |
| **All key figures right** | 76.4% | 85.6% | **+9.2 pts** |
| **Written answers (judge)** | **67.8%** | 66.4% | **−1.4 pts** |
| **Cites a right section** | 48.8% | 55.8% | **+7.0 pts** |

By category, fine-tuning delivered large real gains on calculation discipline and conduct (`calc` 77.1% → 92.6%, `refuse` 70.0% → 100%, `uncertain` 59.1% → 77.3%, `year` 87.5% → 100%), while regressing on long-form synthesis and factual recall (`brief` 42.9% → 0.0%, `fact` 74.3% → 64.3%, `pending` 100% → 85.7%, `apply` 67.1% → 63.8%).

- **Cause:** when a batch of long prompts ran out of GPU memory, the code retried it in smaller pieces *inside*
  the exception handler. There, the traceback keeps the failed attempt's memory allocated, so every retry also
  failed, down to single questions, which came back empty. The fine-tuned model searches less, so its prompts
  stayed short and it never hit this.
- **Where it hit:** the questions where the base model searched most. 73 of the 111 are `apply` questions
  (applying a rule to a case), which is why the published baseline looked weakest there.
- **Caveat:** the 227 answered questions aren't a random sample. They needed fewer searches and are probably
  easier, so 8.6 points is not the true gap either. The true gap needs the baseline rerun with the fix (setup 7
  in [DESIGN.md](DESIGN.md)). But it is very unlikely to be anywhere near 25.7 points.

Numbers computed from the first project's own scored results (`results/*.json` at commit `5130292`); nothing
was re-judged.

## The fix, tested

Batches are now capped at 20,000 tokens rather than 8 questions, and any question still lost to memory is rerun
on one model copy spread across both GPUs. On 12 deliberately hard questions (9 of them empty in the original
baseline), the empty answers per setup were:

| Setup | Before the fix | After |
|---|---|---|
| Base + strong RAG | 8 of 12 | **0 of 12** |
| Fine-tuned + strong RAG | 8 of 12 | **0 of 12** |
| Base + agentic search (rerun) | 8 of 12 | 2 of 12* |
| Base + calculator, fine-tuned + calculator | 0 of 12 | 0 of 12 |

\* Both prompts grew past 7,000 tokens. The rerun-on-both-GPUs step added for these is in the code but was not
yet tested when the project was paused. Run files: `runs/smoke2` (before) and `runs/smoke4` (after).

## What wasn't done

The full RAG vs fine-tuning comparison (four new setups on all 338 questions, plus hallucination, refusal and
guessing scores) was not run. Everything for it is built and tested: the strong-RAG pipeline, the scorer (it
reproduces the first project's correctness scores exactly, 0 of 338 items different) and the workflows.

**To finish it:**
1. Run the `kaggle` workflow with `{"ids": ["apply-03", "apply-04"], "runs": [["base", "agentic"]]}` and
   suffix `check` to confirm the rerun step (minutes).
2. Run the `kaggle` workflow with config `{}`, which runs all five new setups (about 4–6 GPU hours on Kaggle's
   free T4s).
3. Run the `eval` workflow. The free Gemini judge's daily limit may spread it over 1–2 days; it resumes from its
   cache.
