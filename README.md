# SA Tax: RAG vs fine-tuning

A reviewer of [sa-tax-assistant](https://github.com/sihlangu-mthembu/sa-tax-assistant) asked why it fine-tuned a
small model instead of using retrieval (RAG). That project reported fine-tuning Qwen3.5-4B from 52.7% to 78.4% on a
frozen 338-question South African tax test. This repo sets up a fair test of RAG against that fine-tune, on the
same model, test and knowledge base.

## Findings

1. **Most of the published fine-tuning gain was a memory bug.** 111 of the 338 original baseline answers were empty due to an OOM-retry bug (`+20.0` of the reported `+25.7` pts). Rerunning both models cleanly on the same vLLM engine (`0` OOM blanks) settled the true fine-tuning gain at **72.9% → 78.6% (+5.6 pts)**.
2. **Strong RAG matches fine-tuning (Setup 3 vs Setup 5):** On the frozen 338-question test, **Base + strong RAG + calculator (78.9%)** matches **Fine-tuned + agentic search + calculator (78.4%)** (`+0.5 pts`, 95% CI `[-5.1, +6.0]`), with sharply complementary strengths — RAG dominates written synthesis/grounding (`apply` 82% vs 63%, `brief` 79% vs 0%, over-refusal 0.6% vs 8.2%), while fine-tuning dominates calculations (`calc` 93% vs 73%) and refusal discipline.
3. **Combining Fine-tuning + strong RAG wins overall (Setup 6 = 81.2%):** Pairing the fine-tuned adapter with strong RAG achieves the highest overall score (**81.2%**, `[77.4, 84.8]`), highest key-figure accuracy (**86.2%**), highest citation accuracy (**58.1%**), highest groundedness (**93.5%**), lowest hallucination (**12.4%**), and lowest confidently-wrong rate (**7.9%**).
4. **Fine-tuning taught tool/refusal conduct, not tax law (Setup 4 = 63.8%):** Without retrieval, the fine-tuned model keeps **94%** on `calc` and **100%** on `refuse`, but drops to **23%** on `fact` and hallucinates on **52.4%** of answers (**77.8** contradicted claims/100). Adding agentic search adds **+14.6 pts** (`[+9.9, +19.4]`) and strong RAG adds **+17.4 pts** while cutting hallucination more than 4×.

Full numbers, bootstrap CIs, and per-category breakdowns: [RESULTS.md](RESULTS.md) and [results/TABLES.md](results/TABLES.md).

## Status

**Setups 3, 4, 5, and 6 plus the clean vLLM baseline rerun are complete and published.** Only the three remaining base-model ablations (`1`, `2`, `0`, already generated in `runs/`) await the next daily free-tier Gemini judge quota reset.

## Layout

| Path | What |
|---|---|
| `DESIGN.md` | The pre-registered design: seven setups, strong-RAG recipe, metrics, comparisons, predictions |
| `RESULTS.md` | What has been found and how to finish |
| `kaggle/ragcmp/run.py` | Kaggle kernel: strong retrieval, then each setup's answers |
| `eval/` | Scoring (correctness as before, plus hallucination, refusals, guessing) and comparison tables |
| `runs/smoke*` | Smoke-test outputs before and after the memory fix |

Research and education only, not tax advice. Built with AI assistance (Claude). MIT licence.
