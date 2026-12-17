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

## Main RAG vs fine-tuning result (17 December 2026)

On the pre-registered main comparison in [DESIGN.md](DESIGN.md) (**Setup 3: Base + strong RAG + calculator** vs **Setup 5: Fine-tuned + agentic search + calculator**, all 338 frozen questions, 10,000-resample bootstrap 95% CIs):

> **Verdict: RAG matches fine-tuning** — Setup 3 minus Setup 5 = **+0.5 pts** (`[-5.3, +6.2]`).

| # | Setup | Overall | All figures right | Written answers | Hallucination | Groundedness | Over-refusal |
|---|---|---:|---:|---:|---:|---:|---:|
| **3** | **Base + strong RAG + calculator** | **78.9%** `[74.7, 83.0]` | 76.4% | **81.8%** | **15.4%** | **92.5%** | **0.6%** |
| **5** | **Fine-tuned + agentic search + calculator** | **78.4%** `[74.3, 82.4]` | **85.6%** | 66.1% | 16.0% | 85.8% | 8.2% |

Their strengths are sharply complementary:
- **Strong RAG dominates knowledge, synthesis, and grounding:** `apply` **82% vs 63%**, `brief` **79% vs 0%**, `fact` **91% vs 64%**, `uncertain` **95% vs 77%**, retrieval saw the cited section **86.5% vs 69.3%**, and over-refusal dropped 13× (**0.6% vs 8.2%**).
- **Fine-tuning dominates calculation discipline & conduct:** `calc` **93% vs 73%** (`all figures right` **85.6% vs 76.4%**), `refuse` **100% vs 80%**, and `year` traps **100% vs 75%**.

Full tables and spot-check samples: [results/TABLES.md](results/TABLES.md) and [results/spotcheck.md](results/spotcheck.md).

## Generation & scoring status

All four new setups are generated and committed in `runs/` (338 questions each):
- Setup 1 (`qwen3.5-4b-base__calc.jsonl`): 338/338, **0 empty**
- Setup 3 (`qwen3.5-4b-base__rag.jsonl`): 338/338, 5 empty (12 recovered via `memory_retry`) — **scored**
- Setup 4 (`qwen35-4b-sa-tax-ft__calc.jsonl`): 338/338, **0 empty**
- Setup 6 (`qwen35-4b-sa-tax-ft__rag.jsonl`): 338/338, **0 empty** (5 recovered via `memory_retry`)

**Remaining:** run `eval` (`setups: "3 5 6 4 1 2 0"`, `runs_dir: "runs"`) once the free-tier Gemini daily judge quota resets (08:00 UTC); it resumes from `results/gemini_cache/`.
