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

## Main RAG vs fine-tuning & combined result (17–18 December 2026)

On the pre-registered comparisons in [DESIGN.md](DESIGN.md) across all 338 frozen questions (10,000-resample bootstrap 95% CIs, commits `3203af2` and `b1d90df`):

> **Main verdict (Setup 3 vs Setup 5): RAG matches fine-tuning** — **+0.5 pts** (`[-5.1, +6.0]`).
> **Combined verdict (Setup 6 = Fine-tuned + strong RAG + calc): Best overall at 81.2%** (`[77.5, 84.8]`) — **+2.3 pts** over Base + strong RAG (`[-2.4, +7.3]`) and **+2.8 pts** over Fine-tuned + agentic search (`[-1.3, +7.0]`), achieving the best numbers on key figures (**86.2%**), citations (**58.1%**), groundedness (**93.5%**), lowest hallucination (**12.4%**), lowest confidently-wrong rate (**7.9%**), and matching **90.0%** correct refusals while cutting fine-tuned over-refusal nearly 4× (**8.2% → 2.2%**).

| # | Setup | Overall (95% CI) | All figures right | Written answers | Cites right section | Hallucination | Groundedness | Correct refusals | Over-refusal |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **3** | Base + strong RAG + calculator | **78.9%** `[74.7, 83.0]` | 76.4% | **81.8%** | 53.0% | 15.4% | 92.5% | 60.0% | **0.6%** |
| **4** | Fine-tuned + calculator *(no retrieval)* | **63.8%** `[58.9, 68.6]` | 78.5% | 42.3% | 21.9% | 52.4% | n/a | **90.0%** | 7.6% |
| **5** | Fine-tuned + agentic search + calculator | **78.4%** `[74.4, 82.4]` | 85.6% | 66.1% | 55.8% | 16.0% | 85.8% | **90.0%** | 8.2% |
| **6** | **Fine-tuned + strong RAG + calculator** | **81.2%** `[77.4, 84.8]` | **86.2%** | 72.7% | **58.1%** | **12.4%** | **93.5%** | **90.0%** | 2.2% |

Their strengths are sharply complementary — and Setup 4 (fine-tuned without retrieval) cleanly separates *what* fine-tuning learned from *what* retrieval provides:
- **Fine-tuning taught tool & refusal conduct, not tax law (Setup 4 = 63.8%):** Without retrieval, the fine-tuned model keeps **94%** on `calc` and **100%** on `refuse`, yet collapses to **23%** on `fact`, **34%** on `apply`, **21.9%** valid section citations, **52.4%** hallucination (**77.8** contradicted claims per 100 answers), and **21.1%** confidently wrong. Adding agentic search adds **+14.6 pts** (`[+9.9, +19.4]`, Setup 5 vs 4), and adding strong RAG adds **+17.4 pts** (Setup 6 vs 4) while cutting hallucination more than 4× (**52.4% → 12.4%**).
- **Strong RAG dominates knowledge, synthesis, and grounding:** Base + strong RAG (Setup 3) leads written prose (`apply` **82%**, `brief` **79%**, `fact` **91%**, `uncertain` **95%**) and has near-zero over-refusal (**0.6%**), with retrieval seeing the cited section **86.5%** of the time (vs **69.3%** for agentic search).
- **Combining both (Setup 6) gets the best overall system:** Giving the fine-tuned model strong RAG keeps its calculation accuracy (**86.2%** all figures right, `calc` **87%**) and refusal discipline (**90.0%**), restores factual accuracy (`fact` **23% → 89%**, `pending` **64% → 93%**, `apply` **34% → 70%**, `brief` **7% → 29%**), drops hallucination to **12.4%**, and raises groundedness to **93.5%**.

Full tables and spot-check samples: [results/TABLES.md](results/TABLES.md) and [results/spotcheck.md](results/spotcheck.md).

## Generation & scoring status

All four new setups are generated and committed in `runs/` (338 questions each):
- Setup 1 (`qwen3.5-4b-base__calc.jsonl`): 338/338, **0 empty** — awaiting judge quota (partially cached)
- Setup 3 (`qwen3.5-4b-base__rag.jsonl`): 338/338, 5 empty (12 recovered via `memory_retry`) — **scored (78.9%)**
- Setup 4 (`qwen35-4b-sa-tax-ft__calc.jsonl`): 338/338, **0 empty** — **scored (63.8%)**
- Setup 5 (`qwen35-4b-sa-tax-ft__tools.jsonl`): 338/338 — **scored (78.4%)**
- Setup 6 (`qwen35-4b-sa-tax-ft__rag.jsonl`): 338/338, **0 empty** (5 recovered via `memory_retry`) — **scored (81.2%)**

**Remaining (base-model ablation setups only):** run `eval` (`setups: "1 2 0"`, `runs_dir: "runs"`) after the next Gemini daily judge quota reset (08:00 UTC) to complete the remaining base-model ablation rows (`results/gemini_cache/` already holds all scored prompts).
